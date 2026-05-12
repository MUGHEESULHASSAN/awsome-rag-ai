from langchain_community.embeddings import HuggingFaceEmbeddings

from src.config import EMBEDDING_MODEL

# Cache the embedding model to avoid reloading
_embedding_model = None


def get_embedding_model() -> HuggingFaceEmbeddings:
    global _embedding_model
    
    if _embedding_model is not None:
        return _embedding_model
    
    print(f"Loading embedding model: {EMBEDDING_MODEL}... (this may take a moment)")
    _embedding_model = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        encode_kwargs={"normalize_embeddings": True},
    )
    print("OK Embedding model loaded successfully")
    return _embedding_model