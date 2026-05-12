from typing import List

from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

from src.config import CHROMA_LOCAL_DIR, CHROMA_WEB_DIR
from src.embed.embedder import get_embedding_model


def get_chroma(collection_name: str, persist_dir: str) -> Chroma:
    embeddings = get_embedding_model()
    return Chroma(
        collection_name=collection_name,
        embedding_function=embeddings,
        persist_directory=persist_dir,
    )


def add_documents_to_store(docs: List[Document], source: str, batch_size: int = 50) -> Chroma:
    if source == "local":
        persist_dir = CHROMA_LOCAL_DIR
        collection_name = "local_docs"
    else:
        persist_dir = CHROMA_WEB_DIR
        collection_name = "web_docs"

    print(f"\n  Adding {len(docs)} documents to vector store (batch_size={batch_size})...")
    store = get_chroma(collection_name, persist_dir)
    
    # Add in batches to show progress and avoid memory issues
    total_batches = (len(docs) + batch_size - 1) // batch_size
    for i in range(0, len(docs), batch_size):
        batch = docs[i:i + batch_size]
        batch_num = (i // batch_size) + 1
        print(f"    [{batch_num}/{total_batches}] Adding {len(batch)} documents...", end=" ", flush=True)
        try:
            store.add_documents(batch)
            print("OK")
        except Exception as e:
            print(f"ERROR: {e}")
            raise
    
    print(f"  Persisting to disk...", end=" ", flush=True)
    store.persist()
    print("OK")
    print(f"  OK Stored in {persist_dir}")
    return store