#!/usr/bin/env python3
"""Run the formal eval (data/eval_formal.json, 60 cases) under BM25, vector
search, and their hybrid, and compare the three side by side.

This is the experiment harness for the vector-retrieval decision, not a CI
gate -- the gate stays in scripts/eval_formal.py (BM25 only, 57/60).
The question it answers: do BGE-M3 vectors fix the three known BM25 gaps
without breaking the 57 passing cases?
    - QA #9284 (Export-Csv newlines): paraphrase gap, the record's wording
      does not match the query's wording.
    - Abstain Haiku / z/OS: BM25 returns confident-looking false positives.
      Vectors cannot "fix" abstention by ranking alone; what they can give
      is a similarity score, so this script also reports the top-1 cosine
      for the two abstain cases against the answerable cases' distribution
      -- if the abstain scores sit clearly below the answerable ones, a
      threshold exists and abstention becomes possible.

Modes (--mode, default all):
    bm25    BM25 only (scripts/bm25.py). Needs no model; reproduces the
            57/60 baseline. Use it to check this script agrees with
            eval_formal.py before trusting the vector numbers.
    vector  Cosine similarity over data/vectors_bge_m3.npz only.
    hybrid  BM25 top-50 + vector top-50 merged by RRF, score = sum
            1/(rrf_k + rank) with rrf_k=60 (DESIGN.md section 5.2).
            The merged ranking's top-5 is what the eval scores.

Queries are embedded with the BGE retrieval instruction
("Represent this sentence for searching relevant passages: ") -- the
model's recommended query format. Records were embedded as plain text
(see scripts/embed_bge_m3.py). Use --no-instruction to embed queries
without it, for an ablation.

Usage:
    python3 scripts/eval_vector.py [--mode all|bm25|vector|hybrid]
        [--vectors data/vectors_bge_m3.npz] [--model BAAI/bge-m3]
        [--top-k 5] [--vector-top 50] [--rrf-k 60]
        [--out data/eval_vector_result.json]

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


def run_eval(rank_fn, cases):
    """Score one retrieval function against the formal cases.

    rank_fn(query) -> ranked [(score, record)] best-first. Pass rules are
    identical to scripts/eval_formal.py: the expected issue number must be
    in the top-5, and an abstain case passes only when there are no hits or
    the top hit's confidence is low. Returns (rows, summary).
    """
    rows = []
    for c in cases:
        q, exp, kind = c["query"], c.get("expected"), c["kind"]
        hits = rank_fn(q)[:5]
        nums = [r["issue_number"] for _, r in hits]
        if exp is None:
            ok = (not hits) or hits[0][1]["confidence"] == "low"
            detail = ("top hits: "
                      f"{[(r['issue_number'], r['confidence'], round(s, 3)) for s, r in hits[:3]]}")
        else:
            ok = exp in nums
            rank = nums.index(exp) + 1 if ok else None
            detail = f"rank={rank} top5={nums}"
        rows.append({"query": q, "expected": exp, "kind": kind,
                     "pass": ok, "detail": detail})
    n = len(rows)
    passed = sum(1 for r in rows if r["pass"])
    by_kind = {}
    for r in rows:
        by_kind.setdefault(r["kind"], []).append(r)
    findable = [r for r in rows if r["expected"] is not None]
    recall5 = (sum(1 for r in findable if r["pass"]) / len(findable)
               if findable else 0.0)
    mrr = 0.0
    for r in findable:
        hits = rank_fn(r["query"])[:5]
        nums = [x["issue_number"] for _, x in hits]
        if r["expected"] in nums:
            mrr += 1.0 / (nums.index(r["expected"]) + 1)
    mrr = mrr / len(findable) if findable else 0.0
    summary = {"n": n, "passed": passed, "recall_at_5": recall5, "mrr": mrr,
               "by_kind": {k: {"passed": sum(1 for r in rs if r["pass"]), "n": len(rs)}
                           for k, rs in by_kind.items()}}
    return rows, summary


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--mode", default="all", choices=["all", "bm25", "vector", "hybrid"],
                    help="which retrieval to evaluate (default: all)")
    ap.add_argument("--vectors", default=os.path.join(ROOT, "data", "vectors_bge_m3.npz"),
                    help="vectors file from embed_bge_m3.py (default: data/vectors_bge_m3.npz)")
    ap.add_argument("--model", default=DEFAULT_MODEL,
                    help="sentence-transformers model for queries (default: BAAI/bge-m3)")
    ap.add_argument("--top-k", type=int, default=5,
                    help="eval depth: top-k records scored (default: 5)")
    ap.add_argument("--vector-top", type=int, default=50,
                    help="candidates per path fed to RRF (default: 50)")
    ap.add_argument("--rrf-k", type=int, default=60,
                    help="RRF constant k (default: 60)")
    ap.add_argument("--query-instruction", default=DEFAULT_INSTRUCTION,
                    help="instruction prepended to queries (default: the BGE retrieval instruction)")
    ap.add_argument("--no-instruction", action="store_true",
                    help="embed queries without any instruction")
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "eval_vector_result.json"),
                    help="result JSON (default: data/eval_vector_result.json)")
    args = ap.parse_args()

    kb = load_kb()
    index = BM25Index(kb)
    cases = json.load(open(os.path.join(ROOT, "data", "eval_formal.json")))["cases"]
    print(f"KB: {len(kb)} records, cases: {len(cases)}", flush=True)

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

    def embed_query(q):
        return model.encode([instruction + q], normalize_embeddings=True,
                            show_progress_bar=False, convert_to_numpy=True)[0]

    # Cache one query embedding per distinct query string: run_eval calls
    # rank_fn twice per findable case (once for the row, once for MRR).
    qvec_cache = {}

    def vector_hits(q, top):
        if q not in qvec_cache:
            qvec_cache[q] = embed_query(q)
        return top_cosine(matrix, qvec_cache[q], kb, top)

    def rank_bm25(q):
        return [(s, r) for s, r, _ in index.search(q, top=args.top_k)]

    def rank_vector(q):
        return vector_hits(q, args.top_k)

    def rank_hybrid(q):
        bm25_hits = [(s, r) for s, r, _ in index.search(q, top=args.vector_top)]
        vec_hits = vector_hits(q, args.vector_top)
        return rrf_merge(bm25_hits, vec_hits, rrf_k=args.rrf_k)[: args.top_k]

    rank_fns = {"bm25": rank_bm25, "vector": rank_vector, "hybrid": rank_hybrid}

    results = {}
    for mode in modes:
        rows, summary = run_eval(rank_fns[mode], cases)
        results[mode] = {"rows": rows, "summary": summary}
        print(f"\n== {mode}: {summary['passed']}/{summary['n']} "
              f"Recall@5 {summary['recall_at_5']:.2f} MRR {summary['mrr']:.2f} ==")
        for kind, s in summary["by_kind"].items():
            print(f"  {kind}: {s['passed']}/{s['n']}")
        for r in rows:
            if not r["pass"]:
                print(f"  [FAIL] ({r['kind']}) exp={r['expected']} "
                      f"q={r['query']!r} :: {r['detail']}")

    # Focus: the three known BM25 gaps, per mode.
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
        print(f"\n-- focus {mode}: #9284 rank in top-5: {qa_rank}")
    if need_vectors:
        # Abstention signal: top-1 vector cosine for the two must-refuse
        # cases vs the answerable cases. A threshold exists only if the
        # abstain scores sit clearly below the answerable ones.
        answerable_scores = []
        abstain_scores = {}
        for c in cases:
            top1 = vector_hits(c["query"], 1)
            s = top1[0][0] if top1 else 0.0
            if c.get("expected") is None:
                abstain_scores[c["query"]] = round(s, 3)
            else:
                answerable_scores.append(s)
        answerable_scores.sort()
        n_ans = len(answerable_scores)
        focus["abstention_cosine"] = {
            "abstain_top1": abstain_scores,
            "answerable_top1_min": round(answerable_scores[0], 3) if n_ans else None,
            "answerable_top1_p10": round(answerable_scores[n_ans // 10], 3) if n_ans else None,
            "answerable_top1_median": round(answerable_scores[n_ans // 2], 3) if n_ans else None,
        }
        print("\n-- abstention signal (top-1 vector cosine) --")
        for q, s in abstain_scores.items():
            print(f"  abstain {q!r}: {s}")
        print(f"  answerable top-1: min {focus['abstention_cosine']['answerable_top1_min']}, "
              f"p10 {focus['abstention_cosine']['answerable_top1_p10']}, "
              f"median {focus['abstention_cosine']['answerable_top1_median']}")

    params = {"model": args.model, "vectors": args.vectors,
              "top_k": args.top_k, "vector_top": args.vector_top,
              "rrf_k": args.rrf_k,
              "query_instruction": instruction or None,
              "modes": modes}
    json.dump({"params": params, "modes": results, "focus": focus},
              open(args.out, "w"), ensure_ascii=False, indent=1)
    print(f"\nwrote {args.out}", flush=True)


if __name__ == "__main__":
    main()
