#!/usr/bin/env python3
"""Primary BM25 evaluation for the full PS-KB corpus.

Uses the shared BM25 retrieval in scripts/bm25.py so results reflect what
the user actually sees in the MVP page. The combined 159-case view is the primary evaluation by default; explicit
formal/extended/historical splits remain available as diagnostics. Results are
written to data/generated/eval_bm25_result.json, which is a
local generated artifact and is not tracked by git.

Pass --fail-under N to exit non-zero when fewer than N cases pass
(CI / Dockerfile smoke-test gate; default runs without a gate).
"""
import argparse
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bm25 import BM25Index, load_kb
from eval_cases import load_cases

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ap = argparse.ArgumentParser()
ap.add_argument('--cases', default=os.path.join(ROOT, 'data', 'eval.json'),
                help='unified evaluation JSON (default: data/eval.json)')
ap.add_argument('--split', default='combined',
                choices=['combined', 'formal', 'extended', 'historical'],
                help='case view (default: combined)')
ap.add_argument('--fail-under', type=int, default=None,
                help='exit 1 if fewer than N cases pass')
ARGS = ap.parse_args()
KB = load_kb()
INDEX = BM25Index(KB)
CASE_DOC, CASES = load_cases(ARGS.cases, ARGS.split)


def search(q, top=5):
    return INDEX.search(q, top=top)


rows = []
for c in CASES:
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
    rows.append({'query': q, 'expected': exp, 'kind': kind, 'split': c.get('split'), 'pass': ok, 'detail': detail})

n = len(rows)
passed = sum(1 for r in rows if r['pass'])
by_kind = {}
by_split = {}
for r in rows:
    by_kind.setdefault(r['kind'], []).append(r)
    if r.get('split'):
        by_split.setdefault(r['split'], []).append(r)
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

print(f"cases: {n}  pass: {passed}  ({passed/n:.0%})  split: {ARGS.split}")
for kind, rs in by_kind.items():
    print(f"  {kind}: {sum(1 for r in rs if r['pass'])}/{len(rs)}")
print(f"Recall@5 (findable): {recall5:.2f}   MRR (findable): {mrr:.2f}")
if len(by_split) > 1:
    for split, split_rows in sorted(by_split.items()):
        split_pass = sum(1 for r in split_rows if r["pass"])
        print(f"  split {split}: {split_pass}/{len(split_rows)}")
print()
for r in rows:
    print(f"[{'PASS' if r['pass'] else 'FAIL'}] ({r['kind']}) exp={r['expected']} q={r['query']!r} :: {r['detail']}")

out_path = os.path.join(ROOT, 'data', 'generated', 'eval_bm25_result.json')
os.makedirs(os.path.dirname(out_path), exist_ok=True)
json.dump({'rows': rows,
           'summary': {'n': n, 'passed': passed, 'recall_at_5': recall5, 'mrr': mrr, 'split': ARGS.split,
                       'by_kind': {k: {'passed': sum(1 for r in rs if r['pass']), 'n': len(rs)}
                                   for k, rs in by_kind.items()},
                       'by_split': {k: {'passed': sum(1 for r in rs if r['pass']), 'n': len(rs)}
                                    for k, rs in by_split.items()}}},
          open(out_path, 'w'), ensure_ascii=False, indent=1)

if ARGS.fail_under is not None and passed < ARGS.fail_under:
    sys.exit(1)
