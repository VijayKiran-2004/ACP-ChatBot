"""
ERP Router - Integration with college ERP systems
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import logging
from datetime import datetime, timedelta
import pandas as pd

from core.auth import get_current_user, student_service

logger = logging.getLogger(__name__)

router = APIRouter()

class AttendanceRecord(BaseModel):
    subject: str
    total_classes: int
    attended_classes: int
    percentage: float
    status: str  # good, warning, critical

class ExamResult(BaseModel):
    subject: str
    exam_type: str
    marks_obtained: int
    total_marks: int
    grade: str
    semester: int

class FeeRecord(BaseModel):
    fee_type: str
    amount: float
    due_date: str
    status: str  # paid, pending, overdue
    payment_date: Optional[str] = None

class CourseSchedule(BaseModel):
    subject: str
    faculty: str
    room: str
    time: str
    day: str

@router.get("/attendance")
async def get_attendance(current_user: Dict[str, Any] = Depends(get_current_user)):
    """
    Get detailed attendance records for the student
    """
    try:
        user_id = current_user.get('user_id')
        student_info = student_service.get_student_by_id(user_id)
        
        if not student_info:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # In production, this would fetch from ERP system
        # For now, return sample data
        attendance_records = [
            AttendanceRecord(
                subject="Data Structures",
                total_classes=30,
                attended_classes=28,
                percentage=93.33,
                status="good"
            ),
            AttendanceRecord(
                subject="Database Management",
                total_classes=25,
                attended_classes=20,
                percentage=80.0,
                status="good"
            ),
            AttendanceRecord(
                subject="Computer Networks",
                total_classes=28,
                attended_classes=19,
                percentage=67.86,
                status="warning"
            ),
            AttendanceRecord(
                subject="Software Engineering",
                total_classes=32,
                attended_classes=32,
                percentage=100.0,
                status="good"
            )
        ]
        
        overall_attendance = sum(record.percentage for record in attendance_records) / len(attendance_records)
        
        return {
            "student_id": user_id,
            "overall_attendance": round(overall_attendance, 2),
            "attendance_records": [record.dict() for record in attendance_records],
            "summary": {
                "total_subjects": len(attendance_records),
                "subjects_with_good_attendance": len([r for r in attendance_records if r.status == "good"]),
                "subjects_with_warning": len([r for r in attendance_records if r.status == "warning"]),
                "subjects_with_critical": len([r for r in attendance_records if r.status == "critical"])
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting attendance: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/results")
async def get_exam_results(
    semester: Optional[int] = None,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get exam results for the student
    """
    try:
        user_id = current_user.get('user_id')
        student_info = student_service.get_student_by_id(user_id)
        
        if not student_info:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # In production, this would fetch from ERP system
        sample_results = [
            ExamResult(
                subject="Data Structures",
                exam_type="Midterm",
                marks_obtained=85,
                total_marks=100,
                grade="A",
                semester=3
            ),
            ExamResult(
                subject="Data Structures",
                exam_type="Final",
                marks_obtained=92,
                total_marks=100,
                grade="A+",
                semester=3
            ),
            ExamResult(
                subject="Database Management",
                exam_type="Midterm",
                marks_obtained=78,
                total_marks=100,
                grade="B+",
                semester=3
            ),
            ExamResult(
                subject="Database Management",
                exam_type="Final",
                marks_obtained=88,
                total_marks=100,
                grade="A",
                semester=3
            ),
            ExamResult(
                subject="Computer Networks",
                exam_type="Midterm",
                marks_obtained=72,
                total_marks=100,
                grade="B",
                semester=3
            ),
            ExamResult(
                subject="Computer Networks",
                exam_type="Final",
                marks_obtained=81,
                total_marks=100,
                grade="A-",
                semester=3
            )
        ]
        
        # Filter by semester if specified
        if semester:
            sample_results = [r for r in sample_results if r.semester == semester]
        
        # Calculate CGPA
        grade_points = {"A+": 10, "A": 9, "A-": 8, "B+": 7, "B": 6, "B-": 5, "C+": 4, "C": 3, "C-": 2, "D": 1, "F": 0}
        total_points = sum(grade_points.get(result.grade, 0) for result in sample_results)
        cgpa = total_points / len(sample_results) if sample_results else 0
        
        return {
            "student_id": user_id,
            "semester": semester or "All",
            "results": [result.dict() for result in sample_results],
            "cgpa": round(cgpa, 2),
            "summary": {
                "total_exams": len(sample_results),
                "subjects": len(set(result.subject for result in sample_results)),
                "average_marks": round(sum(result.marks_obtained for result in sample_results) / len(sample_results), 2) if sample_results else 0
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting exam results: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/fees")
async def get_fee_status(current_user: Dict[str, Any] = Depends(get_current_user)):
    """
    Get fee payment status and details
    """
    try:
        user_id = current_user.get('user_id')
        student_info = student_service.get_student_by_id(user_id)
        
        if not student_info:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # In production, this would fetch from ERP system
        fee_records = [
            FeeRecord(
                fee_type="Tuition Fee",
                amount=50000.0,
                due_date="2024-02-15",
                status="paid",
                payment_date="2024-01-10"
            ),
            FeeRecord(
                fee_type="Library Fee",
                amount=2000.0,
                due_date="2024-02-15",
                status="paid",
                payment_date="2024-01-12"
            ),
            FeeRecord(
                fee_type="Examination Fee",
                amount=1500.0,
                due_date="2024-03-01",
                status="pending",
                payment_date=None
            ),
            FeeRecord(
                fee_type="Hostel Fee",
                amount=25000.0,
                due_date="2024-01-31",
                status="overdue",
                payment_date=None
            )
        ]
        
        total_amount = sum(fee.amount for fee in fee_records)
        paid_amount = sum(fee.amount for fee in fee_records if fee.status == "paid")
        pending_amount = sum(fee.amount for fee in fee_records if fee.status in ["pending", "overdue"])
        
        return {
            "student_id": user_id,
            "fee_records": [fee.dict() for fee in fee_records],
            "summary": {
                "total_amount": total_amount,
                "paid_amount": paid_amount,
                "pending_amount": pending_amount,
                "payment_status": "partial" if pending_amount > 0 else "complete"
            },
            "upcoming_due_dates": [
                {"fee_type": fee.fee_type, "due_date": fee.due_date, "amount": fee.amount}
                for fee in fee_records if fee.status in ["pending", "overdue"]
            ]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting fee status: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/schedule")
async def get_course_schedule(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get current course schedule for the student
    """
    try:
        user_id = current_user.get('user_id')
        student_info = student_service.get_student_by_id(user_id)
        
        if not student_info:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # In production, this would fetch from ERP system
        schedule = [
            CourseSchedule(
                subject="Data Structures",
                faculty="Dr. Smith",
                room="CS-101",
                time="09:00-10:30",
                day="Monday"
            ),
            CourseSchedule(
                subject="Database Management",
                faculty="Prof. Johnson",
                room="CS-102",
                time="11:00-12:30",
                day="Monday"
            ),
            CourseSchedule(
                subject="Computer Networks",
                faculty="Dr. Brown",
                room="CS-103",
                time="14:00-15:30",
                day="Tuesday"
            ),
            CourseSchedule(
                subject="Software Engineering",
                faculty="Prof. Davis",
                room="CS-104",
                time="10:00-11:30",
                day="Wednesday"
            ),
            CourseSchedule(
                subject="Data Structures Lab",
                faculty="Dr. Smith",
                room="CS-Lab-1",
                time="15:00-17:00",
                day="Thursday"
            )
        ]
        
        # Group by day
        schedule_by_day = {}
        for course in schedule:
            if course.day not in schedule_by_day:
                schedule_by_day[course.day] = []
            schedule_by_day[course.day].append(course.dict())
        
        return {
            "student_id": user_id,
            "current_semester": 3,
            "schedule": schedule_by_day,
            "total_subjects": len(schedule),
            "schedule_updated": "2024-01-15T10:00:00Z"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting course schedule: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/notifications")
async def get_notifications(
    limit: int = 10,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get notifications and announcements for the student
    """
    try:
        user_id = current_user.get('user_id')
        
        # In production, this would fetch from ERP system
        notifications = [
            {
                "id": 1,
                "title": "Midterm Exam Schedule Released",
                "message": "Midterm exams for Semester 3 will be conducted from March 15-25, 2024",
                "type": "academic",
                "priority": "high",
                "timestamp": "2024-01-15T09:00:00Z",
                "is_read": False
            },
            {
                "id": 2,
                "title": "Fee Payment Reminder",
                "message": "Examination fee of ₹1,500 is due on March 1, 2024",
                "type": "financial",
                "priority": "medium",
                "timestamp": "2024-01-14T14:30:00Z",
                "is_read": False
            },
            {
                "id": 3,
                "title": "Library Book Return",
                "message": "Please return 'Data Structures and Algorithms' by February 20, 2024",
                "type": "library",
                "priority": "low",
                "timestamp": "2024-01-13T11:15:00Z",
                "is_read": True
            },
            {
                "id": 4,
                "title": "Placement Drive - Tech Corp",
                "message": "Tech Corp is conducting campus recruitment on March 10, 2024. Register by March 5",
                "type": "placement",
                "priority": "high",
                "timestamp": "2024-01-12T16:45:00Z",
                "is_read": False
            }
        ]
        
        return {
            "student_id": user_id,
            "notifications": notifications[:limit],
            "unread_count": len([n for n in notifications if not n["is_read"]]),
            "total_count": len(notifications)
        }
        
    except Exception as e:
        logger.error(f"Error getting notifications: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: int,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Mark a notification as read
    """
    try:
        # In production, update in database
        return {
            "message": "Notification marked as read",
            "notification_id": notification_id
        }
        
    except Exception as e:
        logger.error(f"Error marking notification as read: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/profile")
async def get_detailed_profile(current_user: Dict[str, Any] = Depends(get_current_user)):
    """
    Get detailed student profile with academic information
    """
    try:
        user_id = current_user.get('user_id')
        student_info = student_service.get_student_by_id(user_id)
        
        if not student_info:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # Enhanced profile with academic details
        detailed_profile = {
            **student_info,
            "academic_info": {
                "current_semester": 3,
                "program": "Bachelor of Technology",
                "specialization": "Computer Science and Engineering",
                "enrollment_year": 2022,
                "expected_graduation": "2026",
                "academic_standing": "Good"
            },
            "contact_info": {
                "phone": "+91-9876543210",
                "address": "123 College Street, City, State - 123456",
                "emergency_contact": "+91-9876543211",
                "email": student_info.get('email')
            },
            "academic_performance": {
                "cgpa": student_info.get('cgpa', 0),
                "attendance": student_info.get('attendance', 0),
                "credits_completed": 45,
                "credits_remaining": 75
            }
        }
        
        return detailed_profile
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting detailed profile: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

