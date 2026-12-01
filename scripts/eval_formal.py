#!/usr/bin/env python3
"""Formal evaluation for the PS-KB full corpus (1,627 issues, 2,046 records).

Uses the shared BM25 retrieval in scripts/bm25.py so results reflect what
the user actually sees in the MVP page. Test cases come from
data/eval_formal.json (60 cases: duplicate 25, QA 22, decision 11,
abstain 2). The sample eval (scripts/eval_sample.py, 20 cases) is retired
(retired; its PWD case was folded in here with the corrected expectation
26921, and its #21074 case was dropped as an unanswerable version question).
Results are written to data/generated/eval_formal_result.json, which is a
local generated artifact and is not tracked by git.

Pass --fail-under N to exit non-zero when fewer than N cases pass
(CI / Dockerfile smoke-test gate; default runs without a gate).
"""
import argparse
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bm25 import BM25Index, load_kb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = load_kb()
INDEX = BM25Index(KB)
FORMAL = json.load(open(os.path.join(ROOT, 'data', 'eval_formal.json')))

ap = argparse.ArgumentParser()
ap.add_argument('--fail-under', type=int, default=None,
                help='exit 1 if fewer than N cases pass')
ARGS = ap.parse_args()


def search(q, top=5):
    return INDEX.search(q, top=top)


rows = []
for c in FORMAL['cases']:
    q, exp, kind = c['query'], c.get('expected'), c['kind']
    hits = search(q)
    nums = [r['issue_number'] for _, r, _ in hits]
    if exp is None:
        ok = (not hits) or hits[0][1]['confidence'] == 'low'
        detail = f"top hits: {[(r['issue_number'], r['confidence'], round(s, 1)) for s, r, _ in hits[:3]]}"
    else:
        ok = exp in nums
        rank = nums.index(exp) + 1 if ok else None
        detail = f"rank={rank} top5={nums}"
    rows.append({'query': q, 'expected': exp, 'kind': kind, 'pass': ok, 'detail': detail})

n = len(rows)
passed = sum(1 for r in rows if r['pass'])
by_kind = {}
for r in rows:
    by_kind.setdefault(r['kind'], []).append(r)
rr = []
for r in rows:
    if r['expected'] is None:
        continue
    hits = search(r['query'])
    nums = [x['issue_number'] for _, x, _ in hits]
    rr.append(1.0 / (nums.index(r['expected']) + 1) if r['expected'] in nums else 0.0)
mrr = sum(rr) / len(rr) if rr else 0.0
findable = [r for r in rows if r['expected'] is not None]
recall5 = sum(1 for r in findable if r['pass']) / len(findable) if findable else 0.0

print(f"cases: {n}  pass: {passed}  ({passed/n:.0%})")
for kind, rs in by_kind.items():
    print(f"  {kind}: {sum(1 for r in rs if r['pass'])}/{len(rs)}")
print(f"Recall@5 (findable): {recall5:.2f}   MRR (findable): {mrr:.2f}")
print()
for r in rows:
    print(f"[{'PASS' if r['pass'] else 'FAIL'}] ({r['kind']}) exp={r['expected']} q={r['query']!r} :: {r['detail']}")

out_path = os.path.join(ROOT, 'data', 'generated', 'eval_formal_result.json')
os.makedirs(os.path.dirname(out_path), exist_ok=True)
json.dump({'rows': rows,
           'summary': {'n': n, 'passed': passed, 'recall_at_5': recall5, 'mrr': mrr,
                       'by_kind': {k: {'passed': sum(1 for r in rs if r['pass']), 'n': len(rs)}
                                   for k, rs in by_kind.items()}}},
          open(out_path, 'w'), ensure_ascii=False, indent=1)

if ARGS.fail_under is not None and passed < ARGS.fail_under:
    sys.exit(1)
