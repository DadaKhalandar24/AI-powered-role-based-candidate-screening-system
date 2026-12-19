import unittest
from unittest.mock import Mock

from services.retrieval import retrieve_role_scoped_documents


class TestRoleScopedRetrieval(unittest.TestCase):

    def setUp(self):
        self.vector_store = Mock()

    def test_retrieves_documents_for_requested_role(self):
        documents = [
            Mock(page_content="Neural networks and transformers")
        ]

        self.vector_store.similarity_search.return_value = documents

        result = retrieve_role_scoped_documents(
            self.vector_store,
            "neural networks",
            "AI/ML Engineer",
        )

        self.assertEqual(result, documents)

        self.vector_store.similarity_search.assert_called_once_with(
            "neural networks",
            k=3,
            filter={"role": "AI/ML Engineer"},
        )

    def test_does_not_fallback_to_other_roles_when_empty(self):
        self.vector_store.similarity_search.return_value = []

        result = retrieve_role_scoped_documents(
            self.vector_store,
            "redis caching",
            "AI/ML Engineer",
        )

        self.assertEqual(result, [])

        self.vector_store.similarity_search.assert_called_once()

    def test_does_not_fallback_when_filter_fails(self):
        self.vector_store.similarity_search.side_effect = RuntimeError(
            "Role filter unavailable"
        )

        result = retrieve_role_scoped_documents(
            self.vector_store,
            "machine learning",
            "AI/ML Engineer",
        )

        self.assertEqual(result, [])

        self.vector_store.similarity_search.assert_called_once()

    def test_rejects_empty_query(self):
        result = retrieve_role_scoped_documents(
            self.vector_store,
            "",
            "AI/ML Engineer",
        )

        self.assertEqual(result, [])
        self.vector_store.similarity_search.assert_not_called()

    def test_rejects_empty_role(self):
        result = retrieve_role_scoped_documents(
            self.vector_store,
            "machine learning",
            "",
        )

        self.assertEqual(result, [])
        self.vector_store.similarity_search.assert_not_called()

    def test_rejects_invalid_k(self):
        with self.assertRaises(ValueError):
            retrieve_role_scoped_documents(
                self.vector_store,
                "machine learning",
                "AI/ML Engineer",
                k=0,
            )


if __name__ == "__main__":
    unittest.main()
