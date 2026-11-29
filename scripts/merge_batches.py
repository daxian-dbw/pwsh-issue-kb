#!/usr/bin/env python3
"""Merge all per-batch knowledge files into data/knowledge_base.json.

Usage: python3 scripts/merge_batches.py [--out data/knowledge_base.json]
Reads data/knowledge_full_batch_NN.json (all 33), concatenates records,
sorts by record_id, verifies uniqueness + 14-field schema + no empty/bot
sources, and writes the merged file. Used after any in-place batch edit
(e.g. the batches 01-11 re-audit, the reactions review) so the merged KB
stays in sync with the batch files, which are the source of truth.
"""
import argparse, glob, json, sys

FIELDS = ["record_id", "issue_number", "issue_title", "issue_url", "type",
          "summary", "detail", "status", "confidence", "confidence_reason",
          "sources", "labels", "closed_at", "timeline_fully_covered"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/knowledge_base.json")
    args = ap.parse_args()

    files = sorted(glob.glob("data/knowledge_full_batch_[0-9][0-9].json"))
    assert files, "no batch files found"
    recs = []
    for f in files:
        recs.extend(json.load(open(f)))
    ids = [r["record_id"] for r in recs]
    assert len(ids) == len(set(ids)), "duplicate record_id"
    for r in recs:
        assert all(k in r for k in FIELDS), f"missing field in {r.get('record_id')}"
        assert r["sources"], f"empty sources in {r['record_id']}"
        assert not any("[bot]" in s["author"] for s in r["sources"]), \
            f"bot source in {r['record_id']}"
    recs.sort(key=lambda r: r["record_id"])
    json.dump(recs, open(args.out, "w"), ensure_ascii=False, indent=1)
    import collections
    conf = collections.Counter(r["confidence"] for r in recs)
    types = collections.Counter(r["type"] for r in recs)
    issues = len({r["issue_number"] for r in recs})
    print(f"merged {len(files)} batches -> {len(recs)} records, {issues} issues")
    print("confidence:", dict(conf))
    print("types:", dict(types))
    print("wrote", args.out)

if __name__ == "__main__":
    main()
