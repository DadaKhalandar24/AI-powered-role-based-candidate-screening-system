from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

from core.config import settings
from database.database import engine, Base
from api.routes import router as api_router

# Create DB tables
Base.metadata.create_all(bind=engine)

# Auto-migrate SQLite schema for missing columns if app.db exists
try:
    import sqlite3
    db_file = settings.DATABASE_URL.replace("sqlite:///./", "").replace("sqlite:///", "")
    if os.path.exists(db_file):
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(interactions)")
        cols = [row[1] for row in cursor.fetchall()]
        if cols:
            if "topic" not in cols:
                cursor.execute("ALTER TABLE interactions ADD COLUMN topic TEXT")
            if "difficulty_level" not in cols:
                cursor.execute("ALTER TABLE interactions ADD COLUMN difficulty_level TEXT")
            conn.commit()
        conn.close()
except Exception as e:
    print(f"Auto-migration note: {e}")


app = FastAPI(title=settings.PROJECT_NAME)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

app.include_router(api_router, prefix="/api")

from fastapi.responses import Response

@app.get("/")
def read_root():
    return {"message": "Welcome to AI/ML Candidate Screening System API"}

@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(status_code=204)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
