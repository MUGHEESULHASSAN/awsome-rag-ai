import argparse

from src.pipeline.rag_answer import answer_question
from src.pipeline.architecture_generator import generate_architecture
import json


def main() -> None:
    parser = argparse.ArgumentParser(description="Interactive RAG CLI")
    parser.add_argument(
        "--source",
        type=str,
        default="local",
        choices=["local", "web", "both"],
        help="Which index to use",
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="arch",
        choices=["qa", "arch"],
        help="Mode: 'qa' for Q&A, 'arch' for architecture generation (default: arch)",
    )
    args = parser.parse_args()

    if args.mode == "arch":
        print("\n" + "=" * 60)
        print("AWS ARCHITECTURE GENERATOR — Interactive Mode")
        print("=" * 60)
        print("Describe your AWS infrastructure and I'll generate ReactFlow JSON.")
        print("Type 'exit' to quit.\n")
    else:
        print("Interactive RAG Q&A CLI")
        print("Type your question, or 'exit' to quit.\n")

    counter = 1
    while True:
        q = input(">> ").strip()
        if not q:
            continue
        if q.lower() in {"exit", "quit"}:
            break

        if args.mode == "arch":
            result = generate_architecture(q, source=args.source)
            output_json = json.dumps(result, indent=2)
            filename = f"architecture_{counter}.json"
            with open(filename, "w", encoding="utf-8") as f:
                f.write(output_json)
            print(f"\n✓ Saved to {filename}")
            print(f"  {len(result['nodes'])} nodes, {len(result['edges'])} edges")
            print(f"\n{output_json}\n")
            counter += 1
        else:
            answer_question(q, source=args.source)
        print()

    print("Bye!")


if __name__ == "__main__":
    main()