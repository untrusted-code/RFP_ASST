"""
RFP Assistant - Q&A Library Model

SQLAlchemy model for the Q&A library containing approved verbatim answers.
These answers must NEVER be modified by the AI.
"""

from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, ARRAY
from sqlalchemy.sql import func

from database import Base


class QALibrary(Base):
    """
    Q&A Library model.
    
    Stores the official Q&A library with approved verbatim answers.
    These answers must be returned exactly as-is, never modified.
    Managed via CSV upload (full replacement, not incremental edits).
    """
    
    __tablename__ = "qa_library"
    
    # ========================================================================
    # PRIMARY KEY
    # ========================================================================
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # ========================================================================
    # Q&A CONTENT
    # ========================================================================
    
    question = Column(String(1000), nullable=False)
    # The question text from the approved Q&A library
    
    answer = Column(Text, nullable=False)
    # The approved verbatim answer
    # CRITICAL: Must be returned exactly as-is, never modified by AI
    
    # ========================================================================
    # CATEGORIZATION (Optional)
    # ========================================================================
    
    category = Column(String(100), nullable=True, index=True)
    # Optional category for organization: financial, security, technical, etc.
    
    # ========================================================================
    # METADATA (Future Enhancement)
    # ========================================================================
    
    tags = Column(ARRAY(String), nullable=True)
    # Array of tags for better matching and categorization
    
    keywords = Column(ARRAY(String), nullable=True)
    # Array of keywords for search optimization
    
    # ========================================================================
    # AUDIT TIMESTAMPS
    # ========================================================================
    
    created_at = Column(
        TIMESTAMP,
        nullable=False,
        server_default=func.current_timestamp()
    )
    
    updated_at = Column(
        TIMESTAMP,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp()
    )
    
    # ========================================================================
    # METHODS
    # ========================================================================
    
    def __repr__(self) -> str:
        """String representation of Q&A entry."""
        question_preview = self.question[:50] + "..." if len(self.question) > 50 else self.question
        return f"<QALibrary(id={self.id}, question='{question_preview}', category='{self.category}')>"
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "question": self.question,
            "answer": self.answer,
            "category": self.category,
            "tags": self.tags,
            "keywords": self.keywords,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
    
    def to_matching_dict(self) -> dict:
        """
        Convert to simplified dictionary for LLM matching.
        Only includes essential fields to reduce token usage.
        """
        return {
            "id": self.id,
            "question": self.question,
            "answer": self.answer,
            "category": self.category,
        }
    
    @classmethod
    def from_csv_row(cls, row: dict) -> "QALibrary":
        """
        Create QALibrary instance from CSV row.
        
        Args:
            row: Dictionary with keys: id, question, answer, category
            
        Returns:
            QALibrary: New instance
        """
        return cls(
            question=row.get("question", ""),
            answer=row.get("answer", ""),
            category=row.get("category"),
        )
