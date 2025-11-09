"""
RFP Assistant - RFP Document Model

SQLAlchemy model for RFP documents.
The questions_json field is the single source of truth for all questions and answers.
"""

from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, JSON
from sqlalchemy.sql import func
from datetime import datetime

from database import Base


class RFPDocument(Base):
    """
    RFP Document model.
    
    Stores uploaded RFP documents and their processing state.
    The questions_json field contains all questions, answers, confidence scores,
    and review status in a structured JSON format.
    """
    
    __tablename__ = "rfp_documents"
    
    # ========================================================================
    # PRIMARY KEY
    # ========================================================================
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # ========================================================================
    # FILE METADATA
    # ========================================================================
    
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(10), nullable=False)  # docx, pdf, xlsx, txt
    file_size = Column(Integer, nullable=True)  # in bytes
    
    # ========================================================================
    # PROCESSING METADATA
    # ========================================================================
    
    status = Column(
        String(50), 
        nullable=False, 
        default="uploaded",
        index=True
    )
    # Status values: uploaded, processing, review, completed, error
    
    llm_provider = Column(String(50), nullable=True)  # openai, anthropic
    llm_model = Column(String(100), nullable=True)  # gpt-3.5-turbo, etc.
    
    # ========================================================================
    # QUESTIONS JSON (SINGLE SOURCE OF TRUTH)
    # ========================================================================
    
    questions_json = Column(JSON, nullable=True)
    # Structure:
    # {
    #   "rfp_id": "rfp_123",
    #   "questions": [
    #     {
    #       "id": "q1",
    #       "text": "Question text",
    #       "location": {"page": 3, "section": "2.1"},
    #       "context": "Surrounding text...",
    #       "answer": "Answer text or null",
    #       "confidence": 92,
    #       "source": "qa_library|user_history|ai_generated",
    #       "qa_library_id": "qa_042",
    #       "status": "pending|auto_populated|accepted",
    #       "user_edited": false,
    #       "recommended_stakeholder": "John Doe (Security Officer)",
    #       "notes": null
    #     }
    #   ]
    # }
    
    # ========================================================================
    # SUMMARY STATISTICS (denormalized for quick access)
    # ========================================================================
    
    total_questions = Column(Integer, default=0)
    answered_questions = Column(Integer, default=0)
    high_confidence_count = Column(Integer, default=0)
    mid_confidence_count = Column(Integer, default=0)
    low_confidence_count = Column(Integer, default=0)
    
    # ========================================================================
    # PROCESSING TIMESTAMPS
    # ========================================================================
    
    processing_started_at = Column(TIMESTAMP, nullable=True)
    processing_completed_at = Column(TIMESTAMP, nullable=True)
    processing_duration_seconds = Column(Integer, nullable=True)
    error_message = Column(Text, nullable=True)
    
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
        """String representation of RFP document."""
        return f"<RFPDocument(id={self.id}, filename='{self.filename}', status='{self.status}')>"
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "filename": self.filename,
            "file_type": self.file_type,
            "file_size": self.file_size,
            "status": self.status,
            "llm_provider": self.llm_provider,
            "llm_model": self.llm_model,
            "total_questions": self.total_questions,
            "answered_questions": self.answered_questions,
            "high_confidence_count": self.high_confidence_count,
            "mid_confidence_count": self.mid_confidence_count,
            "low_confidence_count": self.low_confidence_count,
            "processing_duration_seconds": self.processing_duration_seconds,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
    
    def update_statistics(self) -> None:
        """
        Update summary statistics from questions_json.
        Should be called after modifying questions_json.
        """
        if not self.questions_json or "questions" not in self.questions_json:
            self.total_questions = 0
            self.answered_questions = 0
            self.high_confidence_count = 0
            self.mid_confidence_count = 0
            self.low_confidence_count = 0
            return
        
        questions = self.questions_json.get("questions", [])
        self.total_questions = len(questions)
        
        answered = 0
        high_conf = 0
        mid_conf = 0
        low_conf = 0
        
        for q in questions:
            # Count answered questions
            if q.get("answer") and q.get("answer") != "":
                answered += 1
            
            # Count by confidence
            confidence = q.get("confidence", 0)
            if confidence >= 90:
                high_conf += 1
            elif confidence >= 70:
                mid_conf += 1
            else:
                low_conf += 1
        
        self.answered_questions = answered
        self.high_confidence_count = high_conf
        self.mid_confidence_count = mid_conf
        self.low_confidence_count = low_conf
    
    def get_question_by_id(self, question_id: str) -> dict | None:
        """
        Get a specific question from questions_json by ID.
        
        Args:
            question_id: The question ID to find
            
        Returns:
            dict: The question object or None if not found
        """
        if not self.questions_json or "questions" not in self.questions_json:
            return None
        
        questions = self.questions_json.get("questions", [])
        for q in questions:
            if q.get("id") == question_id:
                return q
        
        return None
    
    def update_question(self, question_id: str, updates: dict) -> bool:
        """
        Update a specific question in questions_json.
        
        Args:
            question_id: The question ID to update
            updates: Dictionary of fields to update
            
        Returns:
            bool: True if question was found and updated, False otherwise
        """
        if not self.questions_json or "questions" not in self.questions_json:
            return False
        
        questions = self.questions_json.get("questions", [])
        for i, q in enumerate(questions):
            if q.get("id") == question_id:
                # Update fields
                questions[i].update(updates)
                
                # Mark questions_json as modified for SQLAlchemy
                self.questions_json = dict(self.questions_json)
                
                # Update statistics
                self.update_statistics()
                
                return True
        
        return False
