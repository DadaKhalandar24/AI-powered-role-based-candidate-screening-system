import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel

from database.database import get_db, SessionLocal
from database import models
from services.rag_service import rag_service
from services.interview_service import interview_service
from utils.resume_validation import (
    MAX_RESUME_SIZE_BYTES,
    ResumeTooLargeError,
    validate_resume_upload,
)

router = APIRouter()

class NextQuestionRequest(BaseModel):
    session_id: int

class AnswerRequest(BaseModel):
    session_id: int
    question_id: int
    answer: str

@router.get("/health")
def health_check():
    kb_stats = rag_service.get_collection_stats()
    return {
        "status": "healthy",
        "vector_store": kb_stats
    }

@router.get("/knowledge-base/status")
def knowledge_base_status():
    return rag_service.get_collection_stats()

@router.post("/upload")
async def upload_resume(file: UploadFile = File(...), role: str = Form(...), name: str = Form("Candidate"), db: Session = Depends(get_db)):
    try:
        # Read at most one byte beyond the limit so oversized files are rejected
        # without loading an unbounded upload into memory.
        content = await file.read(MAX_RESUME_SIZE_BYTES + 1)
        validate_resume_upload(
            filename=file.filename,
            role=role,
            content_size=len(content),
        )

        resume_text = rag_service.process_resume(content, file.filename)
        if not resume_text.strip():
            raise HTTPException(
                status_code=400,
                detail="Resume contains no readable text.",
            )

        skills = interview_service.extract_skills(resume_text)

        candidate = models.Candidate(
            name=name,
            resume_text=resume_text,
            extracted_skills=skills,
        )
        db.add(candidate)
        db.flush()

        session = models.InterviewSession(
            candidate_id=candidate.id,
            role_selected=role,
        )
        db.add(session)
        db.commit()
        db.refresh(candidate)
        db.refresh(session)

        return {
            "candidate_id": candidate.id,
            "session_id": session.id,
            "skills": skills,
            "role": role,
            "name": name,
        }
    except ResumeTooLargeError as e:
        db.rollback()
        raise HTTPException(status_code=413, detail=str(e))
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to process resume.",
        )
    finally:
        await file.close()

@router.post("/interview/next-question")
def get_next_question(req: NextQuestionRequest, db: Session = Depends(get_db)):
    session = db.query(models.InterviewSession).filter(models.InterviewSession.id == req.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    candidate = session.candidate
    
    # Get all previous interactions in this session (even if answer is pending) to guarantee uniqueness
    interactions = db.query(models.Interaction).filter(
        models.Interaction.session_id == req.session_id
    ).order_by(models.Interaction.created_at).all()
    
    prev_qa = [{"question": i.question, "answer": i.answer or "", "score": i.score} for i in interactions]

    
    question, context, topic, difficulty = interview_service.generate_question(
        role=session.role_selected,
        resume_skills=candidate.extracted_skills,
        previous_qa=prev_qa
    )
    
    new_interaction = models.Interaction(
        session_id=session.id,
        question=question,
        topic=topic,
        difficulty_level=difficulty,
        context_used=context
    )
    db.add(new_interaction)
    db.commit()
    db.refresh(new_interaction)
    
    return {
        "question_id": new_interaction.id,
        "question": question,
        "topic": topic,
        "difficulty": difficulty
    }

def evaluate_and_save_bg(interaction_id: int, question: str, answer: str, context: str):
    db = SessionLocal()
    try:
        evaluation = interview_service.evaluate_answer(
            question=question,
            answer=answer,
            context=context
        )
        interaction = db.query(models.Interaction).filter(models.Interaction.id == interaction_id).first()
        if interaction:
            interaction.evaluation = evaluation.get("feedback", "No feedback")
            interaction.score = evaluation.get("score", 0)
            db.commit()
    except Exception as e:
        print(f"Error in bg eval: {e}")
    finally:
        db.close()

@router.post("/interview/answer")
def submit_answer(req: AnswerRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    interaction = db.query(models.Interaction).filter(models.Interaction.id == req.question_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Question not found")
        
    interaction.answer = req.answer
    db.commit()
    
    background_tasks.add_task(evaluate_and_save_bg, interaction.id, interaction.question, req.answer, interaction.context_used or "")
    
    return {
        "status": "processing"
    }

@router.get("/session/{session_id}/summary")
def get_session_summary(session_id: int, db: Session = Depends(get_db)):
    session = db.query(models.InterviewSession).filter(models.InterviewSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    interactions = db.query(models.Interaction).filter(models.Interaction.session_id == session_id).all()
    
    summary = interview_service.generate_summary(session.role_selected, interactions)
    
    session.status = "completed"
    session.summary = summary
    db.commit()
    
    return {
        "role": session.role_selected,
        "candidate_name": session.candidate.name if session.candidate else "Candidate",
        "skills": session.candidate.extracted_skills if session.candidate else "",
        "summary": summary,
        "interactions": [
            {
                "question": i.question,
                "topic": i.topic or "Technical Concept",
                "difficulty": i.difficulty_level or "Medium",
                "answer": i.answer,
                "feedback": i.evaluation,
                "score": i.score
            } for i in interactions
        ]
    }

@router.get("/session/{session_id}/export")
def export_session_report(session_id: int, db: Session = Depends(get_db)):
    session = db.query(models.InterviewSession).filter(models.InterviewSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    interactions = db.query(models.Interaction).filter(models.Interaction.session_id == session_id).all()
    scores = [i.score for i in interactions if i.score is not None]
    avg_score = sum(scores) / len(scores) if scores else 0

    return {
        "export_timestamp": str(session.created_at),
        "candidate_name": session.candidate.name if session.candidate else "Candidate",
        "role": session.role_selected,
        "extracted_skills": session.candidate.extracted_skills if session.candidate else "",
        "average_score": round(avg_score, 1),
        "status": session.status,
        "summary": session.summary,
        "qa_history": [
            {
                "id": i.id,
                "question": i.question,
                "topic": i.topic,
                "difficulty": i.difficulty_level,
                "answer": i.answer,
                "feedback": i.evaluation,
                "score": i.score
            } for i in interactions
        ]
    }

