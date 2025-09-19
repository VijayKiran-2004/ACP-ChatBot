"""
Database configuration and models
"""

from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Text, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import pandas as pd
from datetime import datetime

from core.config import settings

# Database engine
engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Database Models
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True)
    name = Column(String)
    email = Column(String, unique=True)
    role = Column(String, default="student")  # student, faculty, admin
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class ChatSession(Base):
    __tablename__ = "chat_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, unique=True, index=True)
    user_id = Column(String)
    platform = Column(String, default="web")  # web, whatsapp, telegram
    created_at = Column(DateTime, default=datetime.utcnow)
    last_activity = Column(DateTime, default=datetime.utcnow)

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)
    user_id = Column(String, index=True)
    message = Column(Text)
    response = Column(Text)
    query_type = Column(String)  # navigation, faq, personal, general
    response_type = Column(String)
    confidence = Column(Float)
    platform = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)

class FAQ(Base):
    __tablename__ = "faq"
    
    id = Column(Integer, primary_key=True, index=True)
    question = Column(Text)
    answer = Column(Text)
    category = Column(String)
    keywords = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Portal(Base):
    __tablename__ = "portals"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    url = Column(String)
    description = Column(Text)
    keywords = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Feedback(Base):
    __tablename__ = "feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    message_id = Column(String, index=True)
    rating = Column(Integer)  # 1-5 scale
    feedback_text = Column(Text)
    user_id = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)

# Database utility functions
def create_tables():
    """Create all database tables"""
    Base.metadata.create_all(bind=engine)

def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def dataframe_to_database(df: pd.DataFrame, model_class, db_session):
    """Convert pandas DataFrame to database records"""
    try:
        for _, row in df.iterrows():
            record = model_class(**row.to_dict())
            db_session.add(record)
        db_session.commit()
        return True
    except Exception as e:
        db_session.rollback()
        raise e

def database_to_dataframe(model_class, db_session, **filters):
    """Convert database records to pandas DataFrame"""
    try:
        query = db_session.query(model_class)
        for key, value in filters.items():
            query = query.filter(getattr(model_class, key) == value)
        
        records = query.all()
        
        # Convert to list of dictionaries
        data = []
        for record in records:
            data.append({c.name: getattr(record, c.name) for c in record.__table__.columns})
        
        return pd.DataFrame(data)
    except Exception as e:
        raise e
