from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from datetime import datetime
from typing import Optional
import json
from typing import Generator

from config.config import settings

Base = declarative_base()

class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, unique=True, index=True)
    business_type = Column(String, index=True)
    customer_phone = Column(String, index=True)
    customer_name = Column(String)
    status = Column(String, default="active")  # active, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    messages = relationship("Message", back_populates="conversation")
    appointments = relationship("Appointment", back_populates="conversation")
    feedback = relationship("Feedback", back_populates="conversation")

class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    sender = Column(String)  # user, bot
    message_type = Column(String)  # text, audio
    content = Column(Text)
    audio_file_path = Column(String, nullable=True)
    confidence_score = Column(Float, nullable=True)
    intent = Column(String, nullable=True)
    entities = Column(Text, nullable=True)  # JSON string
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    conversation = relationship("Conversation", back_populates="messages")

class Appointment(Base):
    __tablename__ = "appointments"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    customer_name = Column(String)
    customer_phone = Column(String)
    service_type = Column(String)
    appointment_date = Column(DateTime)
    appointment_time = Column(String)
    status = Column(String, default="scheduled")  # scheduled, confirmed, cancelled, completed
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    conversation = relationship("Conversation", back_populates="appointments")

class Feedback(Base):
    __tablename__ = "feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    rating = Column(Integer)  # 1-5 scale
    feedback_text = Column(Text)
    category = Column(String)  # service, product, staff, overall
    sentiment = Column(String)  # positive, negative, neutral
    created_at = Column(DateTime, default=datetime.utcnow)
    
    conversation = relationship("Conversation", back_populates="feedback")

class CallAnalytics(Base):
    __tablename__ = "call_analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    call_duration = Column(Integer)  # in seconds
    user_talk_time = Column(Integer)  # in seconds
    bot_talk_time = Column(Integer)  # in seconds
    interruptions_count = Column(Integer)
    sentiment_trend = Column(Text)  # JSON string
    completion_status = Column(String)  # completed, abandoned, transferred
    success_score = Column(Float)  # 0-1 scale
    created_at = Column(DateTime, default=datetime.utcnow)

class AgentEvaluation(Base):
    __tablename__ = "agent_evaluations"
    
    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    response_time = Column(Float)  # average response time
    accuracy_score = Column(Float)  # 0-1 scale
    empathy_score = Column(Float)  # 0-1 scale
    problem_resolution = Column(Boolean)
    customer_satisfaction = Column(Float)  # 0-1 scale
    evaluation_date = Column(DateTime, default=datetime.utcnow)

# Database setup
engine = create_engine(settings.DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_tables():
    Base.metadata.create_all(bind=engine)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()