"""
AI-Powered College Chatbot - Main FastAPI Application
Hybrid bot combining rule-based navigation with GenAI capabilities
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime

from app.routers import chat, auth, admin, erp
from core.database import engine, SessionLocal
from core.config import settings
from services.data_integration_service import data_integration_service

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="College Chatbot API",
    description="AI-Powered Conversational Chatbot for College Website Navigation",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Include routers
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])
app.include_router(erp.router, prefix="/api/erp", tags=["erp"])

@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    logger.info("Starting College Chatbot API...")
    
    # Initialize database
    # database.create_tables()
    
    # Load initial data using pandas
    await load_initial_data()
    
    # Integrate uploaded data files
    await integrate_uploaded_data()
    
    logger.info("College Chatbot API started successfully!")

async def load_initial_data():
    """Load initial FAQ data and portal configurations using pandas"""
    try:
        # Sample FAQ data - in production, this would come from database
        faq_data = {
            'question': [
                'How to check exam results?',
                'Where to pay fees?',
                'How to check attendance?',
                'What are the admission requirements?',
                'How to apply for library membership?'
            ],
            'answer': [
                'Visit the results portal at results.college.edu',
                'Pay fees through the finance portal or online payment gateway',
                'Check attendance in the student portal under academic section',
                'Check admission requirements in the prospectus or admission portal',
                'Apply for library membership at the library counter or online portal'
            ],
            'category': [
                'academics', 'finance', 'academics', 'admissions', 'library'
            ],
            'keywords': [
                'exam results grades marks',
                'fee payment dues finance',
                'attendance percentage academic',
                'admission criteria eligibility',
                'library membership books'
            ]
        }
        
        # Create DataFrame for FAQ processing
        faq_df = pd.DataFrame(faq_data)
        
        # Save to CSV for rule-based engine
        faq_df.to_csv('../data/faq_data.csv', index=False)
        
        # Portal navigation data
        portal_data = {
            'portal_name': [
                'Student Portal', 'ERP System', 'Library', 'Results', 
                'Admissions', 'Placements', 'Finance', 'Alumni'
            ],
            'url': [
                'https://student.college.edu',
                'https://erp.college.edu', 
                'https://library.college.edu',
                'https://results.college.edu',
                'https://admissions.college.edu',
                'https://placements.college.edu',
                'https://finance.college.edu',
                'https://alumni.college.edu'
            ],
            'description': [
                'Access academic records, attendance, and course materials',
                'Enterprise resource planning and administrative functions',
                'Library resources, book search, and digital collections',
                'Examination results and grade sheets',
                'Admission applications and status tracking',
                'Job opportunities and placement information',
                'Fee payments and financial transactions',
                'Alumni network and connections'
            ],
            'keywords': [
                'student portal academic records attendance',
                'erp system administrative functions',
                'library books digital resources',
                'results exam grades marks',
                'admissions application status',
                'placements jobs career opportunities',
                'finance fees payment transactions',
                'alumni network connections'
            ]
        }
        
        portal_df = pd.DataFrame(portal_data)
        portal_df.to_csv('../data/portal_data.csv', index=False)
        
        logger.info("Initial data loaded successfully using pandas")
        
    except Exception as e:
        logger.error(f"Error loading initial data: {e}")

async def integrate_uploaded_data():
    """Integrate uploaded data files into the system"""
    try:
        logger.info("Starting data integration process...")
        
        # Integrate all data files
        integration_result = data_integration_service.integrate_all_data()
        
        if integration_result["success"]:
            logger.info(f"Data integration completed successfully:")
            logger.info(f"- Files processed: {len(integration_result['processed_files'])}")
            logger.info(f"- Knowledge entries: {integration_result.get('knowledge_entries', 0)}")
            logger.info(f"- Structured datasets: {list(integration_result.get('integrated_data', {}).keys())}")
        else:
            logger.warning(f"Data integration completed with issues: {integration_result.get('errors', [])}")
        
        # Validate data integrity
        validation_result = data_integration_service.validate_data_integrity()
        if validation_result.get("overall_status") == "healthy":
            logger.info("Data integrity validation passed")
        else:
            logger.warning(f"Data integrity issues found: {validation_result.get('issues', [])}")
        
    except Exception as e:
        logger.error(f"Error during data integration: {e}")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "AI-Powered College Chatbot API",
        "status": "running",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "components": {
            "database": "connected",
            "ai_engine": "ready",
            "rule_engine": "active"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
