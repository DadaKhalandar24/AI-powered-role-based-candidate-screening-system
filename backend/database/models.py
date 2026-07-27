from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database.database import Base

class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, default="Candidate")
    resume_text = Column(Text)
    extracted_skills = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    sessions = relationship("InterviewSession", back_populates="candidate")

class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"))
    role_selected = Column(String)
    status = Column(String, default="in_progress") # in_progress, completed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    summary = Column(Text, nullable=True)

    candidate = relationship("Candidate", back_populates="sessions")
    interactions = relationship("Interaction", back_populates="session")

class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"))
    question = Column(Text)
    topic = Column(String, nullable=True) # Topic evaluated by this question
    difficulty_level = Column(String, default="Medium") # Easy, Medium, Hard
    context_used = Column(Text, nullable=True) # What context was used for this question
    answer = Column(Text, nullable=True)
    evaluation = Column(Text, nullable=True)
    score = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    session = relationship("InterviewSession", back_populates="interactions")

