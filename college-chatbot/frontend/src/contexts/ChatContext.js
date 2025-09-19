import React, { createContext, useContext, useState, useCallback } from 'react';
import { chatAPI } from '../services/api';

const ChatContext = createContext();

export const useChat = () => {
  const context = useContext(ChatContext);
  if (!context) {
    throw new Error('useChat must be used within a ChatProvider');
  }
  return context;
};

export const ChatProvider = ({ children }) => {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [suggestions, setSuggestions] = useState([]);
  const [sessionId, setSessionId] = useState(null);
  const [currentLanguage, setCurrentLanguage] = useState('en');
  const [supportedLanguages, setSupportedLanguages] = useState({});
  const [voiceFeatures, setVoiceFeatures] = useState({});
  const [isListening, setIsListening] = useState(false);

  const sendMessage = useCallback(async (message, userId = null) => {
    try {
      setIsLoading(true);
      
      // Add user message to chat
      const userMessage = {
        id: Date.now(),
        type: 'user',
        content: message,
        timestamp: new Date().toISOString()
      };
      
      setMessages(prev => [...prev, userMessage]);

      // Send to API
      const response = await chatAPI.sendMessage({
        message,
        user_id: userId,
        session_id: sessionId,
        platform: 'web',
        language: currentLanguage,
        is_voice: false
      });

      const { response: botResponse, session_id } = response.data;
      
      // Update session ID if provided
      if (session_id && !sessionId) {
        setSessionId(session_id);
      }

      // Add bot response to chat
      const botMessage = {
        id: Date.now() + 1,
        type: 'bot',
        content: botResponse.message || botResponse.response,
        responseType: botResponse.type,
        confidence: botResponse.confidence,
        suggestions: botResponse.suggestions,
        timestamp: response.data.timestamp,
        metadata: {
          portal: botResponse.portal_name,
          url: botResponse.url,
          description: botResponse.description,
          // Link search specific metadata
          redirect_url: botResponse.redirect_url,
          primary_match: botResponse.primary_match,
          all_matches: botResponse.all_matches,
          // Web scraping specific metadata
          scraping_type: botResponse.scraping_type,
          scraped_content: botResponse.scraped_content
        }
      };
      
      setMessages(prev => [...prev, botMessage]);
      
      // Update suggestions
      if (botResponse.suggestions) {
        setSuggestions(botResponse.suggestions);
      }

      return { success: true, response: botResponse };
    } catch (error) {
      console.error('Error sending message:', error);
      
      // Add error message
      const errorMessage = {
        id: Date.now(),
        type: 'error',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date().toISOString()
      };
      
      setMessages(prev => [...prev, errorMessage]);
      
      return { success: false, error: error.message };
    } finally {
      setIsLoading(false);
    }
  }, [sessionId]);

  const clearChat = useCallback(() => {
    setMessages([]);
    setSuggestions([]);
    setSessionId(null);
  }, []);

  const getSuggestions = useCallback(async () => {
    try {
      const response = await chatAPI.getSuggestions();
      setSuggestions(response.data.suggestions);
      return response.data.suggestions;
    } catch (error) {
      console.error('Error getting suggestions:', error);
      return [];
    }
  }, []);

  const submitFeedback = useCallback(async (messageId, rating, feedback) => {
    try {
      await chatAPI.submitFeedback(messageId, rating, feedback);
      return { success: true };
    } catch (error) {
      console.error('Error submitting feedback:', error);
      return { success: false, error: error.message };
    }
  }, []);

  // Language and Voice Functions
  const loadSupportedLanguages = useCallback(async () => {
    try {
      const response = await chatAPI.getLanguages();
      setSupportedLanguages(response.data.languages);
      return response.data.languages;
    } catch (error) {
      console.error('Error loading supported languages:', error);
      return {};
    }
  }, []);

  const loadVoiceFeaturesStatus = useCallback(async () => {
    try {
      const response = await chatAPI.getVoiceStatus();
      setVoiceFeatures(response.data.voice_features);
      return response.data.voice_features;
    } catch (error) {
      console.error('Error loading voice features status:', error);
      return {};
    }
  }, []);

  const changeLanguage = useCallback((languageCode) => {
    if (supportedLanguages[languageCode]) {
      setCurrentLanguage(languageCode);
    }
  }, [supportedLanguages]);

  const detectLanguage = useCallback(async (text) => {
    try {
      const response = await chatAPI.detectLanguage(text);
      return response.data.detected_language;
    } catch (error) {
      console.error('Error detecting language:', error);
      return 'en';
    }
  }, []);

  const translateText = useCallback(async (text, targetLanguage, sourceLanguage = null) => {
    try {
      const response = await chatAPI.translate(text, targetLanguage, sourceLanguage);
      return response.data.translated_text;
    } catch (error) {
      console.error('Error translating text:', error);
      return text;
    }
  }, []);

  const sendVoiceMessage = useCallback(async (audioData, userId = null) => {
    try {
      setIsLoading(true);
      setIsListening(false);
      
      // Send voice message to API
      const response = await chatAPI.sendMessage({
        message: '[VOICE_MESSAGE]', // Placeholder, will be processed server-side
        user_id: userId,
        session_id: sessionId,
        platform: 'web',
        language: currentLanguage,
        is_voice: true,
        audio_data: audioData
      });

      const { response: botResponse, session_id } = response.data;
      
      // Update session ID if provided
      if (session_id && !sessionId) {
        setSessionId(session_id);
      }

      // Add bot response to chat
      const botMessage = {
        id: Date.now() + 1,
        type: 'bot',
        content: botResponse.message || botResponse.response,
        responseType: botResponse.type,
        confidence: botResponse.confidence,
        suggestions: botResponse.suggestions,
        timestamp: response.data.timestamp,
        metadata: {
          portal: botResponse.portal_name,
          url: botResponse.url,
          description: botResponse.description,
          redirect_url: botResponse.redirect_url,
          primary_match: botResponse.primary_match,
          all_matches: botResponse.all_matches,
          scraping_type: botResponse.scraping_type,
          scraped_content: botResponse.scraped_content,
          language: botResponse.language,
          is_voice: true
        }
      };
      
      setMessages(prev => [...prev, botMessage]);
      
      // Update suggestions
      if (botResponse.suggestions) {
        setSuggestions(botResponse.suggestions);
      }

      return { success: true, response: botResponse };
    } catch (error) {
      console.error('Error sending voice message:', error);
      
      // Add error message
      const errorMessage = {
        id: Date.now(),
        type: 'error',
        content: 'Sorry, I encountered an error processing your voice message. Please try again.',
        timestamp: new Date().toISOString()
      };
      
      setMessages(prev => [...prev, errorMessage]);
      
      return { success: false, error: error.message };
    } finally {
      setIsLoading(false);
    }
  }, [sessionId, currentLanguage]);

  const textToSpeech = useCallback(async (text, language = null) => {
    try {
      const response = await chatAPI.textToSpeech(text, language || currentLanguage);
      return response.data;
    } catch (error) {
      console.error('Error converting text to speech:', error);
      return { success: false, error: error.message };
    }
  }, [currentLanguage]);

  const value = {
    messages,
    isLoading,
    suggestions,
    sessionId,
    sendMessage,
    clearChat,
    getSuggestions,
    submitFeedback,
    // Language and Voice features
    currentLanguage,
    supportedLanguages,
    voiceFeatures,
    isListening,
    setIsListening,
    loadSupportedLanguages,
    loadVoiceFeaturesStatus,
    changeLanguage,
    detectLanguage,
    translateText,
    sendVoiceMessage,
    textToSpeech
  };

  return (
    <ChatContext.Provider value={value}>
      {children}
    </ChatContext.Provider>
  );
};
