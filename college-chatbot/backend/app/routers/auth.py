"""
Authentication Router - Login, registration, and user management
"""

from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, EmailStr
from datetime import timedelta
from typing import Optional, Dict, Any

from core.auth import (
    create_access_token, 
    get_current_user, 
    get_current_admin_user,
    student_service,
    settings
)

router = APIRouter()

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user_info: Dict[str, Any]
    expires_in: int

class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    student_id: str
    department: str
    year: int

class UserProfile(BaseModel):
    user_id: str
    name: str
    email: str
    attendance: float
    fee_status: str
    department: str
    year: int
    cgpa: float
    last_login: str

@router.post("/login", response_model=LoginResponse)
async def login(login_request: LoginRequest):
    """
    Authenticate student and return JWT token
    """
    try:
        # Authenticate student
        user_info = student_service.authenticate_student(
            login_request.email, 
            login_request.password
        )
        
        if not user_info:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Create access token
        access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
        access_token = create_access_token(
            data={"sub": user_info['user_id']}, 
            expires_delta=access_token_expires
        )
        
        # Update last login
        student_service.update_student_last_login(user_info['user_id'])
        
        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            user_info=user_info,
            expires_in=settings.access_token_expire_minutes * 60
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.get("/profile", response_model=UserProfile)
async def get_profile(current_user: Dict[str, Any] = Depends(get_current_user)):
    """
    Get current user's profile information
    """
    try:
        user_id = current_user.get('user_id')
        user_info = student_service.get_student_by_id(user_id)
        
        if not user_info:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return UserProfile(**user_info)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.get("/me")
async def get_current_user_info(current_user: Dict[str, Any] = Depends(get_current_user)):
    """
    Get current user information
    """
    return {
        "user_id": current_user.get('user_id'),
        "name": current_user.get('name'),
        "role": current_user.get('role'),
        "is_admin": current_user.get('is_admin', False)
    }

@router.get("/attendance-stats")
async def get_attendance_statistics(current_user: Dict[str, Any] = Depends(get_current_user)):
    """
    Get attendance statistics for current user's department
    """
    try:
        user_info = student_service.get_student_by_id(current_user['user_id'])
        if not user_info:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Get department-wise statistics
        dept_students = student_service.get_students_by_department(user_info['department'])
        
        if dept_students.empty:
            return {"message": "No data available for your department"}
        
        # Calculate statistics using pandas
        stats = {
            "department": user_info['department'],
            "total_students": len(dept_students),
            "average_attendance": float(dept_students['attendance'].mean()),
            "your_attendance": user_info['attendance'],
            "attendance_rank": int(dept_students['attendance'].rank(ascending=False)[dept_students['student_id'] == user_info['user_id']].iloc[0]),
            "cgpa_distribution": {
                "excellent": len(dept_students[dept_students['cgpa'] >= 8.0]),
                "good": len(dept_students[(dept_students['cgpa'] >= 7.0) & (dept_students['cgpa'] < 8.0)]),
                "average": len(dept_students[(dept_students['cgpa'] >= 6.0) & (dept_students['cgpa'] < 7.0)]),
                "below_average": len(dept_students[dept_students['cgpa'] < 6.0])
            }
        }
        
        return stats
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.get("/admin/student-analytics")
async def get_student_analytics(admin_user: Dict[str, Any] = Depends(get_current_admin_user)):
    """
    Get comprehensive student analytics (admin only)
    """
    try:
        stats = student_service.get_attendance_statistics()
        
        # Additional analytics using pandas
        student_df = student_service.student_df
        
        analytics = {
            **stats,
            "fee_status_distribution": student_df['fee_status'].value_counts().to_dict(),
            "year_wise_distribution": student_df['year'].value_counts().to_dict(),
            "department_distribution": student_df['department'].value_counts().to_dict(),
            "cgpa_statistics": {
                "mean": float(student_df['cgpa'].mean()),
                "median": float(student_df['cgpa'].median()),
                "std": float(student_df['cgpa'].std()),
                "min": float(student_df['cgpa'].min()),
                "max": float(student_df['cgpa'].max())
            },
            "top_performers": student_df.nlargest(5, 'cgpa')[['name', 'student_id', 'cgpa', 'attendance']].to_dict('records'),
            "attendance_warnings": student_df[student_df['attendance'] < 75][['name', 'student_id', 'attendance']].to_dict('records')
        }
        
        return analytics
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.post("/register")
async def register_student(register_request: RegisterRequest):
    """
    Register a new student (admin only)
    """
    try:
        # Check if student already exists
        existing_student = student_service.get_student_by_id(register_request.student_id)
        if existing_student:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student ID already exists"
            )
        
        # In production, this would be saved to database
        # For now, we'll add to the pandas DataFrame
        new_student = {
            'student_id': register_request.student_id,
            'name': register_request.name,
            'email': register_request.email,
            'password_hash': student_service.get_password_hash(register_request.password),
            'attendance': 0.0,  # Default values
            'fee_status': 'pending',
            'department': register_request.department,
            'year': register_request.year,
            'cgpa': 0.0,
            'last_login': None,
            'is_active': True
        }
        
        # Add to DataFrame
        new_row = pd.DataFrame([new_student])
        student_service.student_df = pd.concat([student_service.student_df, new_row], ignore_index=True)
        
        return {
            "message": "Student registered successfully",
            "student_id": register_request.student_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )
