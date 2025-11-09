"""
RFP Assistant - Stakeholder Model

SQLAlchemy model for stakeholders (subject matter experts).
Used to recommend contacts for questions needing research.
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, TIMESTAMP
from sqlalchemy.sql import func

from database import Base


class Stakeholder(Base):
    """
    Stakeholder model.
    
    Stores contact information for subject matter experts.
    Used to recommend who to contact for questions that need research.
    Phase 0: CSV import only (no in-app CRUD yet)
    """
    
    __tablename__ = "stakeholders"
    
    # ========================================================================
    # PRIMARY KEY
    # ========================================================================
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # ========================================================================
    # CONTACT INFORMATION
    # ========================================================================
    
    name = Column(String(255), nullable=False, index=True)
    email = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    
    # ========================================================================
    # ROLE & EXPERTISE
    # ========================================================================
    
    title = Column(String(255), nullable=True)
    # Job title (e.g., "Chief Information Security Officer")
    
    department = Column(String(255), nullable=True)
    # Department (e.g., "Security", "Finance", "Legal")
    
    expertise = Column(Text, nullable=True)
    # Free-text description of expertise areas
    # Used by LLM to match questions to stakeholders
    # Example: "Cybersecurity, compliance certifications, data privacy"
    
    # ========================================================================
    # ADDITIONAL CONTACT METADATA
    # ========================================================================
    
    contact_info = Column(Text, nullable=True)
    # Additional contact details (office location, extension, etc.)
    
    notes = Column(Text, nullable=True)
    # Optional notes about when to contact this person
    
    # ========================================================================
    # STATUS
    # ========================================================================
    
    active = Column(Boolean, default=True, index=True)
    # Whether this stakeholder is currently active/available
    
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
        """String representation of stakeholder."""
        return f"<Stakeholder(id={self.id}, name='{self.name}', title='{self.title}', active={self.active})>"
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "title": self.title,
            "department": self.department,
            "expertise": self.expertise,
            "contact_info": self.contact_info,
            "notes": self.notes,
            "active": self.active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
    
    def to_recommendation_dict(self) -> dict:
        """
        Convert to simplified dictionary for stakeholder recommendations.
        Only includes essential fields for display to users.
        """
        return {
            "name": self.name,
            "title": self.title,
            "department": self.department,
            "email": self.email,
            "phone": self.phone,
            "contact_info": self.contact_info,
        }
    
    def get_display_name(self) -> str:
        """
        Get formatted display name for stakeholder recommendations.
        
        Returns:
            str: Formatted name (e.g., "John Doe (CISO, Security)")
        """
        parts = [self.name]
        
        if self.title and self.department:
            parts.append(f"({self.title}, {self.department})")
        elif self.title:
            parts.append(f"({self.title})")
        elif self.department:
            parts.append(f"({self.department})")
        
        return " ".join(parts)
    
    @classmethod
    def from_csv_row(cls, row: dict) -> "Stakeholder":
        """
        Create Stakeholder instance from CSV row.
        
        Args:
            row: Dictionary with stakeholder data
            
        Returns:
            Stakeholder: New instance
        """
        return cls(
            name=row.get("name", ""),
            email=row.get("email"),
            phone=row.get("phone"),
            title=row.get("title"),
            department=row.get("department"),
            expertise=row.get("expertise"),
            contact_info=row.get("contact_info"),
            notes=row.get("notes"),
            active=row.get("active", "true").lower() in ("true", "1", "yes"),
        )
