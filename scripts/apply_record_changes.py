#!/usr/bin/env python3
"""Apply explicit, reviewed field/source edits to knowledge_base.json.

This is the counterpart to prune_records.py for content corrections that keep a
record but replace its summary/detail/status/confidence or add a source. The
edit manifest is explicit JSON; no record is matched by a heuristic.

Usage:
    python3 scripts/apply_record_changes.py --changes /path/to/reviewed-edits.json

The manifest is deliberately passed by path and is not stored in data/: it is a
one-off review artifact, not persistent source data. Keep the reviewed manifest
with the review/commit that applied it, or delete it after applying.

Manifest item:
    {
      "record_id": "PS-26061-1",
      "issue_number": 26061,
      "set": {"type": "...", "status": "...", "confidence": "...",
              "summary": "...", "detail": "...", "confidence_reason": "..."},
      "sources_add": [
        {"author": "...", "author_association": "...",
         "is_maintainer": false, "url": "https://..."}
      ]
    }

The script validates the 14-field schema, source limits/non-bot rules, writes a
backup, and atomically replaces the KB. Re-running an already-applied manifest
is a no-op. record_id/issue_number/issue_title/issue_url/labels/closed_at/
timeline_fully_covered are protected.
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
EDITABLE = {"type", "status", "confidence", "confidence_reason", "summary", "detail"}
SOURCE_KEYS = {"author", "author_association", "is_maintainer", "url"}


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(1)


def validate_sources(sources, record_id):
    if not sources:
        fail(f"{record_id}: empty sources")
    if len(sources) > 6:
        fail(f"{record_id}: more than 6 sources")
    for source in sources:
        if set(source) != SOURCE_KEYS:
            fail(f"{record_id}: source keys must be {sorted(SOURCE_KEYS)}")
        if not source["author"] or not source["url"]:
            fail(f"{record_id}: source missing author/url")
        if "[bot]" in source["author"]:
            fail(f"{record_id}: bot source")


def validate(records, where):
    ids = [record.get("record_id") for record in records]
    if len(ids) != len(set(ids)):
        fail(f"duplicate record_id in {where}")
    for record in records:
        record_id = record.get("record_id", "?")
        if set(record) != FIELDS:
            fail(f"{record_id}: field set != 14-field schema")
        if not record["summary"] or not record["detail"]:
            fail(f"{record_id}: empty summary/detail")
        validate_sources(record["sources"], record_id)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--changes", required=True, help="reviewed edit manifest JSON")
    ap.add_argument("--kb", default="data/knowledge_base.json")
    ap.add_argument("--backup", default="data/generated/knowledge_base_pre_edit.json")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    with open(args.kb, encoding="utf-8") as f:
        base = json.load(f)
    validate(base, args.kb)
    changes = json.load(open(args.changes, encoding="utf-8"))
    if not isinstance(changes, list):
        fail("manifest must be a JSON array")

    by_id = {record["record_id"]: record for record in base}
    changed, skipped = [], []
    for item in changes:
        record_id = item.get("record_id")
        if record_id not in by_id:
            fail(f"{record_id}: not in KB")
        record = by_id[record_id]
        if record["issue_number"] != item.get("issue_number"):
            fail(f"{record_id}: issue_number mismatch")
        updates = item.get("set", {})
        unknown = set(updates) - EDITABLE
        if unknown:
            fail(f"{record_id}: non-editable/unknown fields {sorted(unknown)}")
        sources_add = item.get("sources_add", [])
        if not isinstance(sources_add, list):
            fail(f"{record_id}: sources_add must be a list")

        before = json.dumps(record, ensure_ascii=False, sort_keys=True)
        for key, value in updates.items():
            record[key] = value

        existing_urls = {source["url"] for source in record["sources"]}
        for source in sources_add:
            if set(source) != SOURCE_KEYS:
                fail(f"{record_id}: source_add keys must be {sorted(SOURCE_KEYS)}")
            if not source["author"] or not source["url"]:
                fail(f"{record_id}: source_add missing author/url")
            if "[bot]" in source["author"]:
                fail(f"{record_id}: bot source")
            if source["url"] in existing_urls:
                continue
            record["sources"].append(dict(source))
            existing_urls.add(source["url"])

        validate_sources(record["sources"], record_id)
        after = json.dumps(record, ensure_ascii=False, sort_keys=True)
        (changed if after != before else skipped).append(record_id)

    validate(base, args.kb)
    if not changed:
        print(f"no changes ({len(skipped)} already applied)")
        return
    print(f"changed: {changed}")
    if skipped:
        print(f"already applied/skipped: {skipped}")
    if args.dry_run:
        print("dry run: no files written")
        return

    os.makedirs(os.path.dirname(os.path.abspath(args.backup)), exist_ok=True)
    with open(args.backup, "w", encoding="utf-8") as f:
        json.dump(base, f, ensure_ascii=False, indent=1)
    print(f"backup: {args.backup}")

    tmp = args.kb + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(base, f, ensure_ascii=False, indent=1)
    os.replace(tmp, args.kb)
    print(f"wrote {args.kb}")


if __name__ == "__main__":
    main()
