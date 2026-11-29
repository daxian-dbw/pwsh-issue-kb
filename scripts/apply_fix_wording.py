#!/usr/bin/env python3
"""Append the standard fix-verification sentence to confidence_reason for the
records whose resolved status rests on a verified merged fix PR but whose
reason does not yet state it (2026-11-28 wording-unification decision).

Standard sentence: `Fix confirmed by PR #<N> (merged <YYYY-MM-DD>).`
Appended after the existing reason. Records whose reason already states the
verification in other words are NOT touched. Confidence is NOT changed.
Backs up data/knowledge_base.json first; verifies record count and diff.
"""
import json
import shutil
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB_PATH = os.path.join(ROOT, "data", "knowledge_base.json")
BACKUP_PATH = os.path.join(ROOT, "data", "knowledge_base_pre_fix_wording.json")

# record_id -> (pr_number, merged_date). All verified from local data:
# PR merged_at + body says Fix #<issue> (see data/issues_pr_refs_api.json).
CHANGES = {
    "PS-14054-1": (25497, "2025-05-13"),
    "PS-14054-3": (25497, "2025-05-13"),
    "PS-8106-1": (20451, "2023-12-19"),
    "PS-9552-2": (21115, "2024-12-27"),
}


def main():
    kb = json.load(open(KB_PATH, encoding="utf-8"))
    by_id = {r["record_id"]: r for r in kb}
    assert len(kb) == len(by_id), "duplicate record_ids!"
    n_before = len(kb)

    if not os.path.exists(BACKUP_PATH):
        shutil.copy2(KB_PATH, BACKUP_PATH)
        print("backup written:", BACKUP_PATH)
    else:
        print("backup already exists, keeping:", BACKUP_PATH)

    for rid, (pr, date) in CHANGES.items():
        r = by_id.get(rid)
        assert r is not None, f"missing record {rid}"
        assert r["status"] == "resolved", f"{rid} is not resolved: {r['status']}"
        sentence = f"Fix confirmed by PR #{pr} (merged {date})."
        reason = r.get("confidence_reason", "") or ""
        if sentence in reason:
            print(f"{rid}: sentence already present, skipped")
            continue
        assert f"#{pr}" not in reason or "merged" not in reason.lower(), (
            f"{rid}: reason already mentions PR #{pr} with merged info, refusing to double-state"
        )
        r["confidence_reason"] = (reason.rstrip() + " " + sentence) if reason.strip() else sentence
        print(f"{rid}: appended -> {r['confidence_reason'][:200]}")

    json.dump(kb, open(KB_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    kb2 = json.load(open(KB_PATH, encoding="utf-8"))
    assert len(kb2) == n_before, "record count changed!"
    # diff check: only confidence_reason of the 4 records changed
    old = json.load(open(BACKUP_PATH, encoding="utf-8"))
    old_by_id = {r["record_id"]: r for r in old}
    changed = []
    for r in kb2:
        o = old_by_id[r["record_id"]]
        diffs = [k for k in r if r[k] != o.get(k)]
        if diffs:
            changed.append((r["record_id"], diffs))
    print("records changed:", changed)
    assert all(d == ["confidence_reason"] for _, d in changed), "unexpected field changed!"
    print("OK: only confidence_reason changed on", len(changed), "records; total", len(kb2))


if __name__ == "__main__":
    main()
