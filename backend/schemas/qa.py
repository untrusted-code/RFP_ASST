"""
RFP Assistant - Q&A Library Pydantic Schemas

Schemas for Q&A library request/response validation.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ============================================================================
# REQUEST SCHEMAS
# ============================================================================

class QALibraryCreate(BaseModel):
    """Schema for creating a Q&A library entry."""
    
    question: str = Field(..., min_length=1, max_length=1000, description="Question text")
    answer: str = Field(..., min_length=1, description="Answer text (verbatim)")
    category: Optional[str] = Field(None, max_length=100, description="Optional category")
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "What is your company's annual revenue?",
                "answer": "Our annual revenue for fiscal year 2024 was $50 million.",
                "category": "financial"
            }
        }


class QALibraryBulkUpload(BaseModel):
    """Schema for bulk Q&A library upload (CSV data)."""
    
    entries: list[QALibraryCreate] = Field(..., description="List of Q&A entries")
    replace_existing: bool = Field(
        default=True,
        description="Whether to replace all existing entries"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "entries": [
                    {
                        "question": "What is your company's annual revenue?",
                        "answer": "Our annual revenue for 2024 was $50M.",
                        "category": "financial"
                    },
                    {
                        "question": "How many employees?",
                        "answer": "We have 150 employees.",
                        "category": "company"
                    }
                ],
                "replace_existing": True
            }
        }


# ============================================================================
# RESPONSE SCHEMAS
# ============================================================================

class QALibraryResponse(BaseModel):
    """Schema for Q&A library entry response."""
    
    id: int = Field(..., description="Q&A entry ID")
    question: str = Field(..., description="Question text")
    answer: str = Field(..., description="Answer text (verbatim)")
    category: Optional[str] = Field(None, description="Category")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "question": "What is your company's annual revenue?",
                "answer": "Our annual revenue for fiscal year 2024 was $50 million.",
                "category": "financial",
                "created_at": "2025-11-09T10:00:00",
                "updated_at": "2025-11-09T10:00:00"
            }
        }


class QALibraryListResponse(BaseModel):
    """Schema for list of Q&A library entries."""
    
    entries: list[QALibraryResponse] = Field(..., description="List of Q&A entries")
    total: int = Field(..., description="Total count")
    categories: list[str] = Field(default_factory=list, description="Unique categories")
    
    class Config:
        json_schema_extra = {
            "example": {
                "entries": [
                    {
                        "id": 1,
                        "question": "What is your annual revenue?",
                        "answer": "Our annual revenue is $50M.",
                        "category": "financial"
                    }
                ],
                "total": 1,
                "categories": ["financial", "company", "security"]
            }
        }


class QALibraryUploadResponse(BaseModel):
    """Schema for Q&A library upload response."""
    
    success: bool = Field(..., description="Upload success status")
    message: str = Field(..., description="Status message")
    entries_created: int = Field(..., description="Number of entries created")
    entries_replaced: int = Field(..., description="Number of entries replaced")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Q&A library uploaded successfully",
                "entries_created": 20,
                "entries_replaced": 0
            }
        }
