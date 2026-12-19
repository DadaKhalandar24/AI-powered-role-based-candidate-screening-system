import logging

logger = logging.getLogger(__name__)


def retrieve_role_scoped_documents(
    vector_store,
    query: str,
    role: str,
    k: int = 3,
):
    """
    Retrieve documents exclusively from the requested role.

    Never fall back to unrestricted retrieval because that
    could introduce knowledge belonging to another job role.
    """
    if not query or not query.strip():
        return []

    if not role or not role.strip():
        return []

    if k < 1:
        raise ValueError("k must be greater than zero")

    try:
        return vector_store.similarity_search(
            query,
            k=k,
            filter={"role": role},
        )
    except Exception:
        logger.exception(
            "Role-scoped retrieval failed for role: %s",
            role,
        )
        return []
