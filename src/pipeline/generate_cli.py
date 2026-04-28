"""
CLI for generating AWS architecture diagrams from natural language prompts.

Usage:
  # Single prompt
  python -m src.pipeline.generate_cli "Create a 3-tier web app with EC2, RDS, and S3"

  # Interactive mode  
  python -m src.pipeline.generate_cli --interactive

  # Save to file
  python -m src.pipeline.generate_cli "Deploy Lambda behind API Gateway with DynamoDB" -o output.json

  # Use web index too
  python -m src.pipeline.generate_cli "..." --source both
"""

import argparse
import json
import sys

from src.pipeline.architecture_generator import generate_architecture


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate AWS architecture diagrams (ReactFlow JSON) from prompts"
    )
    parser.add_argument(
        "prompt",
        type=str,
        nargs="?",
        default=None,
        help="Architecture description prompt",
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output file path (default: print to stdout)",
    )
    parser.add_argument(
        "--source",
        type=str,
        default="local",
        choices=["local", "web", "both"],
        help="Which vector index to use for RAG context",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Interactive mode — keep asking for prompts",
    )
    args = parser.parse_args()

    if args.interactive:
        _interactive_mode(args.source)
        return

    if not args.prompt:
        parser.print_help()
        sys.exit(1)

    result = generate_architecture(args.prompt, source=args.source)
    output_json = json.dumps(result, indent=2)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output_json)
        print(f"\n✓ Architecture saved to: {args.output}")
        print(f"  {len(result['nodes'])} nodes, {len(result['edges'])} edges")
    else:
        print("\n--- Generated Architecture JSON ---\n")
        print(output_json)


def _interactive_mode(source: str) -> None:
    """Interactive loop for generating architectures."""
    print("\n" + "=" * 60)
    print("AWS ARCHITECTURE GENERATOR — Interactive Mode")
    print("=" * 60)
    print("Describe your AWS architecture, and I'll generate ReactFlow JSON.")
    print("Type 'exit' to quit.\n")

    counter = 1
    while True:
        try:
            prompt = input(">> ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if not prompt:
            continue
        if prompt.lower() in {"exit", "quit", "q"}:
            break

        result = generate_architecture(prompt, source=source)
        output_json = json.dumps(result, indent=2)

        # Auto-save each result
        filename = f"architecture_{counter}.json"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(output_json)
        print(f"✓ Saved to {filename}")
        print(f"  {len(result['nodes'])} nodes, {len(result['edges'])} edges\n")

        # Also print it
        print(output_json[:2000])
        if len(output_json) > 2000:
            print(f"  ... ({len(output_json)} total chars, see {filename} for full output)")
        print()
        counter += 1

    print("Bye!")


if __name__ == "__main__":
    main()
