"""
RFP Assistant - Question Matcher Service

Matches extracted questions to Q&A library using LLM.
Handles batching, confidence scoring, and stakeholder recommendations.
"""

from typing import List, Dict, Any, Optional
import logging
from sqlalchemy.orm import Session

from services.llm_provider import LLMProvider
from models.qa_library import QALibrary
from models.stakeholder import Stakeholder
from config import settings

logger = logging.getLogger(__name__)


# ============================================================================
# QUESTION MATCHER CLASS
# ============================================================================

class QuestionMatcher:
    """
    Match questions to Q&A library using LLM.
    
    Handles:
    - Batching questions for efficient LLM calls
    - Confidence scoring
    - Stakeholder recommendations for low-confidence matches
    - Updating Questions JSON with matches
    """
    
    def __init__(self, llm_provider: LLMProvider, db_session: Session):
        """
        Initialize question matcher.
        
        Args:
            llm_provider: LLM provider instance to use for matching
            db_session: Database session for Q&A library access
        """
        self.llm = llm_provider
        self.db = db_session
        self.batch_size = settings.question_batch_size
        
        # Confidence thresholds
        self.high_confidence = settings.high_confidence
        self.mid_confidence = settings.mid_confidence
        self.low_confidence = settings.low_confidence
    
    def match(self, questions_json: Dict[str, Any]) -> Dict[str, Any]:
        """
        Match all questions in Questions JSON to Q&A library.
        
        Args:
            questions_json: Questions JSON structure with extracted questions
            
        Returns:
            dict: Updated Questions JSON with matched answers
        """
        questions = questions_json.get("questions", [])
        logger.info(f"Matching {len(questions)} questions to Q&A library")
        
        # Load Q&A library
        qa_library = self._load_qa_library()
        logger.info(f"Loaded {len(qa_library)} Q&A entries")
        
        if not qa_library:
            logger.warning("Q&A library is empty - no matches possible")
            return questions_json
        
        # Load stakeholders for recommendations
        stakeholders = self._load_stakeholders()
        logger.info(f"Loaded {len(stakeholders)} stakeholders")
        
        # Process questions in batches
        batches = self._create_batches(questions)
        logger.info(f"Processing {len(batches)} batches of {self.batch_size} questions")
        
        for i, batch in enumerate(batches):
            logger.info(f"Processing batch {i+1}/{len(batches)}")
            self._process_batch(batch, qa_library, stakeholders)
        
        logger.info("Question matching complete")
        
        return questions_json
    
    # ========================================================================
    # PRIVATE METHODS - DATA LOADING
    # ========================================================================
    
    def _load_qa_library(self) -> List[Dict[str, Any]]:
        """
        Load Q&A library from database.
        
        Returns:
            list: Q&A library entries
        """
        try:
            qa_entries = self.db.query(QALibrary).all()
            
            # Convert to dict format for LLM
            return [entry.to_matching_dict() for entry in qa_entries]
            
        except Exception as e:
            logger.error(f"Error loading Q&A library: {e}")
            return []
    
    def _load_stakeholders(self) -> List[Dict[str, Any]]:
        """
        Load stakeholders from database.
        
        Returns:
            list: Stakeholder entries
        """
        try:
            stakeholder_entries = self.db.query(Stakeholder).filter(
                Stakeholder.active == True
            ).all()
            
            # Convert to dict format
            return [
                {
                    "id": s.id,
                    "name": s.name,
                    "title": s.title,
                    "department": s.department,
                    "expertise": s.expertise,
                    "display_name": s.get_display_name()
                }
                for s in stakeholder_entries
            ]
            
        except Exception as e:
            logger.error(f"Error loading stakeholders: {e}")
            return []
    
    # ========================================================================
    # PRIVATE METHODS - BATCHING
    # ========================================================================
    
    def _create_batches(
        self, 
        questions: List[Dict[str, Any]]
    ) -> List[List[Dict[str, Any]]]:
        """
        Split questions into batches for processing.
        
        Args:
            questions: List of all questions
            
        Returns:
            list: List of batches (each batch is a list of questions)
        """
        batches = []
        
        for i in range(0, len(questions), self.batch_size):
            batch = questions[i:i + self.batch_size]
            batches.append(batch)
        
        return batches
    
    # ========================================================================
    # PRIVATE METHODS - BATCH PROCESSING
    # ========================================================================
    
    def _process_batch(
        self,
        batch: List[Dict[str, Any]],
        qa_library: List[Dict[str, Any]],
        stakeholders: List[Dict[str, Any]]
    ) -> None:
        """
        Process a batch of questions through LLM matching.
        
        Args:
            batch: List of questions to process
            qa_library: Q&A library entries
            stakeholders: Stakeholder entries
        """
        # Extract question texts
        question_texts = [q.get("text", "") for q in batch]
        
        try:
            # Call LLM to match questions
            matches = self.llm.match_questions(question_texts, qa_library)
            
            # Update questions with matches
            for i, match in enumerate(matches):
                if i < len(batch):
                    self._update_question_with_match(
                        batch[i], 
                        match, 
                        stakeholders
                    )
        
        except Exception as e:
            logger.error(f"Error processing batch: {e}")
            # Mark questions in batch as needing research
            for q in batch:
                q["status"] = "needs_research"
                q["confidence"] = 0
    
    def _update_question_with_match(
        self,
        question: Dict[str, Any],
        match: Dict[str, Any],
        stakeholders: List[Dict[str, Any]]
    ) -> None:
        """
        Update a question with its match result.
        
        Args:
            question: Question object to update
            match: Match result from LLM
            stakeholders: List of stakeholders for recommendations
        """
        # Extract match details
        qa_id = match.get("matched_qa_id")
        confidence = match.get("confidence", 0)
        answer = match.get("answer")
        
        # Update question fields
        question["confidence"] = confidence
        question["qa_library_id"] = qa_id
        
        if answer:
            # Match found - use verbatim answer
            question["answer"] = answer
            question["source"] = "qa_library"
            
            # Set status based on confidence
            if confidence >= self.high_confidence:
                question["status"] = "auto_populated"
            elif confidence >= self.mid_confidence:
                question["status"] = "mid_confidence"
                # Recommend stakeholder for verification
                recommended = self._recommend_stakeholder(
                    question["text"],
                    stakeholders
                )
                question["recommended_stakeholder"] = recommended
            else:
                question["status"] = "needs_research"
                recommended = self._recommend_stakeholder(
                    question["text"],
                    stakeholders
                )
                question["recommended_stakeholder"] = recommended
        else:
            # No match found
            question["answer"] = None
            question["source"] = None
            question["status"] = "needs_research"
            
            # Recommend stakeholder
            recommended = self._recommend_stakeholder(
                question["text"],
                stakeholders
            )
            question["recommended_stakeholder"] = recommended
    
    # ========================================================================
    # PRIVATE METHODS - STAKEHOLDER RECOMMENDATIONS
    # ========================================================================
    
    def _recommend_stakeholder(
        self,
        question_text: str,
        stakeholders: List[Dict[str, Any]]
    ) -> Optional[str]:
        """
        Recommend a stakeholder for a question needing research.
        
        Uses simple keyword matching on stakeholder expertise.
        In future, could use LLM for better matching.
        
        Args:
            question_text: The question text
            stakeholders: List of available stakeholders
            
        Returns:
            str: Stakeholder display name or None
        """
        if not stakeholders:
            return None
        
        question_lower = question_text.lower()
        
        # Define keyword mappings to common topics
        topic_keywords = {
            "security": ["security", "cybersecurity", "data protection", "encryption", "breach", "vulnerability"],
            "finance": ["revenue", "pricing", "cost", "budget", "financial", "payment"],
            "legal": ["compliance", "gdpr", "hipaa", "legal", "contract", "liability"],
            "technical": ["api", "integration", "cloud", "platform", "technical", "architecture"],
            "support": ["support", "training", "implementation", "customer service"],
        }
        
        # Check which topics appear in the question
        question_topics = set()
        for topic, keywords in topic_keywords.items():
            if any(keyword in question_lower for keyword in keywords):
                question_topics.add(topic)
        
        # Find stakeholders matching these topics
        best_match = None
        best_match_count = 0
        
        for stakeholder in stakeholders:
            expertise = stakeholder.get("expertise", "").lower()
            
            # Count topic matches
            match_count = sum(
                1 for topic in question_topics 
                if topic in expertise
            )
            
            if match_count > best_match_count:
                best_match_count = match_count
                best_match = stakeholder.get("display_name")
        
        return best_match


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def calculate_statistics(questions_json: Dict[str, Any]) -> Dict[str, int]:
    """
    Calculate statistics from Questions JSON.
    
    Args:
        questions_json: Questions JSON structure
        
    Returns:
        dict: Statistics including total, answered, confidence counts
    """
    questions = questions_json.get("questions", [])
    
    stats = {
        "total_questions": len(questions),
        "answered_questions": 0,
        "high_confidence_count": 0,
        "mid_confidence_count": 0,
        "low_confidence_count": 0,
    }
    
    for q in questions:
        # Count answered
        if q.get("answer"):
            stats["answered_questions"] += 1
        
        # Count by confidence
        confidence = q.get("confidence", 0)
        if confidence >= settings.high_confidence:
            stats["high_confidence_count"] += 1
        elif confidence >= settings.mid_confidence:
            stats["mid_confidence_count"] += 1
        else:
            stats["low_confidence_count"] += 1
    
    return stats
