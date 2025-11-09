"""
RFP Assistant - RFP API Routes

Endpoints for RFP document management:
- Upload RFP documents
- Process documents (extract questions, match to Q&A)
- Review workflow (get questions, update answers)
- Export completed RFPs
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
import logging
from datetime import datetime

from database import get_db
from models.rfp import RFPDocument
from schemas.rfp import (
    RFPDocumentCreate,
    RFPDocumentResponse,
    RFPDetailResponse,
    RFPProcessRequest,
    QuestionUpdate,
    QuestionResponse,
    ExportRequest,
    ExportResponse,
)
from schemas.common import StatusResponse, ErrorResponse
from services.document_processor import DocumentProcessor
from services.question_extractor import QuestionExtractor
from services.question_matcher import QuestionMatcher, calculate_statistics
from services.llm_provider import get_llm_provider
from utils.file_handler import save_upload_file, validate_file

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/rfp", tags=["RFP"])


# ============================================================================
# UPLOAD ENDPOINTS
# ============================================================================

@router.post("/upload", response_model=RFPDocumentResponse)
async def upload_rfp(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload an RFP document.
    
    Supported formats: .docx, .pdf, .xlsx, .txt
    """
    logger.info(f"Uploading RFP: {file.filename}")
    
    # Validate file
    is_valid, error_msg = validate_file(file)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    try:
        # Save file
        file_path, file_type, file_size = await save_upload_file(file)
        
        # Create database record
        rfp = RFPDocument(
            filename=file.filename,
            file_path=file_path,
            file_type=file_type,
            file_size=file_size,
            status="uploaded"
        )
        
        db.add(rfp)
        db.commit()
        db.refresh(rfp)
        
        logger.info(f"RFP uploaded successfully: ID={rfp.id}")
        
        return rfp
        
    except Exception as e:
        logger.error(f"Error uploading RFP: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# PROCESSING ENDPOINTS
# ============================================================================

@router.post("/{rfp_id}/process", response_model=StatusResponse)
async def process_rfp(
    rfp_id: int,
    process_request: RFPProcessRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Start processing an RFP document.
    
    This extracts questions and matches them to the Q&A library.
    Processing happens in the background.
    """
    logger.info(f"Starting processing for RFP ID: {rfp_id}")
    
    # Get RFP
    rfp = db.query(RFPDocument).filter(RFPDocument.id == rfp_id).first()
    if not rfp:
        raise HTTPException(status_code=404, detail="RFP not found")
    
    # Check status
    if rfp.status not in ["uploaded", "error"]:
        raise HTTPException(
            status_code=400,
            detail=f"RFP cannot be processed in status: {rfp.status}"
        )
    
    # Update status to processing
    rfp.status = "processing"
    rfp.llm_provider = process_request.llm_provider
    rfp.llm_model = process_request.llm_model
    rfp.processing_started_at = datetime.utcnow()
    db.commit()
    
    # Start background processing
    background_tasks.add_task(
        _process_rfp_background,
        rfp_id,
        process_request.llm_provider,
        process_request.llm_model
    )
    
    return StatusResponse(
        success=True,
        message="RFP processing started",
        data={"rfp_id": rfp_id, "status": "processing"}
    )


def _process_rfp_background(
    rfp_id: int,
    provider: str,
    model: str = None
):
    """
    Background task to process RFP.
    
    This is run asynchronously to avoid blocking the API.
    """
    from database import SessionLocal
    
    db = SessionLocal()
    
    try:
        logger.info(f"Background processing started for RFP ID: {rfp_id}")
        
        # Get RFP
        rfp = db.query(RFPDocument).filter(RFPDocument.id == rfp_id).first()
        if not rfp:
            logger.error(f"RFP not found: {rfp_id}")
            return
        
        # Initialize services
        llm = get_llm_provider(provider, model)
        processor = DocumentProcessor()
        extractor = QuestionExtractor(llm)
        matcher = QuestionMatcher(llm, db)
        
        # Step 1: Parse document
        logger.info(f"Step 1: Parsing document {rfp.filename}")
        doc_result = processor.process(rfp.file_path, rfp.file_type)
        document_text = doc_result["text"]
        
        # Step 2: Extract questions
        logger.info(f"Step 2: Extracting questions from {len(document_text)} chars")
        questions_json = extractor.extract(document_text, rfp.id)
        
        # Step 3: Match questions to Q&A library
        logger.info(f"Step 3: Matching {len(questions_json.get('questions', []))} questions")
        questions_json = matcher.match(questions_json)
        
        # Step 4: Update RFP with results
        rfp.questions_json = questions_json
        rfp.update_statistics()
        rfp.status = "review"
        rfp.processing_completed_at = datetime.utcnow()
        
        # Calculate duration
        if rfp.processing_started_at:
            duration = (rfp.processing_completed_at - rfp.processing_started_at).total_seconds()
            rfp.processing_duration_seconds = int(duration)
        
        db.commit()
        
        logger.info(f"RFP processing complete: ID={rfp_id}, Status={rfp.status}")
        
    except Exception as e:
        logger.error(f"Error processing RFP {rfp_id}: {e}")
        
        # Update RFP with error
        rfp = db.query(RFPDocument).filter(RFPDocument.id == rfp_id).first()
        if rfp:
            rfp.status = "error"
            rfp.error_message = str(e)
            db.commit()
    
    finally:
        db.close()


# ============================================================================
# REVIEW ENDPOINTS
# ============================================================================

@router.get("/{rfp_id}", response_model=RFPDetailResponse)
def get_rfp_detail(rfp_id: int, db: Session = Depends(get_db)):
    """Get RFP details including all questions."""
    rfp = db.query(RFPDocument).filter(RFPDocument.id == rfp_id).first()
    if not rfp:
        raise HTTPException(status_code=404, detail="RFP not found")
    
    # Convert to response
    response = RFPDetailResponse(**rfp.to_dict())
    
    # Add questions
    if rfp.questions_json and "questions" in rfp.questions_json:
        response.questions = [
            QuestionResponse(**q)
            for q in rfp.questions_json["questions"]
        ]
    
    return response


@router.get("/{rfp_id}/questions", response_model=List[QuestionResponse])
def get_rfp_questions(rfp_id: int, db: Session = Depends(get_db)):
    """Get all questions for an RFP."""
    rfp = db.query(RFPDocument).filter(RFPDocument.id == rfp_id).first()
    if not rfp:
        raise HTTPException(status_code=404, detail="RFP not found")
    
    if not rfp.questions_json or "questions" not in rfp.questions_json:
        return []
    
    questions = [
        QuestionResponse(**q)
        for q in rfp.questions_json["questions"]
    ]
    
    return questions


@router.put("/{rfp_id}/questions/{question_id}", response_model=StatusResponse)
def update_question(
    rfp_id: int,
    question_id: str,
    update: QuestionUpdate,
    db: Session = Depends(get_db)
):
    """Update a question's answer during review."""
    rfp = db.query(RFPDocument).filter(RFPDocument.id == rfp_id).first()
    if not rfp:
        raise HTTPException(status_code=404, detail="RFP not found")
    
    # Build update dict (only include non-None values)
    update_dict = update.model_dump(exclude_none=True)
    
    # Update question
    success = rfp.update_question(question_id, update_dict)
    
    if not success:
        raise HTTPException(status_code=404, detail="Question not found")
    
    # Update statistics
    rfp.update_statistics()
    
    db.commit()
    
    return StatusResponse(
        success=True,
        message="Question updated successfully",
        data={"question_id": question_id}
    )


@router.put("/{rfp_id}/status", response_model=StatusResponse)
def update_rfp_status(
    rfp_id: int,
    status_update: dict,
    db: Session = Depends(get_db)
):
    """Update RFP status (e.g., from 'review' to 'completed')."""
    rfp = db.query(RFPDocument).filter(RFPDocument.id == rfp_id).first()
    if not rfp:
        raise HTTPException(status_code=404, detail="RFP not found")

    new_status = status_update.get("status")
    if not new_status:
        raise HTTPException(status_code=400, detail="Status is required")

    # Validate status
    valid_statuses = ["uploaded", "processing", "review", "completed", "error"]
    if new_status not in valid_statuses:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
        )

    rfp.status = new_status
    db.commit()

    logger.info(f"RFP {rfp_id} status updated to: {new_status}")

    return StatusResponse(
        success=True,
        message=f"RFP status updated to '{new_status}'",
        data={"rfp_id": rfp_id, "status": new_status}
    )


# ============================================================================
# EXPORT ENDPOINTS
# ============================================================================

@router.post("/{rfp_id}/export", response_model=ExportResponse)
def export_rfp(
    rfp_id: int,
    export_request: ExportRequest,
    db: Session = Depends(get_db)
):
    """
    Export completed RFP.
    
    NOTE: Full export implementation is complex and would be a Phase 1 feature.
    For Phase 0, this returns a placeholder indicating export capability.
    """
    rfp = db.query(RFPDocument).filter(RFPDocument.id == rfp_id).first()
    if not rfp:
        raise HTTPException(status_code=404, detail="RFP not found")
    
    # FUTURE: Implement actual export logic in Phase 1

    # This would involve:
    # 1. Loading original document
    # 2. Inserting answers at appropriate locations
    # 3. Generating output file(s) in requested format(s)
    # 4. Saving to exports directory
    
    # Placeholder response
    return ExportResponse(
        success=True,
        message="Export functionality will be implemented in Phase 1",
        files=[
            {
                "format": export_request.format,
                "filename": f"{rfp.filename.rsplit('.', 1)[0]}_completed.{export_request.format}",
                "download_url": f"/api/exports/{rfp_id}/placeholder"
            }
        ]
    )


# ============================================================================
# LIST/MANAGEMENT ENDPOINTS
# ============================================================================

@router.get("/", response_model=List[RFPDocumentResponse])
def list_rfps(
    skip: int = 0,
    limit: int = 20,
    status: str = None,
    db: Session = Depends(get_db)
):
    """List all RFPs with optional filtering."""
    query = db.query(RFPDocument)
    
    if status:
        query = query.filter(RFPDocument.status == status)
    
    query = query.order_by(RFPDocument.created_at.desc())
    query = query.offset(skip).limit(limit)
    
    rfps = query.all()
    
    return [RFPDocumentResponse(**rfp.to_dict()) for rfp in rfps]


@router.delete("/{rfp_id}", response_model=StatusResponse)
def delete_rfp(rfp_id: int, db: Session = Depends(get_db)):
    """Delete an RFP document."""
    rfp = db.query(RFPDocument).filter(RFPDocument.id == rfp_id).first()
    if not rfp:
        raise HTTPException(status_code=404, detail="RFP not found")
    
    # FUTURE: Delete associated file from disk
    
    db.delete(rfp)
    db.commit()
    
    return StatusResponse(
        success=True,
        message="RFP deleted successfully",
        data={"rfp_id": rfp_id}
    )
