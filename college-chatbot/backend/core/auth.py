"""
Authentication and Authorization system
"""

from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import pandas as pd

from core.config import settings

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT token handling
security = HTTPBearer()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt

def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """Verify JWT token and return payload"""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except JWTError:
        return None

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Optional[Dict[str, Any]]:
    """Get current authenticated user"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = verify_token(credentials.credentials)
        if payload is None:
            raise credentials_exception
        
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
            
        # In production, fetch user from database
        # For now, return mock user data
        return {
            "user_id": user_id,
            "name": "Sample User",
            "role": "student",
            "is_admin": False
        }
        
    except JWTError:
        raise credentials_exception

def get_current_admin_user(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Get current user and verify admin privileges"""
    if not current_user.get("is_admin", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return current_user

class StudentDataService:
    """Service for handling student data using pandas"""
    
    def __init__(self):
        self.student_df = None
        self.load_student_data()
    
    def load_student_data(self):
        """Load student data from CSV using pandas"""
        try:
            # In production, this would load from database
            # For now, we'll create sample data
            sample_data = {
                'student_id': ['S001', 'S002', 'S003', 'S004', 'S005'],
                'name': ['John Doe', 'Jane Smith', 'Bob Johnson', 'Alice Brown', 'Charlie Wilson'],
                'email': ['john@college.edu', 'jane@college.edu', 'bob@college.edu', 'alice@college.edu', 'charlie@college.edu'],
                'password_hash': [get_password_hash('password123') for _ in range(5)],
                'attendance': [85.5, 92.3, 78.9, 88.7, 91.2],
                'fee_status': ['paid', 'pending', 'paid', 'paid', 'overdue'],
                'department': ['Computer Science', 'Electronics', 'Mechanical', 'Computer Science', 'Civil'],
                'year': [3, 2, 4, 1, 3],
                'cgpa': [8.2, 7.8, 7.1, 8.9, 6.8],
                'last_login': [datetime.now().isoformat() for _ in range(5)],
                'is_active': [True for _ in range(5)]
            }
            
            self.student_df = pd.DataFrame(sample_data)
            
        except Exception as e:
            print(f"Error loading student data: {e}")
            self.student_df = pd.DataFrame()
    
    def authenticate_student(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        """Authenticate student using pandas data"""
        try:
            # Find student by email
            student_data = self.student_df[self.student_df['email'] == email]
            
            if student_data.empty:
                return None
            
            student = student_data.iloc[0]
            
            # Verify password
            if not verify_password(password, student['password_hash']):
                return None
            
            # Return student info (excluding password hash)
            return {
                'user_id': student['student_id'],
                'name': student['name'],
                'email': student['email'],
                'role': 'student',
                'is_admin': False,
                'attendance': student['attendance'],
                'fee_status': student['fee_status'],
                'department': student['department'],
                'year': student['year'],
                'cgpa': student['cgpa']
            }
            
        except Exception as e:
            print(f"Error authenticating student: {e}")
            return None
    
    def get_student_by_id(self, student_id: str) -> Optional[Dict[str, Any]]:
        """Get student data by ID using pandas"""
        try:
            student_data = self.student_df[self.student_df['student_id'] == student_id]
            
            if student_data.empty:
                return None
            
            student = student_data.iloc[0]
            return {
                'user_id': student['student_id'],
                'name': student['name'],
                'email': student['email'],
                'attendance': student['attendance'],
                'fee_status': student['fee_status'],
                'department': student['department'],
                'year': student['year'],
                'cgpa': student['cgpa'],
                'last_login': student['last_login']
            }
            
        except Exception as e:
            print(f"Error getting student data: {e}")
            return None
    
    def update_student_last_login(self, student_id: str):
        """Update student's last login time using pandas"""
        try:
            mask = self.student_df['student_id'] == student_id
            self.student_df.loc[mask, 'last_login'] = datetime.now().isoformat()
            
        except Exception as e:
            print(f"Error updating last login: {e}")
    
    def get_students_by_department(self, department: str) -> pd.DataFrame:
        """Get students by department using pandas filtering"""
        try:
            return self.student_df[self.student_df['department'] == department].copy()
        except Exception as e:
            print(f"Error filtering by department: {e}")
            return pd.DataFrame()
    
    def get_attendance_statistics(self) -> Dict[str, Any]:
        """Get attendance statistics using pandas analytics"""
        try:
            stats = {
                'total_students': len(self.student_df),
                'average_attendance': self.student_df['attendance'].mean(),
                'attendance_distribution': {
                    'excellent': len(self.student_df[self.student_df['attendance'] >= 90]),
                    'good': len(self.student_df[(self.student_df['attendance'] >= 75) & (self.student_df['attendance'] < 90)]),
                    'warning': len(self.student_df[(self.student_df['attendance'] >= 60) & (self.student_df['attendance'] < 75)]),
                    'critical': len(self.student_df[self.student_df['attendance'] < 60])
                },
                'department_wise': self.student_df.groupby('department')['attendance'].mean().to_dict()
            }
            return stats
        except Exception as e:
            print(f"Error getting attendance statistics: {e}")
            return {}

# Global instance
student_service = StudentDataService()
