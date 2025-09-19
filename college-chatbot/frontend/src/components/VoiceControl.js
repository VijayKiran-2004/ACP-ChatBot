import React, { useState, useEffect, useRef } from 'react';
import styled from 'styled-components';
import { useChat } from '../contexts/ChatContext';

const VoiceControlContainer = styled.div`
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 20px;
  backdrop-filter: blur(10px);
`;

const VoiceButton = styled.button`
  background: ${props => props.isListening 
    ? 'linear-gradient(135deg, #ff6b6b 0%, #ee5a52 100%)' 
    : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'};
  border: none;
  border-radius: 50%;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.3);
  }
  
  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
  }
  
  .voice-icon {
    font-size: 18px;
    color: white;
    transition: transform 0.3s ease;
    ${props => props.isListening && `
      animation: pulse 1s infinite;
    `}
  }
  
  @keyframes pulse {
    0% { transform: scale(1); }
    50% { transform: scale(1.2); }
    100% { transform: scale(1); }
  }
`;

const TTSButton = styled.button`
  background: linear-gradient(135deg, #4ecdc4 0%, #44a08d 100%);
  border: none;
  border-radius: 50%;
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 3px 10px rgba(0, 0, 0, 0.2);
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 5px 14px rgba(0, 0, 0, 0.3);
  }
  
  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
  }
  
  .tts-icon {
    font-size: 16px;
    color: white;
  }
`;

const StatusText = styled.span`
  color: white;
  font-size: 12px;
  font-weight: 500;
  min-width: 80px;
  text-align: center;
`;

const VoiceControl = ({ onVoiceMessage, onTextToSpeech, disabled = false }) => {
  const { 
    isListening, 
    setIsListening, 
    voiceFeatures, 
    currentLanguage,
    loadVoiceFeaturesStatus 
  } = useChat();
  
  const [isRecording, setIsRecording] = useState(false);
  const [status, setStatus] = useState('Ready');
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);

  useEffect(() => {
    loadVoiceFeaturesStatus();
  }, [loadVoiceFeaturesStatus]);

  const startRecording = async () => {
    try {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        setStatus('Not supported');
        return;
      }

      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorderRef.current = new MediaRecorder(stream);
      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (event) => {
        audioChunksRef.current.push(event.data);
      };

      mediaRecorderRef.current.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        const audioData = await audioBlob.arrayBuffer();
        
        setIsRecording(false);
        setStatus('Processing...');
        
        if (onVoiceMessage) {
          await onVoiceMessage(audioData);
        }
        
        setStatus('Ready');
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);
      setIsListening(true);
      setStatus('Listening...');
      
    } catch (error) {
      console.error('Error starting recording:', error);
      setStatus('Error');
      setIsRecording(false);
      setIsListening(false);
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      
      // Stop all audio tracks
      if (mediaRecorderRef.current.stream) {
        mediaRecorderRef.current.stream.getTracks().forEach(track => track.stop());
      }
    }
  };

  const handleVoiceToggle = () => {
    if (isRecording) {
      stopRecording();
    } else {
      startRecording();
    }
  };

  const handleTTS = async () => {
    if (onTextToSpeech) {
      setStatus('Speaking...');
      try {
        await onTextToSpeech();
        setStatus('Ready');
      } catch (error) {
        console.error('Error with text-to-speech:', error);
        setStatus('TTS Error');
      }
    }
  };

  const isVoiceSupported = voiceFeatures.speech_recognition || false;
  const isTTSSupported = voiceFeatures.text_to_speech || false;

  return (
    <VoiceControlContainer>
      <VoiceButton
        onClick={handleVoiceToggle}
        disabled={!isVoiceSupported || disabled}
        isListening={isRecording}
        title={isVoiceSupported ? 'Click to speak' : 'Voice not supported'}
      >
        <span className="voice-icon">
          {isRecording ? '🎤' : '🎙️'}
        </span>
      </VoiceButton>
      
      <TTSButton
        onClick={handleTTS}
        disabled={!isTTSSupported || disabled}
        title={isTTSSupported ? 'Listen to response' : 'TTS not supported'}
      >
        <span className="tts-icon">🔊</span>
      </TTSButton>
      
      <StatusText>{status}</StatusText>
    </VoiceControlContainer>
  );
};

export default VoiceControl;
