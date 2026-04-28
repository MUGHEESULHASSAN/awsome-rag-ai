from langchain_community.vectorstores import Chroma
from langchain_core.retrievers import BaseRetriever

from src.config import CHROMA_LOCAL_DIR, CHROMA_WEB_DIR, TOP_K
from src.embed.embedder import get_embedding_model


def load_store(source: str) -> Chroma:
    embeddings = get_embedding_model()
    if source == "local":
        store = Chroma(
            collection_name="local_docs",
            embedding_function=embeddings,
            persist_directory=CHROMA_LOCAL_DIR,
        )
        collection = store._collection
        if collection.count() == 0:
            print(f"⚠️  No documents in local index. Run the ingestion pipeline first.")
            return store
        return store
    store = Chroma(
        collection_name="web_docs",
        embedding_function=embeddings,
        persist_directory=CHROMA_WEB_DIR,
    )
    collection = store._collection
    if collection.count() == 0:
        print(f"⚠️  No documents in web index. Run the web scraper first.")
        return store
    return store


def get_retriever(source: str) -> BaseRetriever:
    store = load_store(source)
    return store.as_retriever(search_kwargs={"k": TOP_K})