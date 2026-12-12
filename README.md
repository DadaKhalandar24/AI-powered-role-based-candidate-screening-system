# AIScreen — AI-Powered Role-Based Candidate Screening System

![Architecture](https://img.shields.io/badge/Architecture-RAG%20%2B%20FastAPI%20%2B%20React-blue)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)
![React](https://img.shields.io/badge/Frontend-React%20%2B%20Vite-61DAFB)
![ChromaDB](https://img.shields.io/badge/Vector%20Store-ChromaDB-orange)
![Gemini](https://img.shields.io/badge/LLM-Google%20Gemini-8E44AD)

**AIScreen** is an intelligent candidate screening platform that integrates **Retrieval-Augmented Generation (RAG)**, dynamic context construction, and adaptive technical interview workflows. Rather than relying on static question banks, AIScreen parses candidate resumes, retrieves role-specific textbook references from a local vector store, and dynamically generates grounded, progressive technical questions.

---

## 📋 Table of Contents

- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Key Design Decisions](#-key-design-decisions)
- [Repository Structure](#-repository-structure)
- [Setup & Execution Guide](#-setup--execution-guide)
- [API Endpoint Reference](#-api-endpoint-reference)

---

## 🌟 Key Features

1. **Resume Intelligence & Skill Parsing**:
   - Accepts **PDF** and **TXT** resume uploads.
   - Extracts candidate skills, tools, and domain exposure via LLM with keyword fallback mechanisms.

2. **Role-Specific RAG Knowledge Base**:
   - Embedded ChromaDB vector store populated with textbook-quality technical reference material across 4 roles:
     - **AI/ML Engineer**: Deep learning, RAG, PyTorch/TensorFlow, NLP, optimization.
     - **Backend Engineer**: System design, microservices, caching, databases, APIs.
     - **Data Scientist**: EDA, statistical modeling, feature engineering, A/B testing.
     - **Full Stack Developer**: React reconciliation, state management, REST APIs, ORM mapping.

3. **Dynamic Context Construction**:
   - Analyzes candidate background, target role, and interview history to generate target search queries.
   - Grounded RAG retrieval ensures questions are rooted in reference materials rather than unconstrained LLM output.

4. **Adaptive Questioning & Difficulty**:
   - Dynamically shifts difficulty (**Easy**, **Medium**, **Hard**) based on running candidate evaluation scores.
   - Prevents duplicate topic evaluation across interview rounds.

5. **Asynchronous Non-Blocking Evaluation**:
   - Evaluates candidate answers in background tasks, generating qualitative feedback and numerical scores (1-10) without blocking the UI.

6. **Interactive UI & JSON Report Export**:
   - Premium dark-mode React interface with visual stepper, progress indicators, difficulty badges, and downloadable JSON reports.

---

## 🏗️ System Architecture

```mermaid
graph TD
    User([Candidate / Recruiter]) -->|1. Upload Resume & Select Role| Frontend[React Single Page Application]
    Frontend -->|2. POST /api/upload| FastAPI[FastAPI Backend Service]
    
    subgraph Resume Processing & Skill Extraction
        FastAPI -->|Parse PDF/TXT| PyMuPDF[PyMuPDF / Text Reader]
        FastAPI -->|Extract Competencies| GeminiExtract[LLM / Skill Extractor]
    end

    subgraph Dynamic Context Construction
        FastAPI -->|3. POST /api/interview/next-question| Planner[LLM Context Planner]
        Planner -->|Generate Target Query| VectorDB[(ChromaDB Vector Store)]
        VectorDB -->|Retrieve Relevant Passages| KnowledgeBase[Role-Specific Markdown KB]
    end

    subgraph Grounded Question Generation
        KnowledgeBase -->|Grounding Context| GeminiGen[LLM Question Synthesizer]
        GeminiGen -->|Grounded Question + Topic + Difficulty| Frontend
    end

    subgraph Async Answer Evaluation & Storage
        Frontend -->|4. POST /api/interview/answer| FastAPI
        FastAPI -->|Background Task| Evaluator[LLM Answer Evaluator]
        Evaluator -->|Save Evaluation & Score| SQLite[(SQLite Database / app.db)]
    end

    Frontend -->|5. GET /api/session/summary| SummaryReport[Executive Evaluation Report]
```

### System Flow Sequence

1. **Upload & Skill Extraction**: Candidate uploads resume and selects target role -> System extracts candidate technical competencies.
2. **Context Construction**: LLM context planner reviews target role, candidate background, and previous Q&A history to select the next un-evaluated topic and construct a search query.
3. **Knowledge Retrieval (RAG)**: Search query queries ChromaDB vector store filtering by role metadata to retrieve textbook reference passages.
4. **Question Generation**: LLM question synthesizer generates a single conceptual/applied question grounded in the retrieved textbook context.
5. **Answer Evaluation**: Candidate submits answer -> Background task evaluates correctness against context and records score (1-10).
6. **Summary Report**: System generates hiring recommendation and score breakdown upon session completion.

---

## 🎯 Key Design Decisions

### 1. Decoupled 3-Step RAG Pipeline
- **Decision**: Separated interview question generation into three discrete steps:
  1. *Context Construction* (Identifying topic & generating vector query)
  2. *Knowledge Retrieval* (ChromaDB similarity search)
  3. *Question Synthesis* (LLM prompt grounded in context)
- **Rationale**: Combining query creation and generation in a single prompt often leads to hallucinated context or vague questions. Decoupling ensures every question is grounded in verifiable reference material and prevents duplicate topic evaluation.

### 2. Asynchronous Non-Blocking Evaluation
- **Decision**: Implemented candidate response scoring via FastAPI `BackgroundTasks`.
- **Rationale**: Evaluating responses with an LLM can take 1 to 3 seconds. By accepting candidate submissions instantly and processing evaluations asynchronously in the background, UI latency remains under 200ms while the candidate reads the next question.

### 3. Graceful Fallback Architecture
- **Decision**: Built multi-tiered fallbacks across the application stack:
  - Resume Parsing: PyMuPDF -> LLM extraction -> Keyword fallback.
  - LLM Rate Limit/Quota Handling: Automatic role-specific fallback topic pools + indexed fallback templates.
  - SQLite Schema Auto-Migration: Automatic column checks on startup.
- **Rationale**: Ensures the application remains functional and interactive even if API quotas or network delays occur.

### 4. Role-Filtered Vector Grounding
- **Decision**: Indexed knowledge base markdown files into ChromaDB with explicit `role` metadata tags.
- **Rationale**: Filters vector search results to ensure an AI/ML Engineer candidate is evaluated against deep learning literature, whereas a Backend Engineer is evaluated against distributed systems documentation.

---

## 📁 Repository Structure

```
Ai ml project/
├── backend/
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py              # REST API Endpoints
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py              # Environment configuration & DB path resolution
│   ├── database/
│   │   ├── __init__.py
│   │   ├── database.py            # SQLAlchemy engine & session maker
│   │   └── models.py              # Candidate, InterviewSession, Interaction models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── interview_service.py   # RAG pipeline, context planner & evaluation
│   │   └── rag_service.py         # ChromaDB indexing & similarity search
│   ├── knowledge_base/            # Role-specific reference content (Markdown)
│   │   ├── aiml_engineer.md
│   │   ├── backend_engineer.md
│   │   ├── data_scientist.md
│   │   └── fullstack_developer.md
│   ├── ingest_knowledge_base.py   # Knowledge base vector ingestion script
│   ├── main.py                    # FastAPI application entrypoint & auto-migration
│   ├── requirements.txt           # Python backend dependencies
│   └── .env                       # Environment variables (GEMINI_API_KEY)
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── UploadForm.jsx         # Step 1: Resume upload & role selection
│   │   │   ├── SkillsPreview.jsx      # Step 2: Extracted skills review
│   │   │   ├── InterviewInterface.jsx # Step 3: Interactive chat workspace
│   │   │   └── SummaryReport.jsx      # Step 4: Final executive assessment
│   │   ├── App.jsx                    # Application layout & state machine
│   │   ├── App.css                    # Custom UI styles & animations
│   │   ├── index.css                  # Tailwind CSS setup
│   │   └── main.jsx
│   ├── index.html                     # HTML shell
│   ├── package.json                   # Frontend dependencies
│   ├── tailwind.config.js
│   └── vite.config.js
├── run.ps1                        # Automatic starter script (PowerShell)
└── README.md
```

---

## 🚀 Setup & Execution Guide

### Prerequisites

- **Python**: 3.10 or higher
- **Node.js**: v18 or higher
- **Google Gemini API Key**: [Get a key from Google AI Studio](https://aistudio.google.com/)

---

### Option A: Automated One-Click Launch (Recommended)

In PowerShell, run the starter script from the root directory:

```powershell
.\run.ps1
```

This script will:
1. Ingest/verify the knowledge base into ChromaDB.
2. Launch the FastAPI backend on `http://localhost:8000`.
3. Launch the React frontend on `http://localhost:5173`.

---

### Option B: Manual Step-by-Step Setup

#### Step 1: Backend Setup & Knowledge Base Ingestion

1. Navigate to the `backend` directory:
   ```bash
   cd backend
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # On Windows PowerShell:
   .\venv\Scripts\Activate.ps1
   # On Linux/macOS:
   source venv/bin/activate
   ```

3. Install backend dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create/configure your `.env` file inside `backend/`:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   DATABASE_URL=sqlite:///./app.db
   ```

5. Ingest knowledge base documents into ChromaDB:
   ```bash
   python ingest_knowledge_base.py
   ```

6. Start the FastAPI server:
   ```bash
   python main.py
   ```
   *Backend running at*: `http://localhost:8000` (API Docs at `http://localhost:8000/docs`)

---

#### Step 2: Frontend Setup

1. Open a new terminal window and navigate to the `frontend` directory:
   ```bash
   cd frontend
   ```

2. Install Node.js dependencies:
   ```bash
   npm install
   ```

3. Start the Vite development server:
   ```bash
   npm run dev
   ```
   *Frontend running at*: `http://localhost:5173`

---

## 🔌 API Endpoint Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Service health status & vector store chunk stats |
| `GET` | `/api/knowledge-base/status` | Current indexed document count in ChromaDB |
| `POST` | `/api/upload` | Uploads candidate resume & creates interview session |
| `POST` | `/api/interview/next-question` | Executes RAG pipeline to generate next grounded question |
| `POST` | `/api/interview/answer` | Accepts answer & schedules async evaluation |
| `GET` | `/api/session/{session_id}/summary` | Returns final evaluation report & Q&A breakdown |
| `GET` | `/api/session/{session_id}/export` | Downloads interview report as JSON |

---

## Automated Backend Testing

The backend includes automated API tests using pytest and FastAPI TestClient.

### Run Tests

```bash
cd backend

pip install -r requirements.txt

python -m pytest
```

### Test Coverage

- Health endpoint response
- Resume upload and candidate creation
- Missing interview session handling
- Missing question handling
- Missing session summary handling

Tests use isolated SQLite storage and mocked AI services.
They do not require a Gemini API key or external AI API calls.

---

## 🔬 System Verification

To verify full system functionality:

1. **Backend Verification**:
   ```bash
   cd backend
   .\venv\Scripts\python.exe -c "import main; print('Backend syntax OK')"
   ```

2. **Frontend Production Build Verification**:
   ```bash
   cd frontend
   npm run build
   ```
