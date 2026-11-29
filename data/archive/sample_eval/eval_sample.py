#!/usr/bin/env python3
"""Sample-scale evaluation for the PS-KB MVP (150-issue sample, 346 records).

Uses the shared BM25 retrieval in scripts/bm25.py so results reflect what
the user actually sees in the MVP page. Test cases are paraphrases / real
questions, each with an expected issue number, or expected=None meaning "no
record should exist" (the correct behaviour is to return nothing, or only
low-confidence hits). This is a SAMPLE eval (n=20), not the 50-100 case
formal eval in DESIGN.md, which runs after the full 1,627-issue corpus is
extracted.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bm25 import BM25Index, load_kb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = load_kb()
INDEX = BM25Index(KB)


def search(q, top=5):
    return INDEX.search(q, top=top)

# (query, expected_issue_number_or_None, kind)
TESTS = [
    # duplicate-style queries
    ("PowerShell 7.5 crashes on startup, seems related to PSReadLine", 24435, "duplicate"),
    ("Export-Csv loses milliseconds datetime precision", 19536, "duplicate"),
    ("Directory enumeration fails converting DWORD to Int32", 9552, "duplicate"),
    ("PSObject AsPSObject returns the same object reference instead of a copy", 21308, "duplicate"),
    ("Content-Disposition filename star non-ASCII characters Invoke-WebRequest", 19456, "duplicate"),
    ("PowerShell uses lots of memory looks like a memory leak GC Gen 2", 20892, "duplicate"),
    ("Select-Object Unique wildcard PSCustomObject collapse to one", 17953, "duplicate"),
    ("Web cmdlet response body saved to a variable", 23879, "duplicate"),
    # no-record cases: correct behaviour is no hit or only low-confidence hits
    ("Ctrl Z suspend current process like bash", None, "abstain"),
    ("Set-Location PWD not passed to child processes on Linux", None, "abstain"),
    ("Add-AppxPackage native support without Windows PowerShell compatibility mode", None, "abstain"),
    # QA questions
    ("Why does Export-Csv drop milliseconds?", 19536, "qa"),
    ("How to work around Sort-Object Unique wildcard issue?", 17953, "qa"),
    ("What causes PowerShell 7.5 preview startup crash?", 24435, "qa"),
    ("Why was the fix for issue 17856 reverted?", 17836, "qa"),
    ("Why is the fix for 21074 not in PowerShell 7.5?", 21074, "qa"),
    # design-decision questions
    ("Why don't web cmdlets store payload in a variable?", 23879, "decision"),
    ("Why was the Engine working group decision on 17856 wontfix?", 17836, "decision"),
    ("Why does Get-ItemProperty report a non-terminating error for invalid registry values?", 9552, "decision"),
    ("Why is Export-Csv millisecond precision a known limitation?", 19536, "decision"),
]

rows = []
for q, exp, kind in TESTS:
    hits = search(q)
    nums = [r['issue_number'] for _, r, _ in hits]
    if exp is None:
        # abstain: pass if no hits, or top hit is low confidence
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
# MRR over findable cases
rr = []
for r in rows:
    if r['expected'] is None:
        continue
    hits = search(r['query'])
    nums = [x['issue_number'] for _, x, _ in hits]
    rr.append(1.0 / (nums.index(r['expected']) + 1) if r['expected'] in nums else 0.0)
mrr = sum(rr) / len(rr) if rr else 0.0
recall5 = sum(1 for r in rows if r['expected'] is not None and r['pass']) / sum(1 for r in rows if r['expected'] is not None)

print(f"cases: {n}  pass: {passed}  ({passed/n:.0%})")
for kind, rs in by_kind.items():
    print(f"  {kind}: {sum(1 for r in rs if r['pass'])}/{len(rs)}")
print(f"Recall@5 (findable): {recall5:.2f}   MRR (findable): {mrr:.2f}")
print()
for r in rows:
    print(f"[{'PASS' if r['pass'] else 'FAIL'}] ({r['kind']}) exp={r['expected']} q={r['query']!r} :: {r['detail']}")

json.dump({'rows': rows, 'summary': {'n': n, 'passed': passed,
          'recall_at_5': recall5, 'mrr': mrr}},
          open(os.path.join(ROOT, 'data', 'eval_sample.json'), 'w'), ensure_ascii=False, indent=1)
