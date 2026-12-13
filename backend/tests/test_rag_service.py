import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock, patch

import pytest


BACKEND_DIR = Path(__file__).resolve().parents[1]
RAG_SERVICE_PATH = BACKEND_DIR / "services" / "rag_service.py"


@pytest.fixture(scope="module")
def rag_service_class():
    """Load the real service module without initializing external AI dependencies."""
    splitter_module = ModuleType("langchain_text_splitters")
    splitter_module.RecursiveCharacterTextSplitter = lambda **kwargs: object()

    community_module = ModuleType("langchain_community")
    community_module.__path__ = []

    embeddings_module = ModuleType("langchain_community.embeddings")
    embeddings_module.HuggingFaceEmbeddings = lambda **kwargs: object()

    vectorstores_module = ModuleType("langchain_community.vectorstores")
    vectorstores_module.Chroma = lambda **kwargs: object()

    community_module.embeddings = embeddings_module
    community_module.vectorstores = vectorstores_module

    core_module = ModuleType("langchain_core")
    core_module.__path__ = []

    documents_module = ModuleType("langchain_core.documents")
    documents_module.Document = lambda **kwargs: SimpleNamespace(**kwargs)
    core_module.documents = documents_module

    fake_modules = {
        "fitz": ModuleType("fitz"),
        "langchain_text_splitters": splitter_module,
        "langchain_community": community_module,
        "langchain_community.embeddings": embeddings_module,
        "langchain_community.vectorstores": vectorstores_module,
        "langchain_core": core_module,
        "langchain_core.documents": documents_module,
    }

    spec = importlib.util.spec_from_file_location(
        "rag_service_module_under_test",
        RAG_SERVICE_PATH,
    )
    module = importlib.util.module_from_spec(spec)

    # The production module creates a global service instance on import.
    # Stub dependencies and skip only its local directory-existence check.
    with patch.dict(sys.modules, fake_modules), patch(
        "os.path.exists", return_value=True
    ):
        spec.loader.exec_module(module)

    return module.RAGService


@pytest.fixture
def service(rag_service_class):
    instance = rag_service_class.__new__(rag_service_class)
    instance.vector_store = Mock()
    return instance


def test_retrieve_context_returns_matching_role_documents(service):
    service.vector_store.similarity_search.return_value = [
        SimpleNamespace(page_content="Python interview material"),
        SimpleNamespace(page_content="FastAPI interview material"),
    ]

    result = service.retrieve_context("backend interview", "Backend Engineer", k=2)

    assert result == (
        "Python interview material\n\nFastAPI interview material"
    )
    service.vector_store.similarity_search.assert_called_once_with(
        "backend interview",
        k=2,
        filter={"role": "Backend Engineer"},
    )


def test_retrieve_context_returns_empty_when_role_has_no_documents(service):
    service.vector_store.similarity_search.return_value = []

    result = service.retrieve_context("vector databases", "AI/ML Engineer")

    assert result == ""
    service.vector_store.similarity_search.assert_called_once_with(
        "vector databases",
        k=3,
        filter={"role": "AI/ML Engineer"},
    )


def test_retrieve_context_does_not_fall_back_when_filtered_search_fails(service):
    service.vector_store.similarity_search.side_effect = RuntimeError(
        "Role filter is unavailable"
    )

    result = service.retrieve_context("Python interview", "Backend Engineer")

    assert result == ""
    service.vector_store.similarity_search.assert_called_once_with(
        "Python interview",
        k=3,
        filter={"role": "Backend Engineer"},
    )


def test_retrieve_context_preserves_requested_result_limit(service):
    service.vector_store.similarity_search.return_value = [
        SimpleNamespace(page_content="Role-specific context")
    ]

    service.retrieve_context("machine learning", "AI/ML Engineer", k=5)

    service.vector_store.similarity_search.assert_called_once_with(
        "machine learning",
        k=5,
        filter={"role": "AI/ML Engineer"},
    )
