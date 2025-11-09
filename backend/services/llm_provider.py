"""
RFP Assistant - LLM Provider Service

Abstract interface for LLM providers with OpenAI and Anthropic implementations.
Provides clean abstraction for swapping models and providers.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import openai
import anthropic
import logging
import json
import time

from config import settings

logger = logging.getLogger(__name__)


# ============================================================================
# ABSTRACT BASE CLASS
# ============================================================================

class LLMProvider(ABC):
    """Abstract base class for LLM providers."""
    
    def __init__(self, model: Optional[str] = None):
        """
        Initialize LLM provider.
        
        Args:
            model: Specific model to use (uses default if None)
        """
        self.model = model
    
    @abstractmethod
    def extract_questions(self, document_text: str) -> List[Dict[str, Any]]:
        """
        Extract questions from document text.
        
        Args:
            document_text: The text content of the document
            
        Returns:
            List of question dictionaries with structure:
            {
                "text": "Question text",
                "location": {"page": 3, "section": "2.1"},
                "context": "Surrounding context..."
            }
        """
        pass
    
    @abstractmethod
    def match_questions(
        self, 
        questions: List[str], 
        qa_library: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Match questions to Q&A library.
        
        Args:
            questions: List of question texts to match
            qa_library: List of Q&A entries with id, question, answer
            
        Returns:
            List of matches with structure:
            {
                "question_text": "...",
                "matched_qa_id": 42 or None,
                "confidence": 85,
                "answer": "Verbatim answer text"
            }
        """
        pass


# ============================================================================
# OPENAI IMPLEMENTATION
# ============================================================================

class OpenAIProvider(LLMProvider):
    """OpenAI GPT implementation of LLM provider."""
    
    def __init__(self, model: Optional[str] = None):
        """Initialize OpenAI provider."""
        super().__init__(model or settings.openai_model)
        
        if not settings.openai_api_key:
            raise ValueError("OpenAI API key not set in environment")
        
        self.client = openai.OpenAI(api_key=settings.openai_api_key)
        logger.info(f"Initialized OpenAI provider with model: {self.model}")
    
    def extract_questions(self, document_text: str) -> List[Dict[str, Any]]:
        """Extract questions using OpenAI."""
        logger.info(f"Extracting questions using OpenAI {self.model}")
        
        prompt = self._build_extraction_prompt(document_text)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at analyzing RFP documents and extracting questions."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,  # Low temperature for consistent extraction
                max_tokens=4000,
            )
            
            content = response.choices[0].message.content
            logger.debug(f"OpenAI response: {content[:200]}...")
            
            # Parse JSON response
            questions = self._parse_questions_response(content)
            logger.info(f"Extracted {len(questions)} questions")
            
            return questions
            
        except Exception as e:
            logger.error(f"Error extracting questions with OpenAI: {e}")
            raise
    
    def match_questions(
        self, 
        questions: List[str], 
        qa_library: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Match questions using OpenAI."""
        logger.info(f"Matching {len(questions)} questions using OpenAI {self.model}")
        
        prompt = self._build_matching_prompt(questions, qa_library)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at matching similar questions and providing confidence scores."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,  # Low temperature for consistent matching
                max_tokens=2000,
            )
            
            content = response.choices[0].message.content
            logger.debug(f"OpenAI response: {content[:200]}...")
            
            # Parse JSON response
            matches = self._parse_matching_response(content, qa_library)
            logger.info(f"Matched {len(matches)} questions")
            
            return matches
            
        except Exception as e:
            logger.error(f"Error matching questions with OpenAI: {e}")
            raise
    
    @staticmethod
    def _build_extraction_prompt(document_text: str) -> str:
        """Build prompt for question extraction."""
        return f"""Extract all questions from this RFP document. For each question, identify:
1. The complete question text
2. Its location (page number, section if available)
3. Surrounding context (1-2 sentences before/after)

Return ONLY valid JSON in this format (no markdown, no code blocks):
{{
  "questions": [
    {{
      "text": "What is your company's annual revenue?",
      "location": {{"page": 3, "section": "2.1"}},
      "context": "Financial Information: Please provide details about..."
    }}
  ]
}}

Document text:
{document_text}

Return ONLY the JSON object, nothing else."""
    
    @staticmethod
    def _build_matching_prompt(
        questions: List[str], 
        qa_library: List[Dict[str, Any]]
    ) -> str:
        """Build prompt for question matching."""
        qa_list = "\n".join([
            f"{qa['id']}. Q: {qa['question'][:100]}..."
            for qa in qa_library
        ])
        
        question_list = "\n".join([
            f"{i+1}. {q}"
            for i, q in enumerate(questions)
        ])
        
        return f"""Match these RFP questions to the Q&A library below. For each question:
1. Find the best matching Q&A entry (or null if no good match)
2. Provide a confidence score (0-100)
3. Brief reasoning for the match

Q&A Library:
{qa_list}

Questions to match:
{question_list}

Return ONLY valid JSON in this format (no markdown, no code blocks):
{{
  "matches": [
    {{
      "question_index": 0,
      "matched_qa_id": 42,
      "confidence": 95,
      "reasoning": "Exact match on revenue question"
    }},
    {{
      "question_index": 1,
      "matched_qa_id": null,
      "confidence": 0,
      "reasoning": "No relevant Q&A entry found"
    }}
  ]
}}

Return ONLY the JSON object, nothing else."""
    
    @staticmethod
    def _parse_questions_response(response: str) -> List[Dict[str, Any]]:
        """Parse questions from LLM response."""
        try:
            # Remove markdown code blocks if present
            response = response.replace("```json", "").replace("```", "").strip()
            
            data = json.loads(response)
            return data.get("questions", [])
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse questions JSON: {e}")
            logger.error(f"Response was: {response}")
            return []
    
    @staticmethod
    def _parse_matching_response(
        response: str, 
        qa_library: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Parse matching results from LLM response."""
        try:
            # Remove markdown code blocks if present
            response = response.replace("```json", "").replace("```", "").strip()
            
            data = json.loads(response)
            matches = data.get("matches", [])
            
            # Enrich with actual answers from Q&A library
            qa_map = {qa["id"]: qa for qa in qa_library}
            
            for match in matches:
                qa_id = match.get("matched_qa_id")
                if qa_id and qa_id in qa_map:
                    match["answer"] = qa_map[qa_id]["answer"]
                else:
                    match["answer"] = None
            
            return matches
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse matching JSON: {e}")
            logger.error(f"Response was: {response}")
            return []


# ============================================================================
# ANTHROPIC IMPLEMENTATION
# ============================================================================

class AnthropicProvider(LLMProvider):
    """Anthropic Claude implementation of LLM provider."""
    
    def __init__(self, model: Optional[str] = None):
        """Initialize Anthropic provider."""
        super().__init__(model or settings.anthropic_model)
        
        if not settings.anthropic_api_key:
            raise ValueError("Anthropic API key not set in environment")
        
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        logger.info(f"Initialized Anthropic provider with model: {self.model}")
    
    def extract_questions(self, document_text: str) -> List[Dict[str, Any]]:
        """Extract questions using Anthropic Claude."""
        logger.info(f"Extracting questions using Anthropic {self.model}")
        
        prompt = OpenAIProvider._build_extraction_prompt(document_text)
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4000,
                temperature=0.1,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            content = response.content[0].text
            logger.debug(f"Anthropic response: {content[:200]}...")
            
            # Parse JSON response
            questions = OpenAIProvider._parse_questions_response(content)
            logger.info(f"Extracted {len(questions)} questions")
            
            return questions
            
        except Exception as e:
            logger.error(f"Error extracting questions with Anthropic: {e}")
            raise
    
    def match_questions(
        self, 
        questions: List[str], 
        qa_library: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Match questions using Anthropic Claude."""
        logger.info(f"Matching {len(questions)} questions using Anthropic {self.model}")
        
        prompt = OpenAIProvider._build_matching_prompt(questions, qa_library)
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                temperature=0.1,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            content = response.content[0].text
            logger.debug(f"Anthropic response: {content[:200]}...")
            
            # Parse JSON response
            matches = OpenAIProvider._parse_matching_response(content, qa_library)
            logger.info(f"Matched {len(matches)} questions")
            
            return matches
            
        except Exception as e:
            logger.error(f"Error matching questions with Anthropic: {e}")
            raise


# ============================================================================
# FACTORY FUNCTION
# ============================================================================

def get_llm_provider(
    provider: str = "openai", 
    model: Optional[str] = None
) -> LLMProvider:
    """
    Factory function to get LLM provider instance.
    
    Args:
        provider: Provider name ("openai" or "anthropic")
        model: Specific model to use (uses default if None)
        
    Returns:
        LLMProvider instance
    """
    provider = provider.lower()
    
    if provider == "openai":
        return OpenAIProvider(model)
    elif provider == "anthropic":
        return AnthropicProvider(model)
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")
