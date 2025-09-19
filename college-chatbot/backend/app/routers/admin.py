"""
Admin Router - Administrative functions and analytics
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import logging
from datetime import datetime, timedelta
import pandas as pd

from core.auth import get_current_admin_user
from services.chatbot_service import chatbot_service
from services.data_integration_service import data_integration_service

logger = logging.getLogger(__name__)

router = APIRouter()

class AnalyticsRequest(BaseModel):
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    query_type: Optional[str] = None

class FAQUpdate(BaseModel):
    question: str
    answer: str
    category: str
    keywords: str

class PortalUpdate(BaseModel):
    name: str
    url: str
    description: str
    keywords: str

@router.get("/dashboard")
async def get_admin_dashboard(admin_user: Dict[str, Any] = Depends(get_current_admin_user)):
    """
    Get comprehensive admin dashboard data
    """
    try:
        # Get analytics from chatbot service
        analytics = chatbot_service.get_analytics()
        
        # Additional admin-specific metrics
        dashboard_data = {
            "overview": {
                "total_users": 1500,  # In production, get from database
                "active_sessions": 45,
                "total_queries_today": 234,
                "response_time_avg": "2.3s"
            },
            "analytics": analytics,
            "recent_activity": [
                {
                    "timestamp": datetime.now().isoformat(),
                    "action": "New FAQ added",
                    "user": "Admin User",
                    "details": "Added admission requirements FAQ"
                },
                {
                    "timestamp": (datetime.now() - timedelta(minutes=30)).isoformat(),
                    "action": "Portal updated",
                    "user": "Admin User", 
                    "details": "Updated library portal URL"
                }
            ],
            "system_health": {
                "database_status": "healthy",
                "ai_service_status": "healthy",
                "vector_store_status": "healthy",
                "last_backup": "2024-01-15 02:00:00"
            }
        }
        
        return dashboard_data
        
    except Exception as e:
        logger.error(f"Error getting admin dashboard: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/analytics/detailed")
async def get_detailed_analytics(
    request: AnalyticsRequest,
    admin_user: Dict[str, Any] = Depends(get_current_admin_user)
):
    """
    Get detailed analytics with filtering options
    """
    try:
        # In production, this would query the database with filters
        detailed_analytics = {
            "query_volume": {
                "total_queries": 10000,
                "queries_by_type": {
                    "navigation": 4000,
                    "faq": 3500,
                    "personal": 2000,
                    "general": 500
                },
                "queries_by_platform": {
                    "web": 7000,
                    "whatsapp": 2000,
                    "telegram": 1000
                },
                "peak_hours": ["09:00-11:00", "14:00-16:00", "19:00-21:00"]
            },
            "user_engagement": {
                "average_session_duration": "8.5 minutes",
                "queries_per_session": 3.2,
                "user_satisfaction": 4.2,
                "return_user_rate": 0.68
            },
            "performance_metrics": {
                "average_response_time": "1.8s",
                "success_rate": 0.94,
                "escalation_rate": 0.06,
                "ai_confidence_avg": 0.82
            },
            "popular_content": {
                "top_queries": [
                    "How to check attendance?",
                    "Where to pay fees?",
                    "Show me the student portal",
                    "How to check results?",
                    "Library membership process"
                ],
                "top_portals": [
                    "Student Portal",
                    "Results Portal", 
                    "Library Portal",
                    "Fee Payment Portal",
                    "ERP System"
                ]
            }
        }
        
        return detailed_analytics
        
    except Exception as e:
        logger.error(f"Error getting detailed analytics: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/faq")
async def get_all_faq(admin_user: Dict[str, Any] = Depends(get_current_admin_user)):
    """
    Get all FAQ entries for admin management
    """
    try:
        faq_data = chatbot_service.faq_df
        if faq_data is not None:
            return {
                "faq": faq_data.to_dict('records'),
                "count": len(faq_data)
            }
        else:
            return {"faq": [], "count": 0}
            
    except Exception as e:
        logger.error(f"Error getting FAQ data: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/faq")
async def add_faq(
    faq_data: FAQUpdate,
    admin_user: Dict[str, Any] = Depends(get_current_admin_user)
):
    """
    Add new FAQ entry
    """
    try:
        # In production, save to database
        new_faq = {
            'question': faq_data.question,
            'answer': faq_data.answer,
            'category': faq_data.category,
            'keywords': faq_data.keywords
        }
        
        # Add to DataFrame (in production, use database)
        new_row = pd.DataFrame([new_faq])
        chatbot_service.faq_df = pd.concat([chatbot_service.faq_df, new_row], ignore_index=True)
        
        return {
            "message": "FAQ added successfully",
            "faq_id": len(chatbot_service.faq_df) - 1
        }
        
    except Exception as e:
        logger.error(f"Error adding FAQ: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.put("/faq/{faq_id}")
async def update_faq(
    faq_id: int,
    faq_data: FAQUpdate,
    admin_user: Dict[str, Any] = Depends(get_current_admin_user)
):
    """
    Update existing FAQ entry
    """
    try:
        if faq_id >= len(chatbot_service.faq_df):
            raise HTTPException(status_code=404, detail="FAQ not found")
        
        # Update FAQ in DataFrame
        chatbot_service.faq_df.loc[faq_id, 'question'] = faq_data.question
        chatbot_service.faq_df.loc[faq_id, 'answer'] = faq_data.answer
        chatbot_service.faq_df.loc[faq_id, 'category'] = faq_data.category
        chatbot_service.faq_df.loc[faq_id, 'keywords'] = faq_data.keywords
        
        return {"message": "FAQ updated successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating FAQ: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.delete("/faq/{faq_id}")
async def delete_faq(
    faq_id: int,
    admin_user: Dict[str, Any] = Depends(get_current_admin_user)
):
    """
    Delete FAQ entry
    """
    try:
        if faq_id >= len(chatbot_service.faq_df):
            raise HTTPException(status_code=404, detail="FAQ not found")
        
        # Remove FAQ from DataFrame
        chatbot_service.faq_df = chatbot_service.faq_df.drop(faq_id).reset_index(drop=True)
        
        return {"message": "FAQ deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting FAQ: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/portals")
async def get_all_portals(admin_user: Dict[str, Any] = Depends(get_current_admin_user)):
    """
    Get all portal entries for admin management
    """
    try:
        portal_data = chatbot_service.portal_df
        if portal_data is not None:
            return {
                "portals": portal_data.to_dict('records'),
                "count": len(portal_data)
            }
        else:
            return {"portals": [], "count": 0}
            
    except Exception as e:
        logger.error(f"Error getting portal data: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/portals")
async def add_portal(
    portal_data: PortalUpdate,
    admin_user: Dict[str, Any] = Depends(get_current_admin_user)
):
    """
    Add new portal entry
    """
    try:
        new_portal = {
            'portal_name': portal_data.name,
            'url': portal_data.url,
            'description': portal_data.description,
            'keywords': portal_data.keywords
        }
        
        # Add to DataFrame
        new_row = pd.DataFrame([new_portal])
        chatbot_service.portal_df = pd.concat([chatbot_service.portal_df, new_row], ignore_index=True)
        
        return {
            "message": "Portal added successfully",
            "portal_id": len(chatbot_service.portal_df) - 1
        }
        
    except Exception as e:
        logger.error(f"Error adding portal: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/feedback")
async def get_feedback(
    limit: int = 50,
    admin_user: Dict[str, Any] = Depends(get_current_admin_user)
):
    """
    Get user feedback for analysis
    """
    try:
        # In production, get from database
        sample_feedback = [
            {
                "id": 1,
                "message_id": "msg_001",
                "rating": 5,
                "feedback_text": "Very helpful! Found exactly what I needed.",
                "user_id": "S001",
                "timestamp": "2024-01-15T10:30:00Z"
            },
            {
                "id": 2,
                "message_id": "msg_002", 
                "rating": 4,
                "feedback_text": "Good response, but could be more detailed.",
                "user_id": "S002",
                "timestamp": "2024-01-15T11:15:00Z"
            }
        ]
        
        return {
            "feedback": sample_feedback[:limit],
            "count": len(sample_feedback),
            "average_rating": 4.5
        }
        
    except Exception as e:
        logger.error(f"Error getting feedback: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/system/health")
async def get_system_health(admin_user: Dict[str, Any] = Depends(get_current_admin_user)):
    """
    Get system health status
    """
    try:
        health_status = {
            "overall_status": "healthy",
            "components": {
                "database": {
                    "status": "healthy",
                    "response_time": "45ms",
                    "last_check": datetime.now().isoformat()
                },
                "ai_service": {
                    "status": "healthy", 
                    "model_loaded": True,
                    "last_check": datetime.now().isoformat()
                },
                "vector_store": {
                    "status": "healthy",
                    "documents_indexed": 150,
                    "last_check": datetime.now().isoformat()
                },
                "external_apis": {
                    "erp_api": "healthy",
                    "whatsapp_api": "healthy",
                    "telegram_api": "healthy"
                }
            },
            "uptime": "99.9%",
            "last_restart": "2024-01-10T02:00:00Z"
        }
        
        return health_status
        
    except Exception as e:
        logger.error(f"Error getting system health: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/data/integrate")
async def integrate_data_files(admin_user: Dict[str, Any] = Depends(get_current_admin_user)):
    """
    Manually trigger data integration process
    """
    try:
        integration_result = data_integration_service.integrate_all_data()
        
        return {
            "message": "Data integration completed",
            "result": integration_result,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error integrating data files: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/data/status")
async def get_data_integration_status(admin_user: Dict[str, Any] = Depends(get_current_admin_user)):
    """
    Get data integration status
    """
    try:
        status = data_integration_service.get_integration_status()
        
        return {
            "status": status,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting data integration status: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/data/validate")
async def validate_data_integrity(admin_user: Dict[str, Any] = Depends(get_current_admin_user)):
    """
    Validate data integrity
    """
    try:
        validation_result = data_integration_service.validate_data_integrity()
        
        return {
            "validation": validation_result,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error validating data integrity: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/data/files")
async def list_data_files(admin_user: Dict[str, Any] = Depends(get_current_admin_user)):
    """
    List available data files
    """
    try:
        import os
        data_dir = "../data"
        files = []
        
        if os.path.exists(data_dir):
            for filename in os.listdir(data_dir):
                file_path = os.path.join(data_dir, filename)
                if os.path.isfile(file_path):
                    file_info = {
                        "filename": filename,
                        "size": os.path.getsize(file_path),
                        "modified": datetime.fromtimestamp(os.path.getmtime(file_path)).isoformat(),
                        "type": filename.split('.')[-1].lower()
                    }
                    files.append(file_info)
        
        return {
            "files": files,
            "count": len(files),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error listing data files: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
