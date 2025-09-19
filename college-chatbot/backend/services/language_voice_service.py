"""
Language and Voice Service for College Chatbot
Provides multi-language support and voice interaction capabilities
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
import json
import os
from datetime import datetime
import tempfile
import io

# Optional imports for language and voice features
try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False

try:
    from gtts import gTTS
    import pygame
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

try:
    from langdetect import detect, LangDetectException
    LANG_DETECTION_AVAILABLE = True
except ImportError:
    LANG_DETECTION_AVAILABLE = False

logger = logging.getLogger(__name__)

class LanguageVoiceService:
    """
    Service for multi-language support and voice interaction
    """
    
    def __init__(self):
        self.supported_languages = {
            'en': 'English',
            'hi': 'Hindi',
            'te': 'Telugu',
            'ta': 'Tamil',
            'kn': 'Kannada',
            'ml': 'Malayalam',
            'bn': 'Bengali',
            'gu': 'Gujarati',
            'mr': 'Marathi',
            'pa': 'Punjabi',
            'or': 'Odia',
            'as': 'Assamese',
            'ne': 'Nepali',
            'ur': 'Urdu',
            'ar': 'Arabic',
            'es': 'Spanish',
            'fr': 'French',
            'de': 'German',
            'it': 'Italian',
            'pt': 'Portuguese',
            'ru': 'Russian',
            'ja': 'Japanese',
            'ko': 'Korean',
            'zh': 'Chinese'
        }
        
        # Common college-related terms in multiple languages
        self.college_terms = {
            'en': {
                'digital_library': 'digital library',
                'time_table': 'time table',
                'results': 'results',
                'placement': 'placement',
                'attendance': 'attendance',
                'fees': 'fees',
                'hostel': 'hostel',
                'transport': 'transport',
                'library': 'library',
                'exam': 'exam',
                'student': 'student',
                'college': 'college'
            },
            'hi': {
                'digital_library': 'डिजिटल लाइब्रेरी',
                'time_table': 'समय सारणी',
                'results': 'परिणाम',
                'placement': 'प्लेसमेंट',
                'attendance': 'उपस्थिति',
                'fees': 'फीस',
                'hostel': 'छात्रावास',
                'transport': 'परिवहन',
                'library': 'पुस्तकालय',
                'exam': 'परीक्षा',
                'student': 'छात्र',
                'college': 'कॉलेज'
            },
            'te': {
                'digital_library': 'డిజిటల్ లైబ్రరీ',
                'time_table': 'సమయ పట్టిక',
                'results': 'ఫలితాలు',
                'placement': 'ప్లేస్మెంట్',
                'attendance': 'హాజరు',
                'fees': 'ఫీజులు',
                'hostel': 'హాస్టల్',
                'transport': 'రవాణా',
                'library': 'గ్రంథాలయం',
                'exam': 'పరీక్ష',
                'student': 'విద్యార్థి',
                'college': 'కాలేజీ'
            }
        }
        
        # Initialize speech recognition
        self.recognizer = None
        self.microphone = None
        self._init_speech_recognition()
        
        # Initialize TTS
        self._init_tts()
        
    def _init_speech_recognition(self):
        """Initialize speech recognition"""
        if not SPEECH_RECOGNITION_AVAILABLE:
            logger.warning("Speech recognition not available - speechrecognition not installed")
            return
            
        try:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            
            # Adjust for ambient noise
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                
            logger.info("Speech recognition initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing speech recognition: {e}")
            self.recognizer = None
            self.microphone = None
    
    def _init_tts(self):
        """Initialize text-to-speech"""
        if not TTS_AVAILABLE:
            logger.warning("Text-to-speech not available - gtts/pygame not installed")
            return
            
        try:
            # Initialize pygame mixer for audio playback
            pygame.mixer.init()
            logger.info("Text-to-speech initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing TTS: {e}")
    
    def detect_language(self, text: str) -> Optional[str]:
        """Detect the language of input text"""
        if not LANG_DETECTION_AVAILABLE:
            logger.warning("Language detection not available - langdetect not installed")
            return 'en'  # Default to English
            
        try:
            detected_lang = detect(text)
            if detected_lang in self.supported_languages:
                return detected_lang
            else:
                logger.warning(f"Detected language '{detected_lang}' not supported, defaulting to English")
                return 'en'
        except LangDetectException as e:
            logger.warning(f"Could not detect language: {e}, defaulting to English")
            return 'en'
        except Exception as e:
            logger.error(f"Error detecting language: {e}")
            return 'en'
    
    def translate_text(self, text: str, target_language: str = 'en', source_language: str = None) -> str:
        """
        Translate text to target language
        For now, this is a simple keyword-based translation
        In production, you would integrate with Google Translate API or similar
        """
        try:
            if source_language == target_language:
                return text
            
            # Simple keyword-based translation for college terms
            if target_language in self.college_terms:
                target_terms = self.college_terms[target_language]
                translated_text = text.lower()
                
                for english_term, translated_term in target_terms.items():
                    if english_term in translated_text:
                        translated_text = translated_text.replace(english_term, translated_term)
                
                return translated_text
            else:
                # For unsupported languages, return original text
                return text
                
        except Exception as e:
            logger.error(f"Error translating text: {e}")
            return text
    
    def get_language_response_templates(self, language: str) -> Dict[str, str]:
        """Get response templates in specified language"""
        templates = {
            'en': {
                'greeting': 'Hello! How can I help you today?',
                'link_found': 'I found a link for you:',
                'scraping_success': 'Here is the latest information:',
                'error': 'Sorry, I encountered an error. Please try again.',
                'no_results': 'I could not find any results for your query.',
                'voice_listening': 'Listening... Please speak now.',
                'voice_processing': 'Processing your voice input...',
                'voice_error': 'Sorry, I could not understand your voice input.'
            },
            'hi': {
                'greeting': 'नमस्ते! मैं आज आपकी कैसे मदद कर सकता हूं?',
                'link_found': 'मैंने आपके लिए एक लिंक ढूंढा है:',
                'scraping_success': 'यहां नवीनतम जानकारी है:',
                'error': 'क्षमा करें, मुझे एक त्रुटि का सामना करना पड़ा। कृपया पुनः प्रयास करें।',
                'no_results': 'मैं आपके प्रश्न के लिए कोई परिणाम नहीं खोज सका।',
                'voice_listening': 'सुन रहा हूं... कृपया अब बोलें।',
                'voice_processing': 'आपके वॉयस इनपुट को प्रोसेस कर रहा हूं...',
                'voice_error': 'क्षमा करें, मैं आपके वॉयस इनपुट को समझ नहीं सका।'
            },
            'te': {
                'greeting': 'నమస్కారం! నేను ఈరోజు మీకు ఎలా సహాయపడగలను?',
                'link_found': 'మీ కోసం ఒక లింక్ కనుగొన్నాను:',
                'scraping_success': 'ఇక్కడ తాజా సమాచారం:',
                'error': 'క్షమించండి, నేను ఒక లోపాన్ని ఎదుర్కొన్నాను. దయచేసి మళ్లీ ప్రయత్నించండి.',
                'no_results': 'మీ ప్రశ్నకు నేను ఏ ఫలితాలను కనుగొనలేకపోయాను.',
                'voice_listening': 'వింటున్నాను... దయచేసి ఇప్పుడు మాట్లాడండి.',
                'voice_processing': 'మీ వాయిస్ ఇన్పుట్‌ను ప్రాసెస్ చేస్తున్నాను...',
                'voice_error': 'క్షమించండి, నేను మీ వాయిస్ ఇన్పుట్‌ను అర్థం చేసుకోలేకపోయాను.'
            }
        }
        
        return templates.get(language, templates['en'])
    
    def format_response(self, response: Dict[str, Any], language: str = 'en') -> Dict[str, Any]:
        """Format response in specified language"""
        try:
            templates = self.get_language_response_templates(language)
            
            # Translate response message if it's a simple template
            if response.get('message') in templates.values():
                # Already in correct language
                pass
            else:
                # Try to translate the message
                response['message'] = self.translate_text(response['message'], language)
            
            # Translate suggestions if available
            if 'suggestions' in response:
                translated_suggestions = []
                for suggestion in response['suggestions']:
                    translated_suggestions.append(self.translate_text(suggestion, language))
                response['suggestions'] = translated_suggestions
            
            # Add language metadata
            response['language'] = language
            response['language_name'] = self.supported_languages.get(language, 'English')
            
            return response
            
        except Exception as e:
            logger.error(f"Error formatting response: {e}")
            return response
    
    def speech_to_text(self, audio_data: bytes = None, language: str = 'en') -> Dict[str, Any]:
        """
        Convert speech to text
        """
        if not SPEECH_RECOGNITION_AVAILABLE or not self.recognizer:
            return {
                'success': False,
                'error': 'Speech recognition not available',
                'text': ''
            }
        
        try:
            if audio_data:
                # Process provided audio data
                audio_source = sr.AudioData(audio_data, 16000, 2)
            else:
                # Listen from microphone
                with self.microphone as source:
                    logger.info("Listening...")
                    audio_source = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
            # Recognize speech
            text = self.recognizer.recognize_google(
                audio_source, 
                language=language if language in self.supported_languages else 'en'
            )
            
            # Detect language if not specified
            detected_lang = self.detect_language(text)
            
            return {
                'success': True,
                'text': text,
                'detected_language': detected_lang,
                'confidence': 0.9  # Google recognition confidence
            }
            
        except sr.WaitTimeoutError:
            return {
                'success': False,
                'error': 'No speech detected within timeout',
                'text': ''
            }
        except sr.UnknownValueError:
            return {
                'success': False,
                'error': 'Could not understand the speech',
                'text': ''
            }
        except sr.RequestError as e:
            return {
                'success': False,
                'error': f'Speech recognition service error: {e}',
                'text': ''
            }
        except Exception as e:
            logger.error(f"Error in speech to text: {e}")
            return {
                'success': False,
                'error': f'Unexpected error: {e}',
                'text': ''
            }
    
    def text_to_speech(self, text: str, language: str = 'en') -> Dict[str, Any]:
        """
        Convert text to speech
        """
        if not TTS_AVAILABLE:
            return {
                'success': False,
                'error': 'Text-to-speech not available',
                'audio_file': None
            }
        
        try:
            # Create TTS object
            tts = gTTS(text=text, lang=language, slow=False)
            
            # Save to temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_file:
                tts.save(tmp_file.name)
                audio_file = tmp_file.name
            
            return {
                'success': True,
                'audio_file': audio_file,
                'language': language,
                'text_length': len(text)
            }
            
        except Exception as e:
            logger.error(f"Error in text to speech: {e}")
            return {
                'success': False,
                'error': f'TTS error: {e}',
                'audio_file': None
            }
    
    def play_audio(self, audio_file: str) -> bool:
        """Play audio file"""
        if not TTS_AVAILABLE:
            return False
            
        try:
            pygame.mixer.music.load(audio_file)
            pygame.mixer.music.play()
            
            # Wait for playback to complete
            while pygame.mixer.music.get_busy():
                pygame.time.wait(100)
            
            # Clean up
            os.unlink(audio_file)
            return True
            
        except Exception as e:
            logger.error(f"Error playing audio: {e}")
            return False
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get list of supported languages"""
        return self.supported_languages
    
    def is_language_supported(self, language_code: str) -> bool:
        """Check if language is supported"""
        return language_code in self.supported_languages
    
    def get_voice_features_status(self) -> Dict[str, bool]:
        """Get status of voice features"""
        return {
            'speech_recognition': SPEECH_RECOGNITION_AVAILABLE and self.recognizer is not None,
            'text_to_speech': TTS_AVAILABLE,
            'language_detection': LANG_DETECTION_AVAILABLE
        }

# Global instance
language_voice_service = LanguageVoiceService()
