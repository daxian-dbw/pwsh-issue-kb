#!/usr/bin/env python3
"""Evaluation-only harness for hybrid retrieval with optional reranking.
Product callers must use scripts.retrieval.RetrievalEngine.

All modes share the same candidate generation:

    BM25 Top-50 + BGE-M3 vector Top-50
        -> RRF (k=60) -> candidate Top-20

Modes:
    hybrid
        RRF Top-5 records. This is the retrieval baseline.
    hybrid_rerank
        RRF Top-20 -> cross-encoder scores all candidates -> Top-5.
        This is the global reranker version.
    hybrid_issue_locked
        Take the first 5 issues in RRF order, then one record per issue
        (the RRF-best record). No cross-encoder.
    hybrid_issue_locked_rerank
        Same issue selection as issue-locked, but within each selected issue
        the cross-encoder chooses the best record. Issue order stays in RRF
        order, so the reranker cannot remove an issue that RRF selected.

The issue-locked modes directly address the failure mode where one issue's
sibling records crowd other issues out of the Top-5. Cross-encoder scores are
not blended with RRF scores in this version.

Usage:
    python3 scripts/eval_rerank.py                    # combined 159 cases
    python3 scripts/eval_rerank.py --split extended \
        --out data/generated/eval_rerank_ext_result.json
    python3 scripts/eval_rerank.py --limit 5      # smoke test

Output:
    data/generated/eval_rerank_result.json
with params / modes / candidate_recall / delta / focus sections.
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bm25 import BM25Index, load_kb
from eval_cases import load_cases
from eval_vector import (
    DEFAULT_INSTRUCTION,
    DEFAULT_MODEL,
    best_abstention_threshold,
    load_vectors,
    rrf_merge,
    run_eval,
    top_cosine,
)
from rerank import DEFAULT_MODEL as DEFAULT_RERANK_MODEL, Reranker, detect_device

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def group_by_issue(candidates, issue_limit):
    """Group RRF candidates by issue, preserving first-appearance order.

    Args:
        candidates: [(rrf_score, record)] sorted best-first.
        issue_limit: maximum number of distinct issues to keep.

    Returns:
        [(issue_number, [record, ...]), ...], in RRF order. Records inside an
        issue stay in RRF order (best first).
    """
    groups = []
    by_issue = {}
    for _, record in candidates:
        issue_number = record["issue_number"]
        if issue_number not in by_issue:
            if len(groups) >= issue_limit:
                continue
            by_issue[issue_number] = []
            groups.append((issue_number, by_issue[issue_number]))
        by_issue[issue_number].append(record)
    return groups


def _percentile(values, fraction):
    """Nearest-rank percentile; returns None for an empty list."""
    if not values:
        return None
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, int(round((len(ordered) - 1) * fraction))))
    return round(ordered[index], 2)


def _candidate_recall(cases, candidate_hits, candidate_top):
    """How often the expected issue/record is present before reranking.

    A reranker cannot recover a case that never entered the candidate pool, so
    this is the prerequisite metric for any rerank gain.
    """
    issue_n = issue_hit = record_n = record_hit = 0
    for case in cases:
        if case.get("expected") is None:
            continue
        issue_n += 1
        hits = candidate_hits(case["query"])
        issue_numbers = [record["issue_number"] for _, record in hits]
        record_ids = [record["record_id"] for _, record in hits]
        if case["expected"] in issue_numbers:
            issue_hit += 1
        expected_record = case.get("expected_record_id")
        if expected_record:
            record_n += 1
            if expected_record in record_ids:
                record_hit += 1
    return {
        "candidate_top": candidate_top,
        "issue_n": issue_n,
        "issue_hit": issue_hit,
        "issue_recall": round(issue_hit / issue_n, 4) if issue_n else None,
        "record_n": record_n,
        "record_hit": record_hit,
        "record_recall": round(record_hit / record_n, 4) if record_n else None,
    }


def _delta(base_rows, rerank_rows):
    """Cases fixed/broken by a rerank mode, at issue and record level."""
    issue_fixed = []
    issue_broken = []
    record_fixed = []
    record_broken = []
    for base, rerank in zip(base_rows, rerank_rows):
        if base["pass"] != rerank["pass"]:
            change = {
                "query": base["query"],
                "expected": base["expected"],
                "before_rank": base["rank"],
                "after_rank": rerank["rank"],
            }
            (issue_fixed if rerank["pass"] else issue_broken).append(change)
        if base.get("record_pass") != rerank.get("record_pass"):
            change = {
                "query": base["query"],
                "expected_record_id": base["expected_record_id"],
                "before_rank": base["record_rank"],
                "after_rank": rerank["record_rank"],
            }
            (record_fixed if rerank["record_pass"] else record_broken).append(change)
    return {
        "issue_fixed": issue_fixed,
        "issue_broken": issue_broken,
        "record_fixed": record_fixed,
        "record_broken": record_broken,
    }


def _abstention_focus(cases, rank_fn):
    """Top-1 reranker score distributions, plus the best global threshold.

    Cross-encoder scores are not probabilities; the threshold sweep is only a
    diagnostic for whether a usable separator exists.
    """
    answerable_scores = []
    answerable_top1 = {}
    abstain_scores = {}
    abstain_by_category = {}
    abstain_values = []
    for case in cases:
        hits = rank_fn(case["query"])
        score = hits[0][0] if hits else 0.0
        if case.get("expected") is None:
            abstain_scores[case["query"]] = round(score, 3)
            abstain_values.append(score)
            category = case.get("category") or "abstain"
            abstain_by_category.setdefault(category, {})[case["query"]] = round(score, 3)
        else:
            answerable_scores.append(score)
            answerable_top1[case["query"]] = round(score, 3)

    answerable_scores.sort()
    n_answerable = len(answerable_scores)
    abstain_max = max(abstain_values) if abstain_values else None
    answerable_min = answerable_scores[0] if n_answerable else None
    return {
        "abstain_top1": abstain_scores,
        "abstain_by_category": abstain_by_category,
        "answerable_top1": answerable_top1,
        "abstain_top1_max": round(abstain_max, 3) if abstain_max is not None else None,
        "answerable_top1_min": round(answerable_min, 3) if answerable_min is not None else None,
        "answerable_top1_p10": (round(answerable_scores[n_answerable // 10], 3)
                               if n_answerable else None),
        "answerable_top1_median": (round(answerable_scores[n_answerable // 2], 3)
                                  if n_answerable else None),
        "separation": (round(answerable_min - abstain_max, 3)
                      if answerable_min is not None and abstain_max is not None else None),
        "best_threshold": best_abstention_threshold(answerable_scores, abstain_values),
    }


def _qa_rank(rows, expected=9284):
    row = next((r for r in rows if r["expected"] == expected and r["kind"] == "qa"), None)
    return row["rank"] if row else None


def _latency_summary(values):
    return {
        "n": len(values),
        "p50": _percentile(values, 0.50),
        "p95": _percentile(values, 0.95),
        "max": round(max(values), 2) if values else None,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cases", default=os.path.join(ROOT, "data", "eval.json"),
                    help="unified evaluation JSON (default: data/eval.json)")
    ap.add_argument("--split", default="combined",
                    choices=["combined", "formal", "extended", "historical"],
                    help="case view to evaluate (default: combined)")
    ap.add_argument("--vectors", default=os.path.join(ROOT, "data", "generated", "vectors_bge_m3.npz"),
                    help="vectors file (default: data/generated/vectors_bge_m3.npz)")
    ap.add_argument("--model", default=DEFAULT_MODEL,
                    help="query embedding model (default: BAAI/bge-m3)")
    ap.add_argument("--rerank-model", default=DEFAULT_RERANK_MODEL,
                    help=f"cross-encoder model (default: {DEFAULT_RERANK_MODEL})")
    ap.add_argument("--candidate-top", type=int, default=20,
                    help="RRF candidates passed to the reranker (default: 20)")
    ap.add_argument("--issue-limit", type=int, default=5,
                    help="distinct issues kept in issue-locked modes (default: 5)")
    ap.add_argument("--top-k", type=int, default=5,
                    help="final records scored; values below 5 are raised to 5")
    ap.add_argument("--vector-top", type=int, default=50,
                    help="candidates per retrieval route before RRF (default: 50)")
    ap.add_argument("--rrf-k", type=int, default=60,
                    help="RRF constant (default: 60)")
    ap.add_argument("--batch-size", type=int, default=16,
                    help="cross-encoder batch size (default: 16)")
    ap.add_argument("--device", default="auto",
                    help="auto, cpu, cuda, or mps (default: auto -> cuda if available else cpu)")
    ap.add_argument("--limit", type=int, default=None,
                    help="evaluate only the first N cases (smoke test)")
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "generated", "eval_rerank_result.json"),
                    help="result JSON (default: data/generated/eval_rerank_result.json)")
    args = ap.parse_args()

    depth = max(args.top_k, 5)
    candidate_top = max(args.candidate_top, depth)
    issue_limit = max(args.issue_limit, depth)
    kb = load_kb()
    index = BM25Index(kb)
    case_doc, cases = load_cases(args.cases, args.split)
    if args.limit:
        cases = cases[:args.limit]
    print(f"KB: {len(kb)} records, case set: {case_doc.get('name', args.cases)} "
          f"[{args.split}] ({len(cases)} cases)", flush=True)
    print(f"candidate-top: {candidate_top}, issue-limit: {issue_limit}, "
          f"top-k: {depth}, rrf-k: {args.rrf_k}", flush=True)

    matrix, _ = load_vectors(args.vectors, kb, args.model)
    device = detect_device(args.device)
    from sentence_transformers import SentenceTransformer

    print(f"loading query model {args.model} on {device} ...", flush=True)
    query_model = SentenceTransformer(args.model, device=device)
    print(f"loading reranker {args.rerank_model} on {device} ...", flush=True)
    reranker = Reranker(args.rerank_model, device=device, batch_size=args.batch_size)

    instruction = DEFAULT_INSTRUCTION
    query_cache = {}
    candidate_cache = {}
    issue_cache = {}
    rerank_cache = {}
    issue_rerank_cache = {}
    rerank_latency_ms = []
    issue_rerank_latency_ms = []

    def query_vector(query):
        if query not in query_cache:
            query_cache[query] = query_model.encode(
                [instruction + query],
                normalize_embeddings=True,
                show_progress_bar=False,
                convert_to_numpy=True,
            )[0]
        return query_cache[query]

    def vector_hits(query, top):
        return top_cosine(matrix, query_vector(query), kb, top)

    def candidate_hits(query):
        """RRF candidate pool; computed once per query."""
        if query not in candidate_cache:
            bm25_hits = [(score, record)
                         for score, record, _ in index.search(query, top=args.vector_top)]
            vec_hits = vector_hits(query, args.vector_top)
            candidate_cache[query] = rrf_merge(
                bm25_hits, vec_hits, rrf_k=args.rrf_k
            )[:candidate_top]
        return candidate_cache[query]

    def issue_groups(query):
        """Issue-locked groups in RRF order, computed once per query."""
        if query not in issue_cache:
            issue_cache[query] = group_by_issue(candidate_hits(query), issue_limit)
        return issue_cache[query]

    def rank_hybrid(query):
        return candidate_hits(query)[:depth]

    def rank_rerank(query):
        """Global rerank: CE sees every RRF candidate and can change the issue set."""
        if query not in rerank_cache:
            started = time.perf_counter()
            rerank_cache[query] = reranker.rerank(query, candidate_hits(query))[:depth]
            rerank_latency_ms.append((time.perf_counter() - started) * 1000)
        return rerank_cache[query]

    def rank_issue_locked(query):
        """RRF-best record per issue; no CE."""
        return [(0.0, records[0]) for _, records in issue_groups(query)][:depth]

    def rank_issue_locked_rerank(query):
        """CE picks the best record inside each RRF-selected issue."""
        if query not in issue_rerank_cache:
            started = time.perf_counter()
            output = []
            for _, records in issue_groups(query):
                ranked = reranker.rerank(query, [(0.0, record) for record in records])
                output.append(ranked[0])
            issue_rerank_cache[query] = output[:depth]
            issue_rerank_latency_ms.append((time.perf_counter() - started) * 1000)
        return issue_rerank_cache[query]

    rank_fns = (
        ("hybrid", rank_hybrid),
        ("hybrid_rerank", rank_rerank),
        ("hybrid_issue_locked", rank_issue_locked),
        ("hybrid_issue_locked_rerank", rank_issue_locked_rerank),
    )

    results = {}
    for mode, rank_fn in rank_fns:
        rows, summary = run_eval(rank_fn, cases)
        results[mode] = {"rows": rows, "summary": summary}
        print(f"\n== {mode}: {summary['passed']}/{summary['n']} "
              f"Recall@5 {summary['recall_at_5']:.2f} MRR {summary['mrr']:.2f} ==", flush=True)
        for kind, kind_summary in summary["by_kind"].items():
            print(f"  {kind}: {kind_summary['passed']}/{kind_summary['n']}")
        if summary.get("by_category"):
            for category, category_summary in summary["by_category"].items():
                print(f"  category {category}: {category_summary['passed']}/{category_summary['n']} "
                      f"MRR {category_summary['mrr']:.2f}")
        if summary["record_n"]:
            print(f"  record-level: {summary['record_passed']}/{summary['record_n']} "
                  f"MRR {summary['record_mrr']:.2f}")
        if len(summary.get("by_split", {})) > 1:
            for split, split_summary in summary["by_split"].items():
                print(f"  split {split}: {split_summary['passed']}/{split_summary['n']} "
                      f"Recall@5 {split_summary['recall_at_5']:.2f} "
                      f"MRR {split_summary['mrr']:.2f}")
        for row in rows:
            if not row["pass"]:
                print(f"  [FAIL] ({row['kind']}) exp={row['expected']} "
                      f"q={row['query']!r} :: {row['detail']}")

    recall = _candidate_recall(cases, candidate_hits, candidate_top)
    print(f"\n-- candidate recall before rerank: issue {recall['issue_hit']}/{recall['issue_n']}"
          f" ({recall['issue_recall']}), record {recall['record_hit']}/{recall['record_n']}"
          f" ({recall['record_recall']})")

    deltas = {
        "hybrid_rerank_vs_hybrid": _delta(results["hybrid"]["rows"],
                                          results["hybrid_rerank"]["rows"]),
        "hybrid_issue_locked_vs_hybrid": _delta(results["hybrid"]["rows"],
                                                results["hybrid_issue_locked"]["rows"]),
        "hybrid_issue_locked_rerank_vs_hybrid": _delta(
            results["hybrid"]["rows"], results["hybrid_issue_locked_rerank"]["rows"]),
        "hybrid_issue_locked_rerank_vs_hybrid_issue_locked": _delta(
            results["hybrid_issue_locked"]["rows"],
            results["hybrid_issue_locked_rerank"]["rows"]),
    }
    for name, delta in deltas.items():
        print(f"-- delta {name}: issue fixed {len(delta['issue_fixed'])}, "
              f"broken {len(delta['issue_broken'])}; record fixed "
              f"{len(delta['record_fixed'])}, broken {len(delta['record_broken'])}")

    focus = {
        "qa_9284_rank": {mode: _qa_rank(results[mode]["rows"]) for mode, _ in rank_fns},
        "abstention_rerank": _abstention_focus(cases, rank_rerank),
        "abstention_issue_locked_rerank": _abstention_focus(
            cases, rank_issue_locked_rerank),
        "rerank_latency_ms": _latency_summary(rerank_latency_ms),
        "issue_locked_rerank_latency_ms": _latency_summary(issue_rerank_latency_ms),
    }
    for label, key in (("global rerank", "abstention_rerank"),
                       ("issue-locked rerank", "abstention_issue_locked_rerank")):
        abstention = focus[key]
        print(f"\n-- abstention {label}: abstain max {abstention['abstain_top1_max']}, "
              f"answerable min {abstention['answerable_top1_min']}, "
              f"separation {abstention['separation']}")
        if abstention["best_threshold"]:
            threshold = abstention["best_threshold"]
            print(f"   best threshold {threshold['threshold']}: "
                  f"balanced accuracy {threshold['balanced_accuracy']} "
                  f"(answerable {threshold['answerable_pass_rate']}, "
                  f"abstain {threshold['abstain_pass_rate']})")
    for label, key in (("global rerank", "rerank_latency_ms"),
                       ("issue-locked rerank", "issue_locked_rerank_latency_ms")):
        latency = focus[key]
        print(f"   {label} latency: p50 {latency['p50']} ms, p95 {latency['p95']} ms, "
              f"max {latency['max']} ms")

    params = {
        "model": args.model,
        "rerank_model": args.rerank_model,
        "vectors": args.vectors,
        "cases": args.cases,
        "case_name": case_doc.get("name"),
        "split": args.split,
        "candidate_top": candidate_top,
        "issue_limit": issue_limit,
        "top_k": depth,
        "vector_top": args.vector_top,
        "rrf_k": args.rrf_k,
        "batch_size": args.batch_size,
        "device": device,
        "query_instruction": instruction,
        "limit": args.limit,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    json.dump({"params": params, "modes": results, "candidate_recall": recall,
               "delta": deltas, "focus": focus},
              open(args.out, "w"), ensure_ascii=False, indent=1)
    print(f"\nwrote {args.out}", flush=True)


if __name__ == "__main__":
    main()
