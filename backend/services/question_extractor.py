"""
RFP Assistant - Question Extractor Service

Extracts questions from processed documents using LLM.
Handles document chunking and combines results.
"""

from typing import List, Dict, Any
import logging
import uuid

from services.llm_provider import LLMProvider
from services.document_processor import chunk_text
from config import settings

logger = logging.getLogger(__name__)


# ============================================================================
# QUESTION EXTRACTOR CLASS
# ============================================================================

class QuestionExtractor:
    """
    Extract questions from RFP documents using LLM.
    
    Handles:
    - Document chunking for large files
    - LLM-based question extraction
    - Question ID assignment
    - Combining results from multiple chunks
    """
    
    def __init__(self, llm_provider: LLMProvider):
        """
        Initialize question extractor.
        
        Args:
            llm_provider: LLM provider instance to use for extraction
        """
        self.llm = llm_provider
        self.chunk_size = settings.chunk_size
        self.chunk_overlap = settings.chunk_overlap
    
    def extract(
        self, 
        document_text: str, 
        rfp_id: int
    ) -> Dict[str, Any]:
        """
        Extract questions from document text.
        
        Args:
            document_text: Full text content of the document
            rfp_id: RFP document ID for reference
            
        Returns:
            dict: Questions JSON structure with:
                - rfp_id: Reference to RFP document
                - questions: List of question objects
        """
        logger.info(f"Extracting questions from document (RFP ID: {rfp_id})")
        logger.info(f"Document length: {len(document_text)} characters")
        
        # Check if chunking is needed
        if len(document_text) <= self.chunk_size:
            logger.info("Document fits in single chunk")
            questions = self._extract_from_chunk(document_text, chunk_index=0)
        else:
            logger.info("Document requires chunking")
            questions = self._extract_from_chunks(document_text)
        
        # Build Questions JSON structure
        questions_json = self._build_questions_json(
            rfp_id=rfp_id,
            questions=questions
        )
        
        logger.info(f"Extracted {len(questions)} questions total")
        
        return questions_json
    
    # ========================================================================
    # PRIVATE METHODS
    # ========================================================================
    
    def _extract_from_chunks(self, document_text: str) -> List[Dict[str, Any]]:
        """
        Extract questions from a large document by processing chunks.
        
        Args:
            document_text: Full document text
            
        Returns:
            list: Combined list of questions from all chunks
        """
        # Split into chunks
        chunks = chunk_text(
            document_text,
            chunk_size=self.chunk_size,
            overlap=self.chunk_overlap
        )
        
        logger.info(f"Processing {len(chunks)} chunks")
        
        all_questions = []
        
        for i, chunk in enumerate(chunks):
            logger.info(f"Processing chunk {i+1}/{len(chunks)}")
            
            chunk_questions = self._extract_from_chunk(chunk, chunk_index=i)
            all_questions.extend(chunk_questions)
            
            logger.info(f"Found {len(chunk_questions)} questions in chunk {i+1}")
        
        # Remove duplicates (questions that appear across chunk boundaries)
        unique_questions = self._deduplicate_questions(all_questions)
        
        logger.info(f"Total questions after deduplication: {len(unique_questions)}")
        
        return unique_questions
    
    def _extract_from_chunk(
        self, 
        chunk_text: str, 
        chunk_index: int
    ) -> List[Dict[str, Any]]:
        """
        Extract questions from a single chunk using LLM.
        
        Args:
            chunk_text: Text chunk to process
            chunk_index: Index of this chunk (for logging)
            
        Returns:
            list: Questions found in this chunk
        """
        try:
            # Call LLM to extract questions
            questions = self.llm.extract_questions(chunk_text)
            
            # Add chunk_index to location for context
            for q in questions:
                if "location" not in q:
                    q["location"] = {}
                q["location"]["chunk_index"] = chunk_index
            
            return questions
            
        except Exception as e:
            logger.error(f"Error extracting questions from chunk {chunk_index}: {e}")
            return []
    
    def _deduplicate_questions(
        self, 
        questions: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Remove duplicate questions that may appear across chunk boundaries.
        
        Uses simple text similarity - if two questions are very similar,
        keep only the first occurrence.
        
        Args:
            questions: List of all questions
            
        Returns:
            list: Deduplicated questions
        """
        if len(questions) <= 1:
            return questions
        
        unique = []
        seen_texts = set()
        
        for q in questions:
            # Normalize question text for comparison
            q_text = q.get("text", "").lower().strip()
            
            # Simple deduplication: exact match after normalization
            if q_text and q_text not in seen_texts:
                unique.append(q)
                seen_texts.add(q_text)
        
        duplicates_removed = len(questions) - len(unique)
        if duplicates_removed > 0:
            logger.info(f"Removed {duplicates_removed} duplicate questions")
        
        return unique
    
    def _build_questions_json(
        self, 
        rfp_id: int, 
        questions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Build the Questions JSON structure.
        
        Args:
            rfp_id: RFP document ID
            questions: List of extracted questions
            
        Returns:
            dict: Complete Questions JSON structure
        """
        # Assign IDs to questions
        for i, q in enumerate(questions):
            # Generate unique ID
            q["id"] = f"q{i+1}"
            
            # Ensure required fields exist
            if "text" not in q:
                q["text"] = ""
            
            if "location" not in q:
                q["location"] = {}
            
            if "context" not in q:
                q["context"] = ""
            
            # Initialize answer fields
            q["answer"] = None
            q["confidence"] = None
            q["source"] = None
            q["qa_library_id"] = None
            q["status"] = "pending"
            q["user_edited"] = False
            q["recommended_stakeholder"] = None
            q["notes"] = None
        
        # Build final structure
        questions_json = {
            "rfp_id": f"rfp_{rfp_id}",
            "questions": questions
        }
        
        return questions_json


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def validate_questions_json(questions_json: Dict[str, Any]) -> bool:
    """
    Validate the structure of Questions JSON.
    
    Args:
        questions_json: Questions JSON to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    required_top_level = ["rfp_id", "questions"]
    
    # Check top-level keys
    for key in required_top_level:
        if key not in questions_json:
            logger.error(f"Missing required key: {key}")
            return False
    
    # Check questions is a list
    if not isinstance(questions_json["questions"], list):
        logger.error("'questions' must be a list")
        return False
    
    # Validate each question
    required_question_fields = ["id", "text", "status"]
    
    for i, q in enumerate(questions_json["questions"]):
        for field in required_question_fields:
            if field not in q:
                logger.error(f"Question {i} missing required field: {field}")
                return False
    
    return True
