from typing import List
from urllib.request import urlopen
from urllib.error import URLError
import trafilatura
from langchain_core.documents import Document


def fetch_url(url: str, timeout: int = 5) -> str:
    """Fetch URL with timeout and error handling."""
    try:
        print(f"  Fetching: {url}...", end=" ", flush=True)
        
        # Download with timeout (5 seconds)
        response = urlopen(url, timeout=timeout)
        downloaded = response.read()
        
        if not downloaded:
            print("❌ (empty response)")
            return ""
        
        # Extract text
        text = trafilatura.extract(downloaded, include_comments=False, include_tables=False)
        if text and text.strip():
            print(f"✓ ({len(text.split())} words)")
            return text
        else:
            print("❌ (no text extracted)")
            return ""
    except URLError as e:
        print(f"❌ (URL error: {type(e).__name__})")
        return ""
    except Exception as e:
        print(f"❌ (error: {type(e).__name__})")
        return ""


def load_web_documents(urls: List[str]) -> List[Document]:
    """Load documents from URLs with timeout and progress tracking."""
    docs: List[Document] = []
    print(f"\nFetching {len(urls)} URLs (timeout: 5s per URL)...")
    
    for i, url in enumerate(urls, 1):
        text = fetch_url(url, timeout=5)
        if text.strip():
            docs.append(Document(page_content=text, metadata={"source": url}))
    
    print(f"✓ Successfully fetched {len(docs)}/{len(urls)} URLs\n")
    return docs