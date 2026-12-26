#!/usr/bin/env python3
"""Run the combined evaluation set by default under BM25, vector search, and
their hybrid, and compare the three side by side.

This is the experiment harness for the vector-retrieval decision, not a CI
baseline -- the combined BM25 smoke check stays in scripts/eval_bm25.py
(7,880-record baseline: 131/159).

Case sets (--cases, --split):
    data/eval.json, split=combined (default, 159 cases): the product-level
        evaluation, with formal/extended/historical also reported as diagnostics.
    data/eval.json, split=formal (60 cases): the frozen acceptance
        set. Reproduces the 54/60 7,880-record baseline and the known BM25 gaps:
        QA #9284 (Export-Csv newlines) and abstain Haiku / z/OS.
    data/eval.json, split=extended (49 cases): diagnostic set -- paraphrase
        QA, exact-term controls, paraphrase design decisions, and far/near
        abstention cases. It remains a diagnostic split and must not replace
        the combined 131/159 7,880-record score.
    Any JSON with a top-level "cases" array works. Optional case fields:
        category (grouping), expected_record_id (record-level diagnostics),
        note. The pass rule stays issue-level: expected issue in top-5.

The question it answers: do BGE-M3 vectors close lexical gaps without
breaking BM25's exact-term strengths?
    - #9284: paraphrase gap, the record's wording does not match the query.
    - Abstention: BM25 returns confident-looking false positives; vectors
      give a similarity score, so this script reports top-1 cosine for
      every abstain case (by category) against the answerable distribution.
      If abstain scores sit clearly below answerable ones, a threshold
      exists and abstention becomes possible.

Modes (--mode, default all):
    bm25    BM25 only (scripts/bm25.py). Needs no model; reproduces the
            54/60 baseline. Use it to check this script agrees with
            eval_bm25.py before trusting the vector numbers.
    vector  Cosine similarity over data/generated/vectors_bge_m3.npz only.
    hybrid  BM25 top-50 + vector top-50 merged by RRF, score = sum
            1/(rrf_k + rank) with rrf_k=60 (DESIGN.md section 5.2).
            The merged ranking's top-5 is what the eval scores.

Queries are embedded with the BGE retrieval instruction
("Represent this sentence for searching relevant passages: ") -- the
model's recommended query format. Records were embedded as plain text
(see scripts/embed_bge_m3.py). Use --no-instruction to embed queries
without it, for an ablation.

Usage:
    python3 scripts/eval_vector.py [--split combined|formal|extended|historical]
        [--mode all|bm25|vector|hybrid]
        [--vectors data/generated/vectors_bge_m3.npz] [--model BAAI/bge-m3]
        [--top-k 5] [--vector-top 50] [--rrf-k 60]
        [--out data/generated/eval_vector_result.json]

    # expanded set, keep its result separate from the formal one
    python3 scripts/eval_vector.py --split extended \
        --out data/generated/eval_vector_ext_result.json

Requirements for vector/hybrid modes: torch + sentence-transformers
(see scripts/embed_bge_m3.py for install notes) and a vectors file from
that script. BM25 mode needs neither.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bm25 import BM25Index, load_kb
from eval_cases import load_cases

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DEFAULT_MODEL = "BAAI/bge-m3"
DEFAULT_INSTRUCTION = "Represent this sentence for searching relevant passages: "

# The formal eval's focus cases (DESIGN.md section 6): the one QA case BM25
# misses, and the two cases that must be refused.
FOCUS_QA = 9284
FOCUS_ABSTAIN_QUERIES = ("Haiku", "z/OS")


def rrf_merge(bm25_hits, vector_hits, rrf_k=60):
    """Merge two ranked lists of (score, record) by reciprocal rank fusion.

    Each list contributes 1/(rrf_k + rank) per record (rank 1-based); a
    record in both lists gets both terms. Returns [(rrf_score, record)]
    sorted best-first. Pure function -- unit-testable without a model.
    """
    fused = {}
    for hits in (bm25_hits, vector_hits):
        for rank, (_, record) in enumerate(hits, start=1):
            rid = record["record_id"]
            score, rec = fused.get(rid, (0.0, record))
            fused[rid] = (score + 1.0 / (rrf_k + rank), rec)
    return sorted(fused.values(), key=lambda x: -x[0])


def load_vectors(path, kb):
    """Load an .npz from embed_bge_m3.py and align its rows to the KB order.

    Returns (matrix float32 (N, D) L2-normalized, record_ids). Fails loudly
    if any KB record is missing from the file, so a stale vectors file can
    never silently score the wrong records.
    """
    try:
        import numpy as np
    except ImportError as e:
        print("ERROR: numpy is required:", e, file=sys.stderr)
        sys.exit(2)
    if not os.path.exists(path):
        print(f"ERROR: vectors file not found: {path}", file=sys.stderr)
        print("Run scripts/embed_bge_m3.py first.", file=sys.stderr)
        sys.exit(2)
    data = np.load(path, allow_pickle=False)
    stored_ids = [str(x) for x in data["record_ids"]]
    matrix = np.asarray(data["vectors"], dtype=np.float32)
    row_of = {rid: i for i, rid in enumerate(stored_ids)}
    kb_ids = [r["record_id"] for r in kb]
    missing = [rid for rid in kb_ids if rid not in row_of]
    if missing:
        print(f"ERROR: {len(missing)} KB records missing from {path} "
              f"(e.g. {missing[:3]}). Re-run embed_bge_m3.py.", file=sys.stderr)
        sys.exit(2)
    aligned = matrix[[row_of[rid] for rid in kb_ids]]
    return aligned, kb_ids


def top_cosine(matrix, qvec, records, top):
    """Top-k records by cosine similarity (vectors are L2-normalized, so
    cosine is the dot product). Pure numpy -- testable without a model."""
    import numpy as np
    scores = matrix @ qvec
    order = np.argsort(-scores)[:top]
    return [(float(scores[i]), records[i]) for i in order]


def best_abstention_threshold(answerable_scores, abstain_values):
    """Sweep cosine thresholds and pick the best balanced accuracy.

    A query answers when top1 >= t and abstains when top1 < t. Candidates are
    midpoints between observed scores, so the result is independent of the
    ordering of the input lists. Returns None when either group is empty.
    """
    if not answerable_scores or not abstain_values:
        return None
    ordered = sorted(set(answerable_scores) | set(abstain_values))
    candidates = [ordered[0] - 1e-6]
    candidates += [(a + b) / 2 for a, b in zip(ordered, ordered[1:])]
    candidates.append(ordered[-1] + 1e-6)
    best = None
    n_ans = len(answerable_scores)
    for t in candidates:
        tp = sum(1 for s in answerable_scores if s >= t) / n_ans
        tn = sum(1 for s in abstain_values if s < t) / len(abstain_values)
        acc = (sum(1 for s in answerable_scores if s >= t)
               + sum(1 for s in abstain_values if s < t)) / (
                   n_ans + len(abstain_values))
        balanced = (tp + tn) / 2
        if (best is None
                or (balanced, acc) > (best["balanced_accuracy"], best["accuracy"])):
            best = {
                "threshold": round(t, 4),
                "accuracy": round(acc, 4),
                "balanced_accuracy": round(balanced, 4),
                "answerable_pass_rate": round(tp, 4),
                "abstain_pass_rate": round(tn, 4),
            }
    return best


def _metrics(rows):
    """Aggregate pass/Recall/MRR for a group of eval rows.

    Issue-level pass is the formal rule (expected issue in top-5); record-level
    metrics are reported only when a case carries expected_record_id, which the
    extended vector set does and the frozen formal set does not.
    """
    findable = [r for r in rows if r["expected"] is not None]
    rec = [r for r in rows if r.get("expected_record_id")]
    return {
        "n": len(rows),
        "passed": sum(1 for r in rows if r["pass"]),
        "recall_at_5": (sum(1 for r in findable if r["pass"]) / len(findable)
                        if findable else 0.0),
        "mrr": (sum(1.0 / r["rank"] for r in findable if r["rank"])
                / len(findable) if findable else 0.0),
        "record_n": len(rec),
        "record_passed": sum(1 for r in rec if r["record_pass"]),
        "record_recall_at_5": (sum(1 for r in rec if r["record_pass"]) / len(rec)
                               if rec else None),
        "record_mrr": (sum(1.0 / r["record_rank"] for r in rec if r["record_rank"])
                       / len(rec) if rec else None),
    }


def run_eval(rank_fn, cases):
    """Score one retrieval function against a case list.

    rank_fn(query) -> ranked [(score, record)] best-first. Pass rules are
    identical to scripts/eval_bm25.py: the expected issue number must be
    in the top-5, and an abstain case passes only when there are no hits or
    the top hit's confidence is low. Each case is ranked once; MRR is derived
    from the stored rank so a case cannot be scored differently on the second
    call. Returns (rows, summary).
    """
    rows = []
    for c in cases:
        q, exp, kind = c["query"], c.get("expected"), c["kind"]
        exp_rec = c.get("expected_record_id")
        hits = rank_fn(q)[:5]
        nums = [r["issue_number"] for _, r in hits]
        rids = [r["record_id"] for _, r in hits]
        rank = nums.index(exp) + 1 if exp is not None and exp in nums else None
        rec_rank = (rids.index(exp_rec) + 1
                    if exp_rec and exp_rec in rids else None)
        if exp is None:
            ok = (not hits) or hits[0][1]["confidence"] == "low"
            detail = ("top hits: "
                      f"{[(r['issue_number'], r['confidence'], round(s, 3)) for s, r in hits[:3]]}")
        else:
            ok = rank is not None
            detail = f"rank={rank} top5={nums}"
            if exp_rec:
                detail += f" record_rank={rec_rank}"
        rows.append({"query": q, "expected": exp, "kind": kind,
                      "split": c.get("split"),
                     "category": c.get("category"),
                     "expected_record_id": exp_rec,
                     "pass": ok, "rank": rank,
                     "record_pass": rec_rank is not None if exp_rec else None,
                     "record_rank": rec_rank,
                     "detail": detail})

    by_kind = {}
    by_category = {}
    by_split = {}
    for r in rows:
        by_kind.setdefault(r["kind"], []).append(r)
        if r["category"]:
            by_category.setdefault(r["category"], []).append(r)
        if r["split"]:
            by_split.setdefault(r["split"], []).append(r)
    summary = _metrics(rows)
    summary["by_kind"] = {k: _metrics(rs) for k, rs in by_kind.items()}
    if by_category:
        summary["by_category"] = {k: _metrics(rs)
                                  for k, rs in by_category.items()}
    if by_split:
        summary["by_split"] = {k: _metrics(rs)
                              for k, rs in sorted(by_split.items())}
    return rows, summary


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cases", default=os.path.join(ROOT, "data", "eval.json"),
                    help="unified evaluation JSON (default: data/eval.json)")
    ap.add_argument("--split", default="combined",
                    choices=["combined", "formal", "extended", "historical"],
                    help="case view to evaluate (default: combined)")
    ap.add_argument("--mode", default="all", choices=["all", "bm25", "vector", "hybrid"],
                    help="which retrieval to evaluate (default: all)")
    ap.add_argument("--vectors", default=os.path.join(ROOT, "data", "generated", "vectors_bge_m3.npz"),
                    help="vectors file from embed_bge_m3.py (default: data/generated/vectors_bge_m3.npz)")
    ap.add_argument("--model", default=DEFAULT_MODEL,
                    help="sentence-transformers model for queries (default: BAAI/bge-m3)")
    ap.add_argument("--top-k", type=int, default=5,
                    help="candidate depth returned per path (default: 5; "
                         "pass/Recall/MRR always use top-5)")
    ap.add_argument("--vector-top", type=int, default=50,
                    help="candidates per path fed to RRF (default: 50)")
    ap.add_argument("--rrf-k", type=int, default=60,
                    help="RRF constant k (default: 60)")
    ap.add_argument("--query-instruction", default=DEFAULT_INSTRUCTION,
                    help="instruction prepended to queries (default: the BGE retrieval instruction)")
    ap.add_argument("--no-instruction", action="store_true",
                    help="embed queries without any instruction")
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "generated", "eval_vector_result.json"),
                    help="result JSON (default: data/generated/eval_vector_result.json)")
    args = ap.parse_args()

    kb = load_kb()
    index = BM25Index(kb)
    case_doc, cases = load_cases(args.cases, args.split)
    print(f"KB: {len(kb)} records, case set: {case_doc.get('name', args.cases)} "
          f"[{args.split}] ({len(cases)} cases)", flush=True)

    modes = ["bm25", "vector", "hybrid"] if args.mode == "all" else [args.mode]
    need_vectors = any(m in ("vector", "hybrid") for m in modes)

    matrix = None
    model = None
    if need_vectors:
        matrix, _ = load_vectors(args.vectors, kb)
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as e:
            print("ERROR: missing dependency:", e, file=sys.stderr)
            print("Install with:", file=sys.stderr)
            print("  TMPDIR=~/workspace/tmp pip install torch "
                  "--index-url https://download.pytorch.org/whl/cpu", file=sys.stderr)
            print("  pip install sentence-transformers==6.3.0 numpy==2.5.5", file=sys.stderr)
            sys.exit(2)
        import torch
        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"loading query model {args.model} on {device} ...", flush=True)
        model = SentenceTransformer(args.model, device=device)

    instruction = "" if args.no_instruction else args.query_instruction
    # Pass/Recall/MRR always use top-5; never return fewer than that.
    depth = max(args.top_k, 5)

    def embed_query(q):
        if model is None:
            raise RuntimeError("query model is required for vector/hybrid modes")
        return model.encode([instruction + q], normalize_embeddings=True,
                            show_progress_bar=False, convert_to_numpy=True)[0]

    # Cache one query embedding per distinct query string: a query can be
    # scored in run_eval and again in the focus/abstention analysis.
    qvec_cache = {}

    def vector_hits(q, top):
        if q not in qvec_cache:
            qvec_cache[q] = embed_query(q)
        return top_cosine(matrix, qvec_cache[q], kb, top)

    def rank_bm25(q):
        return [(s, r) for s, r, _ in index.search(q, top=depth)]

    def rank_vector(q):
        return vector_hits(q, depth)

    def rank_hybrid(q):
        bm25_hits = [(s, r) for s, r, _ in index.search(q, top=args.vector_top)]
        vec_hits = vector_hits(q, args.vector_top)
        return rrf_merge(bm25_hits, vec_hits, rrf_k=args.rrf_k)[:depth]

    rank_fns = {"bm25": rank_bm25, "vector": rank_vector, "hybrid": rank_hybrid}

    results = {}
    for mode in modes:
        rows, summary = run_eval(rank_fns[mode], cases)
        results[mode] = {"rows": rows, "summary": summary}
        print(f"\n== {mode}: {summary['passed']}/{summary['n']} "
              f"Recall@5 {summary['recall_at_5']:.2f} MRR {summary['mrr']:.2f} ==")
        for kind, s in summary["by_kind"].items():
            print(f"  {kind}: {s['passed']}/{s['n']}")
        if summary.get("by_category"):
            for cat, s in summary["by_category"].items():
                print(f"  category {cat}: {s['passed']}/{s['n']} "
                      f"Recall@5 {s['recall_at_5']:.2f} MRR {s['mrr']:.2f}")
        if summary["record_n"]:
            print(f"  record-level: {summary['record_passed']}/{summary['record_n']} "
                  f"Recall@5 {summary['record_recall_at_5']:.2f} "
                  f"MRR {summary['record_mrr']:.2f}")
        if len(summary.get("by_split", {})) > 1:
            for split, split_summary in summary["by_split"].items():
                print(f"  split {split}: {split_summary['passed']}/{split_summary['n']} "
                      f"Recall@5 {split_summary['recall_at_5']:.2f} "
                      f"MRR {split_summary['mrr']:.2f}")
        for r in rows:
            if not r["pass"]:
                print(f"  [FAIL] ({r['kind']}) exp={r['expected']} "
                      f"q={r['query']!r} :: {r['detail']}")

    # Focus: #9284 when the case set contains it (the frozen formal set does;
    # the extended vector set does not), plus the abstention cosine signal.
    focus = {}
    for mode in modes:
        rank_fn = rank_fns[mode]
        qa = next((c for c in cases
                   if c.get("expected") == FOCUS_QA and c["kind"] == "qa"), None)
        qa_rank = None
        if qa is not None:
            nums = [r["issue_number"] for _, r in rank_fn(qa["query"])[:5]]
            qa_rank = nums.index(FOCUS_QA) + 1 if FOCUS_QA in nums else None
        focus[mode] = {"qa_9284_rank": qa_rank}
        if qa is not None:
            print(f"\n-- focus {mode}: #9284 rank in top-5: {qa_rank}")
        else:
            print(f"\n-- focus {mode}: #9284 is not in this case set")
    if need_vectors:
        # Abstention signal: top-1 vector cosine for every must-refuse case
        # vs the answerable cases. A threshold exists only if the abstain
        # scores sit clearly below the answerable ones. Categories let us see
        # whether far-domain and near-domain abstains behave differently.
        answerable_scores = []
        answerable_top1 = {}
        abstain_scores = {}
        abstain_by_category = {}
        abstain_values = []
        for c in cases:
            top1 = vector_hits(c["query"], 1)
            s = top1[0][0] if top1 else 0.0
            if c.get("expected") is None:
                abstain_scores[c["query"]] = round(s, 3)
                abstain_values.append(s)
                cat = c.get("category") or "abstain"
                abstain_by_category.setdefault(cat, {})[c["query"]] = round(s, 3)
            else:
                answerable_scores.append(s)
                answerable_top1[c["query"]] = round(s, 3)
        answerable_scores.sort()
        n_ans = len(answerable_scores)
        abstain_max = max(abstain_values) if abstain_values else None
        answerable_min = answerable_scores[0] if n_ans else None
        best_threshold = best_abstention_threshold(answerable_scores, abstain_values)
        focus["abstention_cosine"] = {
            "abstain_top1": abstain_scores,
            "abstain_by_category": abstain_by_category,
            "answerable_top1": answerable_top1,
            "abstain_top1_max": round(abstain_max, 3) if abstain_max is not None else None,
            "answerable_top1_min": round(answerable_min, 3) if answerable_min is not None else None,
            "answerable_top1_p10": round(answerable_scores[n_ans // 10], 3) if n_ans else None,
            "answerable_top1_median": round(answerable_scores[n_ans // 2], 3) if n_ans else None,
            "separation": (round(answerable_min - abstain_max, 3)
                           if answerable_min is not None and abstain_max is not None
                           else None),
            "best_threshold": best_threshold,
        }
        print("\n-- abstention signal (top-1 vector cosine) --")
        for cat, items in abstain_by_category.items():
            print(f"  [{cat}]")
            for q, s in items.items():
                print(f"    abstain {q!r}: {s}")
        print(f"  answerable top-1: min {focus['abstention_cosine']['answerable_top1_min']}, "
              f"p10 {focus['abstention_cosine']['answerable_top1_p10']}, "
              f"median {focus['abstention_cosine']['answerable_top1_median']}")
        print(f"  abstain top-1 max {focus['abstention_cosine']['abstain_top1_max']}, "
              f"separation {focus['abstention_cosine']['separation']}")
        if best_threshold:
            print(f"  best threshold {best_threshold['threshold']}: "
                  f"balanced accuracy {best_threshold['balanced_accuracy']} "
                  f"(answerable {best_threshold['answerable_pass_rate']}, "
                  f"abstain {best_threshold['abstain_pass_rate']})")

    params = {"model": args.model, "vectors": args.vectors,
              "cases": args.cases, "case_name": case_doc.get("name"), "split": args.split,
              "top_k": args.top_k, "depth": depth, "vector_top": args.vector_top,
              "rrf_k": args.rrf_k,
              "query_instruction": instruction or None,
              "modes": modes}
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    json.dump({"params": params, "modes": results, "focus": focus},
              open(args.out, "w"), ensure_ascii=False, indent=1)
    print(f"\nwrote {args.out}", flush=True)


if __name__ == "__main__":
    main()
