"""
Search the Hydra games dataset.

Usage:
    python search.py <query> [--limit 20]
    python search.py --interactive

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from build_dataset import SQLITE_DB, search_dataset


def print_results(results: list[dict], query: str) -> None:
    if not results:
        print(f"No results found for '{query}'")
        return

    print(f"\nFound {len(results)} result(s) for '{query}':\n")
    for i, r in enumerate(results, 1):
        uris = r.get("uris", "")
        uri_list = uris.split(" || ") if uris else []
        print(f"  {i}. [{r['source']}] {r['title']}")
        print(f"     Size: {r['file_size']} | Uploaded: {r['upload_date']}")
        print(f"     Link: {r['primary_uri']}")
        if len(uri_list) > 1:
            for extra in uri_list[1:]:
                print(f"     Alt:  {extra}")
        print()


def interactive() -> None:
    print("Hydra Games Search (type 'quit' to exit)")
    while True:
        try:
            q = input("\nSearch > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        if not q:
            continue
        if q.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break
        results = search_dataset(q)
        print_results(results, q)


def main() -> None:
    parser = argparse.ArgumentParser(description="Search the Hydra games dataset")
    parser.add_argument("query", nargs="?", help="Search keyword to match against game titles (case-insensitive, partial match)")
    parser.add_argument(
        "--limit", type=int, default=20, help="Max results to show (default: 20)"
    )
    parser.add_argument(
        "--interactive", "-i", action="store_true", help="Interactive search mode"
    )
    args = parser.parse_args()

    if args.interactive:
        interactive()
        return

    if not args.query:
        parser.print_help()
        sys.exit(1)

    results = search_dataset(args.query, limit=args.limit)
    print_results(results, args.query)


if __name__ == "__main__":
    main()
