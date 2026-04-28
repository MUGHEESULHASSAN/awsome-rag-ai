import argparse

from src.pipeline.rag_answer import answer_question


def main() -> None:
    parser = argparse.ArgumentParser(description="RAG CLI")
    parser.add_argument("question", type=str, help="Question to ask")
    parser.add_argument(
        "--source",
        type=str,
        default="local",
        choices=["local", "web", "both"],
        help="Which index to use",
    )
    args = parser.parse_args()

    answer_question(args.question, source=args.source)


if __name__ == "__main__":
    main()