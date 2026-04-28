from src.retrieve.retriever import get_retriever

def run_query(query: str, source: str = "local") -> None:
    print(f"\nSearching {source} index...")
    retriever = get_retriever(source)
    results = retriever.invoke(query)

    if not results:
        print(f"No results found for query in {source} index")
        return

    print(f"\nTop results from {source}:\n")
    for i, doc in enumerate(results, start=1):
        meta = doc.metadata or {}
        src = meta.get("source", "unknown")
        print(f"[{i}] Source: {src}")
        print(doc.page_content[:500])
        print("-" * 80)


if __name__ == "__main__":
    q = "What is retrieval augmented generation?"
    print("Starting query retrieval test...")
    run_query(q, source="local")
    run_query(q, source="web")