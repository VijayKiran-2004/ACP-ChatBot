"""
Configuration settings for the College Chatbot
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    app_name: str = "College Chatbot API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Database
    database_url: str = "postgresql://user:password@localhost/college_chatbot"
    
    # AI/ML
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-3.5-turbo"
    
    # Google Gemini
    gemini_api_key: Optional[str] = None
    gemini_model: str = "gemini-1.5-flash"
    gemini_temperature: float = 0.7
    gemini_max_tokens: int = 2048
    
    # Authentication
    secret_key: str = "your-secret-key-here"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # External APIs
    erp_api_url: Optional[str] = None
    erp_api_key: Optional[str] = None
    
    # Messaging Platforms
    telegram_bot_token: Optional[str] = None
    whatsapp_business_token: Optional[str] = None
    
    # File Storage
    upload_dir: str = "../data/uploads"
    vector_store_dir: str = "../data/vector_store"
    
    # Analytics
    enable_analytics: bool = True
    analytics_retention_days: int = 90
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# Global settings instance
settings = Settings()
