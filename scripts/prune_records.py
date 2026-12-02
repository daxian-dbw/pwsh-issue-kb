#!/usr/bin/env python3
"""Remove records from knowledge_base.json using an explicit, reviewable list.

This is the safe path for content cleanup. It never edits records in place:
the caller names the exact record_ids, the script validates the KB schema and
writes a backup before the atomic replace. Removed records remain in git
history, so the decision is auditable.

Usage:
    python3 scripts/prune_records.py \
        --remove PS-23197-2 PS-23197-3 PS-23197-4 \
        --reason "PowerShell 7.4 is EOL; these install workarounds are obsolete"

    python3 scripts/prune_records.py --dry-run ...   # inspect only

The backup defaults to data/generated/knowledge_base_pre_prune.json (a local,
ignored artifact). Re-running with already-absent ids is a no-op.
"""
import argparse
import json
import os
import sys

FIELDS = {
    "record_id", "issue_number", "issue_title", "issue_url", "type",
    "summary", "detail", "status", "confidence", "confidence_reason",
    "sources", "labels", "closed_at", "timeline_fully_covered",
}


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(1)


def validate(records, where):
    """Check the invariants that make the KB safe to write."""
    ids = [record.get("record_id") for record in records]
    if len(ids) != len(set(ids)):
        fail(f"duplicate record_id in {where}")
    for record in records:
        record_id = record.get("record_id", "?")
        if set(record) != FIELDS:
            fail(f"{record_id}: field set != 14-field schema")
        if not record["summary"] or not record["detail"]:
            fail(f"{record_id}: empty summary/detail")
        if not record["sources"]:
            fail(f"{record_id}: empty sources")
        if any("[bot]" in source.get("author", "") for source in record["sources"]):
            fail(f"{record_id}: bot source")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--remove", nargs="+", required=True,
                    help="record_ids to remove")
    ap.add_argument("--reason", required=True,
                    help="one-line rationale recorded in the cleanup log/commit")
    ap.add_argument("--kb", default="data/knowledge_base.json")
    ap.add_argument("--backup", default="data/generated/knowledge_base_pre_prune.json",
                    help="backup path (default: data/generated/knowledge_base_pre_prune.json)")
    ap.add_argument("--dry-run", action="store_true",
                    help="validate and report without writing anything")
    args = ap.parse_args()

    with open(args.kb, encoding="utf-8") as f:
        base = json.load(f)
    validate(base, args.kb)
    before_count = len(base)
    before_issues = len({record["issue_number"] for record in base})
    by_id = {record["record_id"]: record for record in base}

    removed, missing = [], []
    seen = set()
    for record_id in args.remove:
        if record_id in seen:
            continue
        seen.add(record_id)
        if record_id not in by_id:
            missing.append(record_id)
            continue
        removed.append(by_id[record_id])

    print(f"reason: {args.reason}")
    print(f"KB before: {before_count} records / {before_issues} issues")
    print(f"remove ({len(removed)}/{len(args.remove)} requested): "
          f"{[record['record_id'] for record in removed]}")
    if missing:
        print(f"already absent (idempotent skip): {missing}")

    if not removed:
        print("nothing to remove; no files written")
        return

    remaining = [record for record in base if record["record_id"] not in seen]
    validate(remaining, f"{args.kb} after removal")
    remaining_issues = len({record["issue_number"] for record in remaining})
    print(f"KB after: {len(remaining)} records / {remaining_issues} issues")

    if args.dry_run:
        print("dry run: no files written")
        return

    backup_dir = os.path.dirname(os.path.abspath(args.backup))
    os.makedirs(backup_dir, exist_ok=True)
    with open(args.backup, "w", encoding="utf-8") as f:
        json.dump(base, f, ensure_ascii=False, indent=1)
    print(f"backup: {args.backup}")

    tmp = args.kb + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(remaining, f, ensure_ascii=False, indent=1)
    os.replace(tmp, args.kb)
    print(f"wrote {args.kb}")


if __name__ == "__main__":
    main()
