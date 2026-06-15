from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from app.config import settings

# Global instance — created once when the app starts, reused on every request
_vector_store: Chroma | None = None


def get_vector_store() -> Chroma:
    """
    Return the ChromaDB vector store.

    ChromaDB stores food nutrition documents as vectors so we can search
    them by meaning (e.g. "high protein food" finds "chicken breast").
    The data lives on disk in ./chroma_db so it survives restarts.
    """
    global _vector_store

    if _vector_store is None:
        _vector_store = Chroma(
            collection_name="usda_foods",
            embedding_function=OpenAIEmbeddings(
                model="text-embedding-3-small",
                api_key=settings.OPENAI_API_KEY,
            ),
            persist_directory="./chroma_db",
        )

    return _vector_store
