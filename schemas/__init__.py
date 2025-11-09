"""
RFP Assistant - Pydantic Schemas

This package contains all Pydantic models for request/response validation.
"""

from schemas.rfp import (
    RFPDocumentCreate,
    RFPDocumentResponse,
    RFPDocumentUpdate,
    RFPProcessRequest,
    QuestionUpdate,
)
from schemas.qa import (
    QALibraryResponse,
    QALibraryCreate,
)
from schemas.common import (
    StatusResponse,
    ErrorResponse,
)

__all__ = [
    # RFP schemas
    "RFPDocumentCreate",
    "RFPDocumentResponse",
    "RFPDocumentUpdate",
    "RFPProcessRequest",
    "QuestionUpdate",
    # Q&A schemas
    "QALibraryResponse",
    "QALibraryCreate",
    # Common schemas
    "StatusResponse",
    "ErrorResponse",
]
