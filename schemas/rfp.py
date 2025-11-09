"""
RFP Assistant - RFP Pydantic Schemas

Schemas for RFP document request/response validation.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, Any
from datetime import datetime
from enum import Enum


class RFPStatus(str, Enum):
    """RFP processing status enum."""
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    REVIEW = "review"
    COMPLETED = "completed"
    ERROR = "error"


class LLMProvider(str, Enum):
    """LLM provider enum."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"


# ============================================================================
# REQUEST SCHEMAS
# ============================================================================

class RFPDocumentCreate(BaseModel):
    """Schema for creating a new RFP document (upload)."""
    
    filename: str = Field(..., description="Original filename")
    file_type: str = Field(..., description="File type extension")
    file_size: int = Field(..., description="File size in bytes")
    
    @field_validator("file_type")
    def validate_file_type(cls, v):
        """Validate file type is supported."""
        allowed = [".docx", ".pdf", ".xlsx", ".txt"]
        if v.lower() not in allowed:
            raise ValueError(f"File type must be one of: {', '.join(allowed)}")
        return v.lower()


class RFPProcessRequest(BaseModel):
    """Schema for initiating RFP processing."""
    
    llm_provider: LLMProvider = Field(
        default=LLMProvider.OPENAI,
        description="LLM provider to use for processing"
    )
    llm_model: Optional[str] = Field(
        None,
        description="Specific model to use (uses default if not specified)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "llm_provider": "openai",
                "llm_model": "gpt-3.5-turbo"
            }
        }


class QuestionUpdate(BaseModel):
    """Schema for updating a question's answer during review."""
    
    answer: Optional[str] = Field(None, description="Updated answer text")
    status: Optional[str] = Field(None, description="Updated status")
    user_edited: Optional[bool] = Field(None, description="Mark as user-edited")
    notes: Optional[str] = Field(None, description="User notes")
    
    class Config:
        json_schema_extra = {
            "example": {
                "answer": "Updated answer text here",
                "status": "accepted",
                "user_edited": True,
                "notes": "Verified with legal team"
            }
        }


class RFPDocumentUpdate(BaseModel):
    """Schema for updating RFP document metadata."""
    
    status: Optional[RFPStatus] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "completed"
            }
        }


# ============================================================================
# RESPONSE SCHEMAS
# ============================================================================

class QuestionResponse(BaseModel):
    """Schema for a single question in the response."""
    
    id: str = Field(..., description="Question ID")
    text: str = Field(..., description="Question text")
    location: Optional[dict] = Field(None, description="Location in document")
    context: Optional[str] = Field(None, description="Surrounding context")
    answer: Optional[str] = Field(None, description="Answer text")
    confidence: Optional[int] = Field(None, description="Confidence score (0-100)")
    source: Optional[str] = Field(None, description="Answer source")
    qa_library_id: Optional[int] = Field(None, description="Q&A library entry ID")
    status: str = Field(..., description="Question status")
    user_edited: bool = Field(default=False, description="User edited flag")
    recommended_stakeholder: Optional[str] = Field(None, description="Recommended contact")
    notes: Optional[str] = Field(None, description="User notes")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "q1",
                "text": "What is your company's annual revenue?",
                "location": {"page": 3, "section": "2.1"},
                "context": "Financial Information section...",
                "answer": "Our annual revenue for 2024 was $50M",
                "confidence": 92,
                "source": "qa_library",
                "qa_library_id": 42,
                "status": "auto_populated",
                "user_edited": False,
                "recommended_stakeholder": None,
                "notes": None
            }
        }


class RFPDocumentResponse(BaseModel):
    """Schema for RFP document response."""
    
    id: int = Field(..., description="RFP document ID")
    filename: str = Field(..., description="Original filename")
    file_type: str = Field(..., description="File type")
    file_size: Optional[int] = Field(None, description="File size in bytes")
    status: str = Field(..., description="Processing status")
    
    llm_provider: Optional[str] = Field(None, description="LLM provider used")
    llm_model: Optional[str] = Field(None, description="LLM model used")
    
    total_questions: int = Field(default=0, description="Total questions found")
    answered_questions: int = Field(default=0, description="Questions with answers")
    high_confidence_count: int = Field(default=0, description="High confidence answers")
    mid_confidence_count: int = Field(default=0, description="Mid confidence answers")
    low_confidence_count: int = Field(default=0, description="Low confidence answers")
    
    processing_duration_seconds: Optional[int] = Field(None, description="Processing time")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "filename": "sample_rfp.docx",
                "file_type": ".docx",
                "file_size": 1048576,
                "status": "review",
                "llm_provider": "openai",
                "llm_model": "gpt-3.5-turbo",
                "total_questions": 47,
                "answered_questions": 32,
                "high_confidence_count": 28,
                "mid_confidence_count": 4,
                "low_confidence_count": 15,
                "processing_duration_seconds": 180,
                "error_message": None,
                "created_at": "2025-11-09T10:30:00",
                "updated_at": "2025-11-09T10:33:00"
            }
        }


class RFPDetailResponse(RFPDocumentResponse):
    """Extended RFP response with questions included."""
    
    questions: list[QuestionResponse] = Field(
        default_factory=list,
        description="List of all questions"
    )
    
    class Config:
        from_attributes = True


class RFPListResponse(BaseModel):
    """Schema for list of RFP documents."""
    
    rfps: list[RFPDocumentResponse] = Field(..., description="List of RFP documents")
    total: int = Field(..., description="Total count")
    
    class Config:
        json_schema_extra = {
            "example": {
                "rfps": [
                    {
                        "id": 1,
                        "filename": "sample_rfp.docx",
                        "status": "completed",
                        "total_questions": 47
                    }
                ],
                "total": 1
            }
        }


class ExportRequest(BaseModel):
    """Schema for export request."""
    
    format: str = Field(..., description="Export format")
    include_unanswered: bool = Field(
        default=True,
        description="Include unanswered questions in export"
    )
    
    @field_validator("format")
    def validate_format(cls, v):
        """Validate export format."""
        allowed = ["original", "pdf", "both"]
        if v.lower() not in allowed:
            raise ValueError(f"Format must be one of: {', '.join(allowed)}")
        return v.lower()
    
    class Config:
        json_schema_extra = {
            "example": {
                "format": "both",
                "include_unanswered": True
            }
        }


class ExportResponse(BaseModel):
    """Schema for export response."""
    
    success: bool = Field(..., description="Export success status")
    message: str = Field(..., description="Status message")
    files: list[dict] = Field(..., description="Generated export files")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Export completed successfully",
                "files": [
                    {
                        "format": "docx",
                        "filename": "sample_rfp_completed.docx",
                        "download_url": "/api/exports/sample_rfp_completed.docx"
                    },
                    {
                        "format": "pdf",
                        "filename": "sample_rfp_completed.pdf",
                        "download_url": "/api/exports/sample_rfp_completed.pdf"
                    }
                ]
            }
        }
