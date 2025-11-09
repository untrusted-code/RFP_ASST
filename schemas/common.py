"""
RFP Assistant - Common Pydantic Schemas

Shared schemas used across different modules.
"""

from pydantic import BaseModel, Field
from typing import Optional, Any


class StatusResponse(BaseModel):
    """Generic status response."""
    
    success: bool = Field(..., description="Whether the operation succeeded")
    message: str = Field(..., description="Status message")
    data: Optional[Any] = Field(None, description="Optional data payload")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Operation completed successfully",
                "data": {"id": 123}
            }
        }


class ErrorResponse(BaseModel):
    """Error response."""
    
    success: bool = Field(default=False, description="Always False for errors")
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[dict] = Field(None, description="Additional error details")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "error": "ValidationError",
                "message": "Invalid file type",
                "details": {"allowed_types": [".docx", ".pdf", ".xlsx", ".txt"]}
            }
        }


class PaginationParams(BaseModel):
    """Pagination parameters."""
    
    page: int = Field(default=1, ge=1, description="Page number (1-indexed)")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page")
    
    @property
    def skip(self) -> int:
        """Calculate skip value for database queries."""
        return (self.page - 1) * self.page_size
    
    @property
    def limit(self) -> int:
        """Get limit value for database queries."""
        return self.page_size


class PaginatedResponse(BaseModel):
    """Paginated response wrapper."""
    
    items: list = Field(..., description="List of items")
    total: int = Field(..., description="Total number of items")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Items per page")
    total_pages: int = Field(..., description="Total number of pages")
    
    class Config:
        json_schema_extra = {
            "example": {
                "items": [{"id": 1}, {"id": 2}],
                "total": 100,
                "page": 1,
                "page_size": 20,
                "total_pages": 5
            }
        }
