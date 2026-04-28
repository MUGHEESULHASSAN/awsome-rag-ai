"""
AWS Architecture Diagram Generator — Main Entry Point

Usage:
  # Interactive mode (default) — type prompts, get architecture JSON
  python run.py

  # Single prompt mode
  python run.py "3-tier web app with EC2, RDS, and S3"

  # Save output to a file
  python run.py "Lambda behind API Gateway with DynamoDB" -o my_arch.json

  # Use both local + web indexes for richer RAG context
  python run.py --source both

  # Q&A mode (ask questions about AWS instead of generating diagrams)
  python run.py --mode qa
"""

import argparse
import json
import os
import sys

from src.pipeline.architecture_generator import generate_architecture
from src.pipeline.rag_answer import answer_question
from src.config import GROQ_API_KEY, GROQ_MODEL, OUTPUT_DIR


def ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def run_single(prompt: str, source: str, output_path: str | None) -> None:
    """Generate architecture for a single prompt."""
    result = generate_architecture(prompt, source=source)
    output_json = json.dumps(result, indent=2)

    if output_path:
        ensure_output_dir()
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(output_json)
        print(f"\n✓ Architecture saved to: {output_path}")
        print(f"  {len(result['nodes'])} nodes, {len(result['edges'])} edges")
    else:
        print("\n--- Generated Architecture JSON ---\n")
        print(output_json)


def run_interactive_arch(source: str) -> None:
    """Interactive loop — user types prompts, system generates architecture."""
    print("\n" + "=" * 60)
    print("  AWS ARCHITECTURE GENERATOR — Interactive Mode")
    print(f"  Model: {GROQ_MODEL} (via Groq API)")
    print("=" * 60)
    print("Describe your AWS infrastructure and I'll generate ReactFlow JSON.")
    print("Each result is auto-saved to the 'output/' folder.")
    print("Type 'exit' or 'quit' to stop.\n")

    ensure_output_dir()
    counter = 1

    while True:
        try:
            prompt = input(">> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not prompt:
            continue
        if prompt.lower() in {"exit", "quit", "q"}:
            break

        result = generate_architecture(prompt, source=source)
        output_json = json.dumps(result, indent=2)

        # Auto-save
        filename = os.path.join(OUTPUT_DIR, f"architecture_{counter}.json")
        with open(filename, "w", encoding="utf-8") as f:
            f.write(output_json)
        print(f"\n✓ Saved to {filename}")
        print(f"  {len(result['nodes'])} nodes, {len(result['edges'])} edges\n")

        # Print preview
        print(output_json[:2000])
        if len(output_json) > 2000:
            print(f"  ... ({len(output_json)} total chars — see {filename} for full output)")
        print()
        counter += 1

    print("Bye!")


def run_interactive_qa(source: str) -> None:
    """Interactive Q&A loop."""
    print("\n" + "=" * 60)
    print("  RAG Q&A Mode")
    print(f"  Model: {GROQ_MODEL} (via Groq API)")
    print("=" * 60)
    print("Ask questions about AWS services.")
    print("Type 'exit' or 'quit' to stop.\n")

    while True:
        try:
            question = input(">> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not question:
            continue
        if question.lower() in {"exit", "quit", "q"}:
            break

        answer_question(question, source=source)
        print()

    print("Bye!")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="AWS Architecture Diagram Generator (Groq + RAG)"
    )
    parser.add_argument(
        "prompt",
        type=str,
        nargs="?",
        default=None,
        help="Architecture description (omit for interactive mode)",
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Save JSON output to this file path",
    )
    parser.add_argument(
        "--source",
        type=str,
        default="local",
        choices=["local", "web", "both"],
        help="Which vector index to use (default: local)",
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="arch",
        choices=["arch", "qa"],
        help="'arch' = architecture generation, 'qa' = Q&A (default: arch)",
    )
    args = parser.parse_args()

    # --- Validate API key ---
    if not GROQ_API_KEY:
        print("ERROR: GROQ_API_KEY is not set.")
        print("Add it to your .env file:  GROQ_API_KEY=gsk_...")
        sys.exit(1)

    # --- Single prompt mode ---
    if args.prompt:
        if args.mode == "qa":
            answer_question(args.prompt, source=args.source)
        else:
            run_single(args.prompt, args.source, args.output)
        return

    # --- Interactive mode ---
    if args.mode == "qa":
        run_interactive_qa(args.source)
    else:
        run_interactive_arch(args.source)


if __name__ == "__main__":
    main()
