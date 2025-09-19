"""
Chat Router - API endpoints for chatbot functionality
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging
from datetime import datetime

from services.chatbot_service import chatbot_service
from services.language_voice_service import language_voice_service
from core.auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()

class ChatMessage(BaseModel):
    message: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    platform: Optional[str] = "web"  # web, whatsapp, telegram
    language: Optional[str] = "en"  # Language code
    is_voice: Optional[bool] = False  # Whether input is voice

class ChatResponse(BaseModel):
    response: Dict[str, Any]
    timestamp: str
    session_id: Optional[str] = None

@router.post("/message", response_model=ChatResponse)
async def send_message(
    chat_message: ChatMessage,
    current_user: Optional[Dict] = Depends(get_current_user)
):
    """
    Send a message to the chatbot and get response
    """
    try:
        # Use authenticated user ID if available
        user_id = current_user.get('user_id') if current_user else chat_message.user_id
        
        # Process the message
        response = chatbot_service.process_query(
            query=chat_message.message,
            user_id=user_id,
            language=chat_message.language,
            is_voice=chat_message.is_voice
        )
        
        return ChatResponse(
            response=response,
            timestamp=datetime.now().isoformat(),
            session_id=chat_message.session_id
        )
        
    except Exception as e:
        logger.error(f"Error processing chat message: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/suggestions")
async def get_suggestions():
    """
    Get common query suggestions for users
    """
    try:
        suggestions = {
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
            ]
        }
        
        return {
            "suggestions": suggestions,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting suggestions: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/portals")
async def get_portals():
    """
    Get list of available college portals
    """
    try:
        portals = chatbot_service.portal_df.to_dict('records') if chatbot_service.portal_df is not None else []
        
        return {
            "portals": portals,
            "count": len(portals),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting portals: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/faq")
async def get_faq(category: Optional[str] = None):
    """
    Get FAQ entries, optionally filtered by category
    """
    try:
        faq_data = chatbot_service.faq_df
        
        if category:
            faq_data = faq_data[faq_data['category'] == category]
        
        faq_list = faq_data.to_dict('records') if faq_data is not None else []
        
        return {
            "faq": faq_list,
            "count": len(faq_list),
            "categories": chatbot_service.faq_df['category'].unique().tolist() if chatbot_service.faq_df is not None else [],
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting FAQ: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/feedback")
async def submit_feedback(
    message_id: str,
    rating: int,  # 1-5 scale
    feedback: Optional[str] = None
):
    """
    Submit feedback for a chatbot response
    """
    try:
        # In production, store feedback in database
        logger.info(f"Feedback received - Message ID: {message_id}, Rating: {rating}, Feedback: {feedback}")
        
        return {
            "message": "Feedback submitted successfully",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error submitting feedback: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Language and Voice Endpoints

@router.get("/languages")
async def get_supported_languages():
    """
    Get list of supported languages
    """
    try:
        languages = language_voice_service.get_supported_languages()
        return {
            "languages": languages,
            "total": len(languages),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting supported languages: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/voice/status")
async def get_voice_features_status():
    """
    Get status of voice features
    """
    try:
        status = language_voice_service.get_voice_features_status()
        return {
            "voice_features": status,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting voice features status: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/voice/speech-to-text")
async def speech_to_text(
    language: str = "en",
    audio_data: Optional[bytes] = None
):
    """
    Convert speech to text
    """
    try:
        result = language_voice_service.speech_to_text(
            audio_data=audio_data,
            language=language
        )
        
        return {
            "result": result,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in speech to text: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/voice/text-to-speech")
async def text_to_speech(
    text: str,
    language: str = "en"
):
    """
    Convert text to speech
    """
    try:
        result = language_voice_service.text_to_speech(text, language)
        
        if result['success']:
            return {
                "success": True,
                "audio_file": result['audio_file'],
                "language": result['language'],
                "text_length": result['text_length'],
                "timestamp": datetime.now().isoformat()
            }
        else:
            raise HTTPException(status_code=400, detail=result['error'])
            
    except Exception as e:
        logger.error(f"Error in text to speech: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/detect-language")
async def detect_language(
    text: str
):
    """
    Detect language of input text
    """
    try:
        detected_language = language_voice_service.detect_language(text)
        language_name = language_voice_service.get_supported_languages().get(detected_language, 'Unknown')
        
        return {
            "detected_language": detected_language,
            "language_name": language_name,
            "text": text,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error detecting language: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/translate")
async def translate_text(
    text: str,
    target_language: str = "en",
    source_language: Optional[str] = None
):
    """
    Translate text to target language
    """
    try:
        translated_text = language_voice_service.translate_text(
            text=text,
            target_language=target_language,
            source_language=source_language
        )
        
        return {
            "original_text": text,
            "translated_text": translated_text,
            "source_language": source_language,
            "target_language": target_language,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error translating text: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/analytics")
async def get_analytics(current_user: Dict = Depends(get_current_user)):
    """
    Get chatbot analytics (admin only)
    """
    try:
        # Check if user is admin
        if not current_user.get('is_admin', False):
            raise HTTPException(status_code=403, detail="Admin access required")
        
        analytics = chatbot_service.get_analytics()
        
        return {
            "analytics": analytics,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting analytics: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
