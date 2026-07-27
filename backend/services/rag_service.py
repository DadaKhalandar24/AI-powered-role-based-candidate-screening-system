import os
import tempfile
import fitz  # PyMuPDF
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

class RAGService:
    def __init__(self):
        # We use a lightweight local embedding model
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.persist_directory = "./chroma_db"
        
        # Ensure directory exists
        if not os.path.exists(self.persist_directory):
            os.makedirs(self.persist_directory)
            
        self.vector_store = Chroma(
            persist_directory=self.persist_directory,
            embedding_function=self.embeddings
        )
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )

    def process_resume(self, resume_bytes: bytes, filename: str) -> str:
        """Extracts text from a resume PDF or text file."""
        text = ""
        if filename.lower().endswith(".pdf"):
            try:
                doc = fitz.open(stream=resume_bytes, filetype="pdf")
                for page in doc:
                    text += page.get_text()
                doc.close()
            except Exception as e:
                print(f"Error reading PDF stream: {e}")
                text = ""
        else:
            # Assume text/plain
            text = resume_bytes.decode('utf-8', errors='ignore')
            
        return text

    def ingest_markdown_file(self, file_path: str, role: str) -> int:
        """Ingests a markdown textbook/knowledge base file into the vector store."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Document {file_path} not found.")

        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()

        chunks = self.text_splitter.split_text(text)
        documents = [
            Document(
                page_content=chunk,
                metadata={"role": role, "source": os.path.basename(file_path)}
            )
            for chunk in chunks
        ]

        self.vector_store.add_documents(documents)
        return len(documents)

    def get_collection_stats(self) -> dict:
        """Returns stats about the Chroma vector store."""
        try:
            collection = self.vector_store._collection
            count = collection.count()
            return {"status": "active", "total_chunks": count}
        except Exception as e:
            return {"status": "error", "message": str(e), "total_chunks": 0}

    def retrieve_context(self, query: str, role: str, k: int = 3) -> str:
        """Retrieves relevant context based on query and role."""
        try:
            # Try to filter by role if possible
            results = self.vector_store.similarity_search(query, k=k, filter={"role": role})
            if not results:
                # Fallback to general search
                results = self.vector_store.similarity_search(query, k=k)
        except Exception:
            # Filter might not be supported in older Chroma versions in this specific way
            results = self.vector_store.similarity_search(query, k=k)
            
        context = "\n\n".join([doc.page_content for doc in results])
        return context

rag_service = RAGService()

