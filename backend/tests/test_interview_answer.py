import os
import sys
from types import ModuleType

# Keep route imports isolated from the real vector store and external LLM.
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

rag_module = ModuleType("services.rag_service")
rag_module.rag_service = object()
sys.modules["services.rag_service"] = rag_module

interview_module = ModuleType("services.interview_service")
interview_module.interview_service = object()
sys.modules["services.interview_service"] = interview_module

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api import routes
from database import models
from database.database import Base, get_db


@pytest.fixture
def database_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    testing_session = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )
    db = testing_session()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def client(database_session):
    app = FastAPI()
    app.include_router(routes.router)

    def override_get_db():
        yield database_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def create_interview_data(db):
    candidate = models.Candidate(
        name="Test Candidate",
        resume_text="Python backend engineer",
        extracted_skills="Python, FastAPI",
    )
    db.add(candidate)
    db.flush()

    owner_session = models.InterviewSession(
        candidate_id=candidate.id,
        role_selected="Backend Engineer",
    )
    other_session = models.InterviewSession(
        candidate_id=candidate.id,
        role_selected="AI/ML Engineer",
    )
    db.add_all([owner_session, other_session])
    db.flush()

    interaction = models.Interaction(
        session_id=owner_session.id,
        question="How does dependency injection work?",
        context_used="FastAPI dependency reference",
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return owner_session, other_session, interaction


def test_answer_is_saved_for_question_in_its_session(client, database_session):
    owner_session, _, interaction = create_interview_data(database_session)

    response = client.post(
        "/interview/answer",
        json={
            "session_id": owner_session.id,
            "question_id": interaction.id,
            "answer": "FastAPI resolves dependencies before calling the endpoint.",
        },
    )

    assert response.status_code == 200
    assert response.json() == {"status": "processing"}
    database_session.refresh(interaction)
    assert interaction.answer == (
        "FastAPI resolves dependencies before calling the endpoint."
    )


def test_answer_schedules_background_evaluation(client, database_session, monkeypatch):
    owner_session, _, interaction = create_interview_data(database_session)
    scheduled_tasks = []
    monkeypatch.setattr(
        routes,
        "evaluate_and_save_bg",
        lambda *args: scheduled_tasks.append(args),
    )

    response = client.post(
        "/interview/answer",
        json={
            "session_id": owner_session.id,
            "question_id": interaction.id,
            "answer": "A valid answer",
        },
    )

    assert response.status_code == 200
    assert scheduled_tasks == [
        (
            interaction.id,
            interaction.question,
            "A valid answer",
            interaction.context_used,
        )
    ]


def test_answer_rejects_question_from_another_session_without_mutation(
    client, database_session, monkeypatch
):
    _, other_session, interaction = create_interview_data(database_session)
    scheduled_tasks = []
    monkeypatch.setattr(
        routes,
        "evaluate_and_save_bg",
        lambda *args: scheduled_tasks.append(args),
    )

    response = client.post(
        "/interview/answer",
        json={
            "session_id": other_session.id,
            "question_id": interaction.id,
            "answer": "Must not be saved",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Question not found in this session"
    database_session.refresh(interaction)
    assert interaction.answer is None
    assert scheduled_tasks == []


def test_answer_rejects_nonexistent_question(client, database_session):
    owner_session, _, _ = create_interview_data(database_session)

    response = client.post(
        "/interview/answer",
        json={
            "session_id": owner_session.id,
            "question_id": 999999,
            "answer": "An answer",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Question not found in this session"


def test_answer_rejects_nonexistent_session(client, database_session):
    _, _, interaction = create_interview_data(database_session)

    response = client.post(
        "/interview/answer",
        json={
            "session_id": 999999,
            "question_id": interaction.id,
            "answer": "An answer",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Question not found in this session"
