from typing import List

from langchain_groq import ChatGroq
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate

from src.retrieve.retriever import get_retriever
from src.config import GROQ_MODEL, TOP_K
from src.services.guardrails import check_query_scope, get_out_of_scope_message


def format_sources(docs: List[Document]) -> str:
    lines = []
    for i, d in enumerate(docs, start=1):
        src = d.metadata.get("source", "unknown")
        lines.append(f"[{i}] {src}")
    return "\n".join(lines)


def format_context(docs: List[Document]) -> str:
    return "\n\n".join(d.page_content for d in docs)


def retrieve_docs(query: str, source: str) -> List[Document]:
    if source == "both":
        k_each = max(1, TOP_K // 2)
        local_docs = get_retriever("local").invoke(query)[:k_each]
        web_docs = get_retriever("web").invoke(query)[:k_each]
        return local_docs + web_docs

    return get_retriever(source).invoke(query)


def answer_question(query: str, source: str = "local") -> None:
    # Check if query is within scope (use keyword-based detection for speed)
    is_in_scope, reason = check_query_scope(query, use_llm=False)
    
    if not is_in_scope:
        print(get_out_of_scope_message(query))
        return
    
    try:
        docs = retrieve_docs(query, source)

        if not docs:
            print("No relevant documents found. Please ask a question within the knowledge base.")
            return

        context = format_context(docs)
        sources = format_sources(docs)

        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", "You are a helpful assistant. Use ONLY the provided context to answer questions."),
                ("human", "Question: {question}\n\nContext:\n{context}\n\nProvide a concise answer based on the context."),
            ]
        )

        llm = ChatGroq(model_name=GROQ_MODEL)
        response = llm.invoke(prompt.format_messages(question=query, context=context))

        print("\nAnswer:\n")
        print(response.content)
        print("\nSources:\n")
        print(sources)
    except Exception as e:
        print(f"Error processing query: {str(e)}")
        print("Please try a different question.")


if __name__ == "__main__":
    q = "Explain what Retrieval-Augmented Generation is."
    answer_question(q, source="both")