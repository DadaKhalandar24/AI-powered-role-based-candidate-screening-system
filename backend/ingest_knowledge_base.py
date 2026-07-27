import os
import sys

# Ensure backend path is in sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.rag_service import rag_service

ROLE_MAPPING = {
    "aiml_engineer.md": "AI/ML Engineer",
    "backend_engineer.md": "Backend Engineer",
    "data_scientist.md": "Data Scientist",
    "fullstack_developer.md": "Full Stack Developer",
}

def ingest_all_knowledge_bases():
    kb_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "knowledge_base")
    if not os.path.exists(kb_dir):
        print(f"Knowledge base directory missing at {kb_dir}")
        return

    print("--- Starting Knowledge Base Ingestion ---")
    total_chunks = 0
    for filename, role in ROLE_MAPPING.items():
        file_path = os.path.join(kb_dir, filename)
        if os.path.exists(file_path):
            print(f"\nProcessing {filename} for role: '{role}'...")
            count = rag_service.ingest_markdown_file(file_path, role)
            total_chunks += count
            print(f"Ingested {count} chunks for {role}")
        else:
            print(f"Skipping {filename} — file not found.")

    print(f"\n=== Ingestion Complete: {total_chunks} total chunks indexed into ChromaDB ===")

if __name__ == "__main__":
    ingest_all_knowledge_bases()
