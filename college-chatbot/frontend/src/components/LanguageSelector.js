import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { useChat } from '../contexts/ChatContext';

const LanguageSelectorContainer = styled.div`
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 20px;
  backdrop-filter: blur(10px);
`;

const LanguageFlag = styled.span`
  font-size: 20px;
  margin-right: 8px;
`;

const LanguageSelect = styled.select`
  background: rgba(255, 255, 255, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 8px;
  padding: 6px 12px;
  color: white;
  font-size: 14px;
  cursor: pointer;
  outline: none;
  
  option {
    background: #333;
    color: white;
  }
  
  &:hover {
    background: rgba(255, 255, 255, 0.3);
  }
`;

const LanguageName = styled.span`
  color: white;
  font-size: 14px;
  font-weight: 500;
`;

const getLanguageFlag = (languageCode) => {
  const flags = {
    'en': '🇺🇸',
    'hi': '🇮🇳',
    'te': '🇮🇳',
    'ta': '🇮🇳',
    'kn': '🇮🇳',
    'ml': '🇮🇳',
    'bn': '🇮🇳',
    'gu': '🇮🇳',
    'mr': '🇮🇳',
    'pa': '🇮🇳',
    'or': '🇮🇳',
    'as': '🇮🇳',
    'ne': '🇳🇵',
    'ur': '🇵🇰',
    'ar': '🇸🇦',
    'es': '🇪🇸',
    'fr': '🇫🇷',
    'de': '🇩🇪',
    'it': '🇮🇹',
    'pt': '🇵🇹',
    'ru': '🇷🇺',
    'ja': '🇯🇵',
    'ko': '🇰🇷',
    'zh': '🇨🇳'
  };
  return flags[languageCode] || '🌐';
};

const LanguageSelector = () => {
  const { 
    currentLanguage, 
    supportedLanguages, 
    changeLanguage, 
    loadSupportedLanguages 
  } = useChat();
  
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const loadLanguages = async () => {
      try {
        await loadSupportedLanguages();
      } catch (error) {
        console.error('Error loading languages:', error);
      } finally {
        setIsLoading(false);
      }
    };

    loadLanguages();
  }, [loadSupportedLanguages]);

  const handleLanguageChange = (event) => {
    const selectedLanguage = event.target.value;
    changeLanguage(selectedLanguage);
  };

  if (isLoading) {
    return (
      <LanguageSelectorContainer>
        <LanguageFlag>🌐</LanguageFlag>
        <LanguageName>Loading...</LanguageName>
      </LanguageSelectorContainer>
    );
  }

  return (
    <LanguageSelectorContainer>
      <LanguageFlag>{getLanguageFlag(currentLanguage)}</LanguageFlag>
      
      <LanguageSelect 
        value={currentLanguage} 
        onChange={handleLanguageChange}
        title="Select Language"
      >
        {Object.entries(supportedLanguages).map(([code, name]) => (
          <option key={code} value={code}>
            {getLanguageFlag(code)} {name}
          </option>
        ))}
      </LanguageSelect>
      
      <LanguageName>
        {supportedLanguages[currentLanguage] || 'English'}
      </LanguageName>
    </LanguageSelectorContainer>
  );
};

export default LanguageSelector;
