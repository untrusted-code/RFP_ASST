"""
RFP Assistant - Q&A Library API Routes

Endpoints for Q&A library management:
- List Q&A entries
- Upload CSV to replace library
- Get individual Q&A entries
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import logging
import csv
import io

from database import get_db
from models.qa_library import QALibrary
from schemas.qa import (
    QALibraryResponse,
    QALibraryListResponse,
    QALibraryUploadResponse,
)
from schemas.common import StatusResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/qa-library", tags=["Q&A Library"])


# ============================================================================
# LIST/GET ENDPOINTS
# ============================================================================

@router.get("/", response_model=QALibraryListResponse)
def list_qa_library(
    skip: int = 0,
    limit: int = 100,
    category: str = None,
    db: Session = Depends(get_db)
):
    """
    List all Q&A library entries.
    
    Optionally filter by category.
    """
    query = db.query(QALibrary)
    
    if category:
        query = query.filter(QALibrary.category == category)
    
    query = query.order_by(QALibrary.id)
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    qa_entries = query.offset(skip).limit(limit).all()
    
    # Get unique categories
    categories_query = db.query(QALibrary.category).distinct()
    categories = [c[0] for c in categories_query.all() if c[0]]
    
    return QALibraryListResponse(
        entries=[QALibraryResponse.model_validate(qa) for qa in qa_entries],
        total=total,
        categories=categories
    )


@router.get("/{qa_id}", response_model=QALibraryResponse)
def get_qa_entry(qa_id: int, db: Session = Depends(get_db)):
    """Get a specific Q&A entry by ID."""
    qa = db.query(QALibrary).filter(QALibrary.id == qa_id).first()
    if not qa:
        raise HTTPException(status_code=404, detail="Q&A entry not found")
    
    return QALibraryResponse.model_validate(qa)


# ============================================================================
# UPLOAD/REPLACE ENDPOINTS
# ============================================================================

@router.post("/upload", response_model=QALibraryUploadResponse)
async def upload_qa_library(
    file: UploadFile = File(...),
    replace_existing: bool = True,
    db: Session = Depends(get_db)
):
    """
    Upload Q&A library from CSV file.
    
    CSV format:
    id,question,answer,category
    
    If replace_existing=True, all existing entries will be deleted first.
    """
    logger.info(f"Uploading Q&A library from: {file.filename}")
    
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=400,
            detail="File must be a CSV file"
        )
    
    try:
        # Read CSV file
        contents = await file.read()
        csv_text = contents.decode('utf-8')
        
        # Parse CSV
        csv_reader = csv.DictReader(io.StringIO(csv_text))
        
        entries_to_create = []
        for row in csv_reader:
            # Validate required fields
            if 'question' not in row or 'answer' not in row:
                raise HTTPException(
                    status_code=400,
                    detail="CSV must have 'question' and 'answer' columns"
                )
            
            entries_to_create.append({
                'question': row.get('question', '').strip(),
                'answer': row.get('answer', '').strip(),
                'category': row.get('category', '').strip() or None,
            })
        
        if not entries_to_create:
            raise HTTPException(
                status_code=400,
                detail="No valid entries found in CSV"
            )
        
        # Replace existing entries if requested
        entries_replaced = 0
        if replace_existing:
            entries_replaced = db.query(QALibrary).count()
            db.query(QALibrary).delete()
            logger.info(f"Deleted {entries_replaced} existing Q&A entries")
        
        # Create new entries
        for entry_data in entries_to_create:
            qa = QALibrary(**entry_data)
            db.add(qa)
        
        db.commit()
        
        logger.info(f"Created {len(entries_to_create)} new Q&A entries")
        
        return QALibraryUploadResponse(
            success=True,
            message=f"Successfully uploaded {len(entries_to_create)} Q&A entries",
            entries_created=len(entries_to_create),
            entries_replaced=entries_replaced
        )
        
    except csv.Error as e:
        logger.error(f"CSV parsing error: {e}")
        raise HTTPException(status_code=400, detail=f"Invalid CSV format: {e}")
    
    except Exception as e:
        logger.error(f"Error uploading Q&A library: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# DELETE ENDPOINTS
# ============================================================================

@router.delete("/{qa_id}", response_model=StatusResponse)
def delete_qa_entry(qa_id: int, db: Session = Depends(get_db)):
    """Delete a Q&A entry."""
    qa = db.query(QALibrary).filter(QALibrary.id == qa_id).first()
    if not qa:
        raise HTTPException(status_code=404, detail="Q&A entry not found")
    
    db.delete(qa)
    db.commit()
    
    return StatusResponse(
        success=True,
        message="Q&A entry deleted successfully",
        data={"qa_id": qa_id}
    )


@router.delete("/", response_model=StatusResponse)
def clear_qa_library(db: Session = Depends(get_db)):
    """Delete all Q&A entries (use with caution!)."""
    count = db.query(QALibrary).count()
    db.query(QALibrary).delete()
    db.commit()
    
    logger.warning(f"Cleared entire Q&A library ({count} entries)")
    
    return StatusResponse(
        success=True,
        message=f"Deleted all {count} Q&A entries",
        data={"entries_deleted": count}
    )


# ============================================================================
# STATISTICS ENDPOINTS
# ============================================================================

@router.get("/stats/summary", response_model=dict)
def get_qa_statistics(db: Session = Depends(get_db)):
    """Get Q&A library statistics."""
    total = db.query(QALibrary).count()
    
    # Count by category
    category_counts = {}
    categories = db.query(
        QALibrary.category,
        func.count(QALibrary.id)
    ).group_by(QALibrary.category).all()
    
    for category, count in categories:
        category_counts[category or "uncategorized"] = count
    
    return {
        "total_entries": total,
        "categories": category_counts,
    }
