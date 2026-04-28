import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env from the project root (rag-ai/.env)
_env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(_env_path)

PROJECT_NAME = "rag-ai"
LOCAL_DOCS_DIR = "data/local_docs"
WEB_CACHE_DIR = "data/web_cache"
INDEX_DIR = "indexes"
CHROMA_LOCAL_DIR = "indexes/chroma_local"
CHROMA_WEB_DIR = "indexes/chroma_web"
OUTPUT_DIR = "output"

EMBEDDING_MODEL = "intfloat/e5-base-v2"
CHUNK_SIZE = 512  # Smaller chunks for better granularity
CHUNK_OVERLAP = 100
TOP_K = 5

# Groq API configuration (loaded from .env)
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
# Options: "llama-3.3-70b-versatile", "llama3-70b-8192", "mixtral-8x7b-32768", "llama-3.1-8b-instant"
GROQ_MODEL = "llama-3.3-70b-versatile"