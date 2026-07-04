"""Command-line interface for doceval."""

import argparse
import sys
from doceval import evaluate, DocEvaluator, __version__


def main():
    parser = argparse.ArgumentParser(prog="doceval", description="Evaluate AI-generated documentation quality.")
    parser.add_argument("--version", action="version", version=f"doceval {__version__}")
    subparsers = parser.add_subparsers(dest="command")

    eval_parser = subparsers.add_parser("check", help="Evaluate a response")
    eval_parser.add_argument("--query", "-q", required=True)
    eval_parser.add_argument("--response", "-r", required=True)
    eval_parser.add_argument("--json", action="store_true")
    eval_parser.add_argument("--keywords", "-k", nargs="*")

    pipe_parser = subparsers.add_parser("pipe", help="Read response from stdin")
    pipe_parser.add_argument("--query", "-q", required=True)
    pipe_parser.add_argument("--json", action="store_true")

    subparsers.add_parser("interactive", help="Interactive evaluation mode")

    args = parser.parse_args()

    if args.command == "check":
        result = evaluate(args.query, args.response, args.keywords)
        if args.json:
            print(result.to_json())
        else:
            print(result.summary())
        sys.exit(0 if result.passed else 1)
    elif args.command == "pipe":
        response = sys.stdin.read()
        result = evaluate(args.query, response)
        if args.json:
            print(result.to_json())
        else:
            print(result.summary())
        sys.exit(0 if result.passed else 1)
    elif args.command == "interactive":
        run_interactive()
    else:
        parser.print_help()


def run_interactive():
    print(f"doceval v{__version__} (interactive mode)")
    print("Type a query, then paste the response. Type 'exit' to quit.\n")
    evaluator = DocEvaluator()
    while True:
        try:
            query = input("Query: ").strip()
            if query.lower() == "exit":
                break
            if not query:
                continue
            print("Response (end with an empty line):")
            lines = []
            while True:
                line = input()
                if line == "":
                    break
                lines.append(line)
            response = "\n".join(lines)
            if not response.strip():
                print("Empty response.\n")
                continue
            result = evaluator.evaluate(query, response)
            print()
            print(result.summary())
            print("-" * 60)
            print()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
