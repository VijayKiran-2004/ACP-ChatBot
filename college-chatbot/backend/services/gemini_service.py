"""
Google Gemini AI Service
Handles AI-powered responses using Google Gemini API
"""

# Optional import for Gemini AI
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    genai = None
    GEMINI_AVAILABLE = False

from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
import json

from core.config import settings

logger = logging.getLogger(__name__)

class GeminiService:
    """
    Service for Google Gemini AI integration
    """
    
    def __init__(self):
        self.model = None
        self.is_initialized = False
        self._initialize_gemini()
    
    def _initialize_gemini(self):
        """Initialize Gemini API"""
        try:
            if not GEMINI_AVAILABLE:
                logger.warning("Gemini AI not available - google-generativeai not installed")
                return
                
            if not settings.gemini_api_key:
                logger.warning("Gemini API key not provided. AI features will be limited.")
                return
            
            # Configure Gemini
            genai.configure(api_key=settings.gemini_api_key)
            
            # Initialize model
            self.model = genai.GenerativeModel(settings.gemini_model)
            self.is_initialized = True
            
            logger.info(f"Gemini service initialized with model: {settings.gemini_model}")
            
        except Exception as e:
            logger.error(f"Error initializing Gemini service: {e}")
            self.is_initialized = False
    
    def generate_response(self, 
                         query: str, 
                         context: Optional[str] = None,
                         conversation_history: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """
        Generate AI response using Gemini
        """
        try:
            if not self.is_initialized:
                return {
                    "response": "AI service is currently unavailable. Please try again later.",
                    "confidence": 0.0,
                    "source": "fallback"
                }
            
            # Build prompt with context
            prompt = self._build_prompt(query, context, conversation_history)
            
            # Generate response
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=settings.gemini_temperature,
                    max_output_tokens=settings.gemini_max_tokens,
                )
            )
            
            return {
                "response": response.text,
                "confidence": 0.9,  # Gemini typically has high confidence
                "source": "gemini",
                "model": settings.gemini_model,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating Gemini response: {e}")
            return {
                "response": "I apologize, but I encountered an error processing your request. Please try again.",
                "confidence": 0.0,
                "source": "error"
            }
    
    def _build_prompt(self, 
                     query: str, 
                     context: Optional[str] = None,
                     conversation_history: Optional[List[Dict]] = None) -> str:
        """
        Build comprehensive prompt for Gemini
        """
        system_prompt = """You are an AI assistant for a college website chatbot. Your role is to help students, faculty, and visitors navigate the college website and answer their questions about:

1. College portals and services (student portal, library, results, admissions, etc.)
2. Academic information (courses, schedules, exams, results)
3. Administrative processes (admissions, fees, attendance)
4. General college information

Guidelines:
- Be helpful, accurate, and concise
- If you don't know something, suggest contacting the relevant department
- For personal data queries, remind users to log in
- Provide specific links and directions when possible
- Maintain a friendly and professional tone
- If the query is about navigation, provide direct links and descriptions
- For academic queries, be specific about processes and requirements

Context about the college:
- This is a comprehensive college with multiple departments
- Students can access various portals for different services
- The college has modern facilities and digital services
- There are regular academic and administrative processes students need to follow"""

        # Add conversation history if available
        history_context = ""
        if conversation_history:
            history_context = "\n\nRecent conversation:\n"
            for msg in conversation_history[-3:]:  # Last 3 messages
                history_context += f"User: {msg.get('query', '')}\n"
                history_context += f"Assistant: {msg.get('response', '')}\n"
        
        # Add specific context if provided
        context_info = ""
        if context:
            context_info = f"\n\nRelevant information:\n{context}"
        
        # Build final prompt
        prompt = f"""{system_prompt}{history_context}{context_info}

Current user query: {query}

Please provide a helpful response:"""
        
        return prompt
    
    def classify_query_intent(self, query: str) -> Dict[str, Any]:
        """
        Classify the intent of the user query
        """
        try:
            if not self.is_initialized:
                return {"intent": "general", "confidence": 0.5}
            
            classification_prompt = f"""
            Classify the following user query into one of these categories:
            - navigation: User wants to find a specific portal, link, or page
            - faq: User is asking a question that should be answered from FAQ
            - personal: User wants to access personal data (attendance, results, fees)
            - academic: User is asking about academic matters (courses, schedules, exams)
            - administrative: User is asking about administrative processes
            - general: General question or conversation
            
            Query: "{query}"
            
            Respond with only the category name and confidence (0-1) in JSON format:
            {{"intent": "category", "confidence": 0.9}}
            """
            
            response = self.model.generate_content(classification_prompt)
            
            try:
                result = json.loads(response.text.strip())
                return result
            except json.JSONDecodeError:
                # Fallback to simple classification
                return self._simple_classify(query)
                
        except Exception as e:
            logger.error(f"Error classifying query intent: {e}")
            return self._simple_classify(query)
    
    def _simple_classify(self, query: str) -> Dict[str, Any]:
        """
        Simple rule-based classification as fallback
        """
        query_lower = query.lower()
        
        # Navigation keywords
        nav_keywords = ['portal', 'link', 'website', 'access', 'go to', 'navigate', 'where is']
        if any(keyword in query_lower for keyword in nav_keywords):
            return {"intent": "navigation", "confidence": 0.8}
        
        # Personal data keywords
        personal_keywords = ['my attendance', 'my results', 'my fees', 'my profile', 'student id', 'my data']
        if any(keyword in query_lower for keyword in personal_keywords):
            return {"intent": "personal", "confidence": 0.8}
        
        # FAQ keywords
        faq_keywords = ['how to', 'what is', 'when', 'where', 'why', 'can i', 'how do i']
        if any(keyword in query_lower for keyword in faq_keywords):
            return {"intent": "faq", "confidence": 0.7}
        
        # Academic keywords
        academic_keywords = ['course', 'exam', 'schedule', 'syllabus', 'grade', 'semester']
        if any(keyword in query_lower for keyword in academic_keywords):
            return {"intent": "academic", "confidence": 0.7}
        
        return {"intent": "general", "confidence": 0.5}
    
    def extract_entities(self, query: str) -> Dict[str, List[str]]:
        """
        Extract entities from user query
        """
        try:
            if not self.is_initialized:
                return {"entities": [], "keywords": []}
            
            extraction_prompt = f"""
            Extract important entities and keywords from this user query:
            "{query}"
            
            Look for:
            - Portal names (student portal, library, results, etc.)
            - Academic terms (courses, exams, attendance, etc.)
            - Administrative terms (fees, admissions, etc.)
            - Specific keywords that might help in routing the query
            
            Respond in JSON format:
            {{"entities": ["entity1", "entity2"], "keywords": ["keyword1", "keyword2"]}}
            """
            
            response = self.model.generate_content(extraction_prompt)
            
            try:
                result = json.loads(response.text.strip())
                return result
            except json.JSONDecodeError:
                return {"entities": [], "keywords": query.split()[:5]}
                
        except Exception as e:
            logger.error(f"Error extracting entities: {e}")
            return {"entities": [], "keywords": query.split()[:5]}
    
    def generate_suggestions(self, query_type: str, context: Optional[str] = None) -> List[str]:
        """
        Generate contextual suggestions based on query type
        """
        try:
            if not self.is_initialized:
                return self._get_default_suggestions(query_type)
            
            suggestion_prompt = f"""
            Generate 3-5 helpful suggestions for a user based on this context:
            Query type: {query_type}
            Context: {context or 'General college assistance'}
            
            Provide practical, actionable suggestions that would help the user.
            Each suggestion should be a short, clear phrase.
            
            Respond with a JSON array of suggestions:
            ["suggestion1", "suggestion2", "suggestion3"]
            """
            
            response = self.model.generate_content(suggestion_prompt)
            
            try:
                suggestions = json.loads(response.text.strip())
                return suggestions if isinstance(suggestions, list) else []
            except json.JSONDecodeError:
                return self._get_default_suggestions(query_type)
                
        except Exception as e:
            logger.error(f"Error generating suggestions: {e}")
            return self._get_default_suggestions(query_type)
    
    def _get_default_suggestions(self, query_type: str) -> List[str]:
        """
        Get default suggestions based on query type
        """
        suggestions_map = {
            "navigation": [
                "Show me the student portal",
                "Where can I check my results?",
                "How do I access the library?",
                "Link to fee payment portal"
            ],
            "faq": [
                "How to check attendance?",
                "What are the admission requirements?",
                "How to apply for library membership?",
                "When are the exam results published?"
            ],
            "personal": [
                "Show my attendance",
                "Check my fee status",
                "My academic profile",
                "My recent activity"
            ],
            "academic": [
                "Course schedule",
                "Exam timetable",
                "Syllabus information",
                "Grade calculation"
            ]
        }
        
        return suggestions_map.get(query_type, [
            "How can I help you today?",
            "What information do you need?",
            "Is there something specific you're looking for?"
        ])
    
    def is_available(self) -> bool:
        """Check if Gemini service is available"""
        return GEMINI_AVAILABLE and self.is_initialized

# Global instance
gemini_service = GeminiService()
