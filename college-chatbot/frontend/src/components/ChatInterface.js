import React, { useState, useRef, useEffect } from 'react';
import styled from 'styled-components';
import { useChat } from '../contexts/ChatContext';
import { useAuth } from '../contexts/AuthContext';
import LanguageSelector from './LanguageSelector';
import VoiceControl from './VoiceControl';

const ChatContainer = styled.div`
  display: flex;
  flex-direction: column;
  height: calc(100vh - 120px);
  max-width: 1200px;
  margin: 0 auto;
  background: white;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  overflow: hidden;
`;

const ChatHeader = styled.div`
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 20px;
  
  h2 {
    margin: 0;
    font-size: 24px;
    font-weight: 600;
    text-align: center;
  }
  
  p {
    margin: 8px 0 0 0;
    opacity: 0.9;
    font-size: 14px;
    text-align: center;
  }
`;

const HeaderControls = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 16px;
  gap: 16px;
  
  @media (max-width: 768px) {
    flex-direction: column;
    gap: 12px;
  }
`;

const MessagesContainer = styled.div`
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #f8f9fa;
`;

const MessageBubble = styled.div`
  margin-bottom: 16px;
  display: flex;
  justify-content: ${props => props.isUser ? 'flex-end' : 'flex-start'};
`;

const MessageContent = styled.div`
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 18px;
  background: ${props => props.isUser 
    ? 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' 
    : 'white'};
  color: ${props => props.isUser ? 'white' : '#333'};
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  word-wrap: break-word;
  
  &.error {
    background: #ff6b6b;
    color: white;
  }
`;

const LinkSearchResult = styled.div`
  background: white;
  border-radius: 12px;
  padding: 16px;
  margin: 8px 0;
  border: 1px solid #e1e5e9;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
`;

const WebScrapingResult = styled.div`
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  border-radius: 12px;
  padding: 16px;
  margin: 8px 0;
  border: 1px solid #dee2e6;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
`;

const ScrapedContent = styled.div`
  background: white;
  border-radius: 8px;
  padding: 12px;
  margin: 8px 0;
  border-left: 4px solid #667eea;
`;

const ContentTitle = styled.h4`
  margin: 0 0 8px 0;
  color: #667eea;
  font-size: 16px;
  font-weight: 600;
`;

const ContentText = styled.div`
  color: #333;
  line-height: 1.5;
  font-size: 14px;
`;

const Timestamp = styled.div`
  color: #666;
  font-size: 12px;
  margin-top: 8px;
  font-style: italic;
`;

const LinkButton = styled.a`
  display: inline-block;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 10px 20px;
  border-radius: 8px;
  text-decoration: none;
  font-weight: 500;
  margin: 4px 8px 4px 0;
  transition: transform 0.2s ease;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
  }
`;

const SecondaryLink = styled.a`
  display: inline-block;
  background: #f8f9fa;
  color: #667eea;
  padding: 8px 16px;
  border-radius: 6px;
  text-decoration: none;
  font-size: 14px;
  margin: 2px 4px 2px 0;
  border: 1px solid #e1e5e9;
  transition: all 0.2s ease;
  
  &:hover {
    background: #667eea;
    color: white;
    border-color: #667eea;
  }
`;

const SuggestionChip = styled.button`
  background: #f8f9fa;
  border: 1px solid #e1e5e9;
  color: #667eea;
  padding: 8px 16px;
  border-radius: 20px;
  font-size: 14px;
  cursor: pointer;
  margin: 4px 8px 4px 0;
  transition: all 0.2s ease;
  
  &:hover {
    background: #667eea;
    color: white;
    border-color: #667eea;
  }
`;

const InputContainer = styled.div`
  padding: 20px;
  background: white;
  border-top: 1px solid #e1e5e9;
  display: flex;
  gap: 12px;
`;

const MessageInput = styled.input`
  flex: 1;
  padding: 12px 16px;
  border: 1px solid #e1e5e9;
  border-radius: 24px;
  font-size: 16px;
  outline: none;
  
  &:focus {
    border-color: #667eea;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
  }
`;

const SendButton = styled.button`
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 24px;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  transition: transform 0.2s ease;
  
  &:hover:not(:disabled) {
    transform: translateY(-2px);
  }
  
  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }
`;

const SuggestionsContainer = styled.div`
  padding: 16px 20px;
  background: #f8f9fa;
  border-top: 1px solid #e1e5e9;
  
  h4 {
    margin: 0 0 12px 0;
    color: #333;
    font-size: 14px;
    font-weight: 600;
  }
`;

const LoadingIndicator = styled.div`
  display: flex;
  align-items: center;
  gap: 8px;
  color: #667eea;
  font-size: 14px;
  padding: 12px 16px;
  
  &::after {
    content: '';
    width: 16px;
    height: 16px;
    border: 2px solid #667eea;
    border-top: 2px solid transparent;
    border-radius: 50%;
    animation: spin 1s linear infinite;
  }
  
  @keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
  }
`;

const ChatInterface = () => {
  const { user } = useAuth();
  const { 
    messages, 
    isLoading, 
    suggestions, 
    sendMessage, 
    clearChat,
    sendVoiceMessage,
    textToSpeech,
    currentLanguage,
    supportedLanguages
  } = useChat();
  const [inputMessage, setInputMessage] = useState('');
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!inputMessage.trim() || isLoading) return;

    const message = inputMessage.trim();
    setInputMessage('');
    
    await sendMessage(message, user?.user_id);
  };

  const handleSuggestionClick = async (suggestion) => {
    setInputMessage(suggestion);
    await sendMessage(suggestion, user?.user_id);
  };

  const handleVoiceMessage = async (audioData) => {
    await sendVoiceMessage(audioData, user?.user_id);
  };

  const handleTextToSpeech = async () => {
    // Get the last bot message for TTS
    const lastBotMessage = messages.filter(msg => msg.type === 'bot').pop();
    if (lastBotMessage) {
      await textToSpeech(lastBotMessage.content, currentLanguage);
    }
  };

  const handleLinkClick = (url) => {
    // Open link in new tab
    window.open(url, '_blank', 'noopener,noreferrer');
  };

  const renderMessage = (message) => {
    const isUser = message.type === 'user';
    const isError = message.type === 'error';
    
    if (message.responseType === 'web_scraping' && message.metadata?.scraped_content) {
      return (
        <MessageBubble key={message.id} isUser={isUser}>
          <MessageContent isUser={isUser}>
            <div>{message.content}</div>
            <WebScrapingResult>
              <div style={{ marginBottom: '12px' }}>
                <strong>🕷️ Web Scraping Result ({message.metadata.scraping_type}):</strong>
              </div>
              
              {message.metadata.scraped_content && (
                <ScrapedContent>
                  <ContentTitle>{message.metadata.scraped_content.title}</ContentTitle>
                  <ContentText>{message.metadata.scraped_content.content || message.metadata.scraped_content.summary}</ContentText>
                  {message.metadata.scraped_content.timestamp && (
                    <Timestamp>
                      Last updated: {new Date(message.metadata.scraped_content.timestamp).toLocaleString()}
                    </Timestamp>
                  )}
                </ScrapedContent>
              )}
              
              {message.metadata.redirect_url && (
                <div style={{ marginTop: '12px' }}>
                  <LinkButton 
                    href={message.metadata.redirect_url}
                    onClick={(e) => {
                      e.preventDefault();
                      handleLinkClick(message.metadata.redirect_url);
                    }}
                  >
                    View Full Page
                  </LinkButton>
                </div>
              )}
            </WebScrapingResult>
          </MessageContent>
        </MessageBubble>
      );
    }
    
    if (message.responseType === 'link_search' && message.metadata?.all_matches) {
      return (
        <MessageBubble key={message.id} isUser={isUser}>
          <MessageContent isUser={isUser}>
            <div>{message.content}</div>
            <LinkSearchResult>
              {message.metadata.primary_match && (
                <div style={{ marginBottom: '12px' }}>
                  <strong>Primary Match:</strong>
                  <br />
                  <LinkButton 
                    href={message.metadata.primary_match.url}
                    onClick={(e) => {
                      e.preventDefault();
                      handleLinkClick(message.metadata.primary_match.url);
                    }}
                  >
                    {message.metadata.primary_match.page_name}
                  </LinkButton>
                  <div style={{ fontSize: '12px', color: '#666', marginTop: '4px' }}>
                    Confidence: {(message.metadata.primary_match.similarity * 100).toFixed(1)}%
                  </div>
                </div>
              )}
              
              {message.metadata.all_matches.length > 1 && (
                <div>
                  <strong>Other matches:</strong>
                  <br />
                  {message.metadata.all_matches.slice(1).map((match, index) => (
                    <SecondaryLink
                      key={index}
                      href={match.url}
                      onClick={(e) => {
                        e.preventDefault();
                        handleLinkClick(match.url);
                      }}
                    >
                      {match.page_name}
                    </SecondaryLink>
                  ))}
                </div>
              )}
            </LinkSearchResult>
          </MessageContent>
        </MessageBubble>
      );
    }
    
    if (message.metadata?.redirect_url) {
      return (
        <MessageBubble key={message.id} isUser={isUser}>
          <MessageContent isUser={isUser}>
            <div>{message.content}</div>
            <div style={{ marginTop: '8px' }}>
              <LinkButton 
                href={message.metadata.redirect_url}
                onClick={(e) => {
                  e.preventDefault();
                  handleLinkClick(message.metadata.redirect_url);
                }}
              >
                Click here to access
              </LinkButton>
            </div>
          </MessageContent>
        </MessageBubble>
      );
    }

    return (
      <MessageBubble key={message.id} isUser={isUser}>
        <MessageContent isUser={isUser} className={isError ? 'error' : ''}>
          {message.content}
        </MessageContent>
      </MessageBubble>
    );
  };

  return (
    <ChatContainer>
      <ChatHeader>
        <h2>College Assistant</h2>
        <p>Ask me about links, portals, and college services</p>
        <HeaderControls>
          <LanguageSelector />
          <VoiceControl 
            onVoiceMessage={handleVoiceMessage}
            onTextToSpeech={handleTextToSpeech}
            disabled={isLoading}
          />
        </HeaderControls>
      </ChatHeader>
      
      <MessagesContainer>
        {messages.map(renderMessage)}
        
        {isLoading && (
          <MessageBubble isUser={false}>
            <MessageContent isUser={false}>
              <LoadingIndicator>Thinking...</LoadingIndicator>
            </MessageContent>
          </MessageBubble>
        )}
        
        <div ref={messagesEndRef} />
      </MessagesContainer>
      
      {suggestions.length > 0 && (
        <SuggestionsContainer>
          <h4>Quick Actions:</h4>
          {suggestions.map((suggestion, index) => (
            <SuggestionChip 
              key={index}
              onClick={() => handleSuggestionClick(suggestion)}
            >
              {suggestion}
            </SuggestionChip>
          ))}
        </SuggestionsContainer>
      )}
      
      <InputContainer>
        <form onSubmit={handleSendMessage} style={{ display: 'flex', gap: '12px', width: '100%' }}>
          <MessageInput
            type="text"
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            placeholder="Ask about digital library, time tables, results, etc..."
            disabled={isLoading}
          />
          <SendButton type="submit" disabled={isLoading || !inputMessage.trim()}>
            Send
          </SendButton>
        </form>
      </InputContainer>
    </ChatContainer>
  );
};

export default ChatInterface;
