from pathlib import Path
from typing import List

from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    Docx2txtLoader,
)
from langchain_core.documents import Document

from src.config import LOCAL_DOCS_DIR


def load_local_documents() -> List[Document]:
    docs: List[Document] = []
    base = Path(LOCAL_DOCS_DIR)

    if not base.exists():
        print(f"⚠️  Directory not found: {LOCAL_DOCS_DIR}")
        return docs

    files = list(base.rglob("*"))
    if not files:
        print(f"⚠️  No files found in {LOCAL_DOCS_DIR}")
        return docs

    print(f"\nScanning {LOCAL_DOCS_DIR}...")
    for path in files:
        if path.is_dir():
            continue

        suffix = path.suffix.lower()
        try:
            if suffix == ".pdf":
                print(f"  Loading PDF: {path.name}...", end=" ", flush=True)
                loader = PyPDFLoader(str(path))
                docs.extend(loader.load())
                print(f"OK ({len(docs)} pages total)")
            elif suffix == ".txt":
                print(f"  Loading TXT: {path.name}...", end=" ", flush=True)
                loader = TextLoader(str(path), encoding="utf-8")
                docs.extend(loader.load())
                print("OK")
            elif suffix == ".docx":
                print(f"  Loading DOCX: {path.name}...", end=" ", flush=True)
                loader = Docx2txtLoader(str(path))
                docs.extend(loader.load())
                print("OK")
        except Exception as e:
            print(f"ERROR: (error: {e})")

    return docs