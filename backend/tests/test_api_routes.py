import atexit
import os
import shutil
import sys
import tempfile
from types import ModuleType, SimpleNamespace

import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BACKEND_DIR)

# Use an isolated SQLite database for tests.
TEST_DB_DIR = tempfile.mkdtemp(prefix="aiscreen-tests-")
os.environ["DATABASE_URL"] = (
    f"sqlite:///{os.path.join(TEST_DB_DIR, 'test.db')}"
)
os.environ.setdefault("GEMINI_API_KEY", "")

atexit.register(shutil.rmtree, TEST_DB_DIR, ignore_errors=True)

# Replace external AI services with deterministic test doubles.
rag_module = ModuleType("services.rag_service")
rag_module.rag_service = SimpleNamespace(
    get_collection_stats=lambda: {
        "status": "active",
        "total_chunks": 0,
    },
    process_resume=lambda content, filename: content.decode("utf-8"),
)

interview_module = ModuleType("services.interview_service")
interview_module.interview_service = SimpleNamespace(
    extract_skills=lambda text: "Python, FastAPI"
)

sys.modules["services.rag_service"] = rag_module
sys.modules["services.interview_service"] = interview_module

from main import app
from database.database import Base, engine

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    yield

    Base.metadata.drop_all(bind=engine)


def test_health_endpoint():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_upload_resume_creates_candidate_and_session():
    response = client.post(
        "/api/upload",
        data={
            "role": "AI/ML Engineer",
            "name": "Test Candidate",
        },
        files={
            "file": (
                "resume.txt",
                b"Python FastAPI Machine Learning",
                "text/plain",
            )
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["candidate_id"] > 0
    assert result["session_id"] > 0
    assert result["name"] == "Test Candidate"
    assert result["role"] == "AI/ML Engineer"
    assert result["skills"] == "Python, FastAPI"


def test_next_question_returns_404_for_missing_session():
    response = client.post(
        "/api/interview/next-question",
        json={"session_id": 99999},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Session not found"


def test_submit_answer_returns_404_for_missing_question():
    response = client.post(
        "/api/interview/answer",
        json={
            "session_id": 99999,
            "question_id": 99999,
            "answer": "Python is a programming language.",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Question not found"


def test_session_summary_returns_404_for_missing_session():
    response = client.get("/api/session/99999/summary")

    assert response.status_code == 404
    assert response.json()["detail"] == "Session not found"
