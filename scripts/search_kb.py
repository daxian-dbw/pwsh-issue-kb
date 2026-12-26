#!/usr/bin/env python3
"""CLI smoke/debug entry point for the reusable product retrieval engine.

This command contains no retrieval logic; production callers should construct
one RetrievalEngine and reuse it in-process.
"""
import argparse
import json

try:
    from .retrieval import (
        DEFAULT_KB,
        DEFAULT_QUERY_MODEL,
        DEFAULT_RERANK_MODEL,
        DEFAULT_VECTORS,
        RetrievalEngine,
    )
except ImportError:
    from retrieval import (
        DEFAULT_KB,
        DEFAULT_QUERY_MODEL,
        DEFAULT_RERANK_MODEL,
        DEFAULT_VECTORS,
        RetrievalEngine,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="natural-language or exact-term query")
    parser.add_argument(
        "--mode",
        default="global_rerank",
        choices=["bm25", "vector", "hybrid", "global_rerank"],
        help="retrieval mode (default: global_rerank)",
    )
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--kb", default=DEFAULT_KB)
    parser.add_argument("--vectors", default=DEFAULT_VECTORS)
    parser.add_argument("--query-model", default=DEFAULT_QUERY_MODEL)
    parser.add_argument("--rerank-model", default=DEFAULT_RERANK_MODEL)
    parser.add_argument("--device", default="auto")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args()

    engine = RetrievalEngine(
        kb_path=args.kb,
        vectors_path=args.vectors,
        query_model_name=args.query_model,
        rerank_model_name=args.rerank_model,
        device=args.device,
    )
    results = engine.search(args.query, mode=args.mode, top_k=args.top_k)
    payload = [
        {
            "rank": rank,
            **result.to_dict(),
        }
        for rank, result in enumerate(results, start=1)
    ]
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=1))
    else:
        for result in payload:
            record = result["record"]
            print(
                f"{result['rank']}. {record['record_id']} "
                f"({record['issue_number']}) score={result['score']:.4f} "
                f"{record['summary']}"
            )


if __name__ == "__main__":
    main()
