#!/usr/bin/env python3
"""Merge per-batch knowledge files into data/knowledge_base.json, incrementally.

The knowledge base itself is the source of truth. Batch files are transient
extraction output: they feed new records in, but they never overwrite or
delete what is already in the KB, because the KB carries post-merge
corrections (audits, confidence reviews, timeline/PR verification, wording
unification) that the batch files do not have. Batch files are not kept in
the repo -- the 33 original ones were removed 2026-11-29 and remain only in
git history -- so a new window's batch files must be passed explicitly.

Usage:
  python3 scripts/merge_batches.py [BATCH ...]
      [--out data/knowledge_base.json]
      [--update PS-1234-1 ...] [--update-from FILE] [--dry-run]

- With no BATCH arguments, the default glob
  data/knowledge_full_batch_[0-9][0-9].json is used; it matches nothing in a
  clean checkout, so pass the new batch files explicitly.
- For each record in the batch files:
    * record_id not in the KB -> inserted.
    * record_id in the KB with identical content -> skipped (no-op).
    * record_id in the KB with different content -> the KB version is KEPT
      and the conflict is reported; the batch version does NOT overwrite it,
      unless the record_id was explicitly passed via --update / --update-from.
      That is the deliberate path for a re-extraction or an in-place batch
      edit that should take effect; there is no bulk overwrite.
- The merged KB is validated (unique record_ids, 14-field schema, non-empty
  sources, no bot sources) and written atomically (temp file + os.replace),
  sorted by record_id.
- --dry-run prints the report without writing anything.
- If the --out file does not exist yet (first build), the base is empty and
  the merge is a plain concatenation.
- If knowledge_base.json is lost, recover it from git
  (`git checkout -- data/knowledge_base.json`); the batch files are no longer
  in the repo, so rebuilding the KB from batches is not available. A bad
  merge can likewise be reverted with `git checkout -- data/knowledge_base.json`.
"""
import argparse, collections, glob, json, os, sys

FIELDS = ["record_id", "issue_number", "issue_title", "issue_url", "type",
          "summary", "detail", "status", "confidence", "confidence_reason",
          "sources", "labels", "closed_at", "timeline_fully_covered"]


def fail(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def validate(records, where):
    ids = [r.get("record_id") for r in records]
    if len(ids) != len(set(ids)):
        seen = set()
        dupes = sorted({i for i in ids if i in seen or seen.add(i)})
        fail(f"duplicate record_id in {where}: {dupes}")
    for r in records:
        rid = r.get("record_id", "?")
        missing = [k for k in FIELDS if k not in r]
        if missing:
            fail(f"missing field(s) {missing} in {rid} ({where})")
        if not r["sources"]:
            fail(f"empty sources in {rid} ({where})")
        if any("[bot]" in s.get("author", "") for s in r["sources"]):
            fail(f"bot source in {rid} ({where})")


def load_update_ids(paths, ids):
    out = set(ids or [])
    for p in paths or []:
        if not os.path.exists(p):
            fail(f"--update-from file not found: {p}")
        with open(p) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    out.add(line)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("batches", nargs="*", help="batch files to merge; "
                    "default: all data/knowledge_full_batch_[0-9][0-9].json")
    ap.add_argument("--out", default="data/knowledge_base.json")
    ap.add_argument("--update", nargs="*", default=[],
                    help="record_ids whose batch version should overwrite "
                    "the KB version (deliberate re-extraction / in-place "
                    "batch edit); all other conflicts keep the KB version")
    ap.add_argument("--update-from", action="append", default=[],
                    help="file with one record_id per line, same as --update")
    ap.add_argument("--dry-run", action="store_true",
                    help="print the report without writing")
    args = ap.parse_args()

    # Base: the existing KB (empty on first build).
    if os.path.exists(args.out):
        with open(args.out) as f:
            base = json.load(f)
    else:
        base = []
    validate(base, f"existing {args.out}")
    base_by_id = {r["record_id"]: r for r in base}

    # Inputs: explicit batch files, or all of them.
    files = args.batches or sorted(
        glob.glob("data/knowledge_full_batch_[0-9][0-9].json"))
    if not files:
        fail("no batch files found -- pass the new batch files explicitly, "
             "e.g. python3 scripts/merge_batches.py "
             "data/knowledge_full_batch_34.json")
    for f in files:
        if not os.path.exists(f):
            fail(f"batch file not found: {f}")
    incoming = []
    for f in files:
        with open(f) as fh:
            incoming.extend(json.load(fh))
    validate(incoming, "batch files")

    # A record_id must not appear twice in the inputs with different content.
    by_id_in = {}
    for r in incoming:
        prev = by_id_in.get(r["record_id"])
        if prev is not None and prev != r:
            fail(f"record {r['record_id']} differs between batch files")
        by_id_in[r["record_id"]] = r

    update_ids = load_update_ids(args.update_from, args.update)
    unknown_update = sorted(i for i in update_ids if i not in by_id_in)
    if unknown_update:
        print(f"warning: --update ids not in batch files, ignored: "
              f"{unknown_update}")

    inserted, updated, skipped, conflicts = [], [], [], []
    for r in incoming:
        rid = r["record_id"]
        cur = base_by_id.get(rid)
        if cur is None:
            base_by_id[rid] = r
            inserted.append(rid)
        elif cur == r:
            skipped.append(rid)
        elif rid in update_ids:
            base_by_id[rid] = r
            updated.append(rid)
        else:
            conflicts.append(rid)

    merged = sorted(base_by_id.values(), key=lambda r: r["record_id"])
    validate(merged, "merged result")
    kb_only = sorted(set(base_by_id) - set(by_id_in))

    conf = collections.Counter(r["confidence"] for r in merged)
    types = collections.Counter(r["type"] for r in merged)
    issues = len({r["issue_number"] for r in merged})
    print(f"base: {len(base)} records from {args.out}")
    print(f"batches: {len(files)} files, {len(incoming)} records")
    print(f"inserted: {len(inserted)}"
          + (f" {inserted}" if inserted and len(inserted) <= 20 else ""))
    print(f"updated (--update): {len(updated)}"
          + (f" {updated}" if updated else ""))
    print(f"identical, skipped: {len(skipped)}")
    print(f"conflicts kept (KB version wins): {len(conflicts)}"
          + (f" {conflicts}" if conflicts and len(conflicts) <= 20 else ""))
    print(f"KB-only records preserved (not in any batch file): {len(kb_only)}")
    print(f"total: {len(merged)} records, {issues} issues")
    print("confidence:", dict(conf))
    print("types:", dict(types))

    if args.dry_run:
        print("dry run: nothing written")
        return
    tmp = args.out + ".tmp"
    with open(tmp, "w") as f:
        json.dump(merged, f, ensure_ascii=False, indent=1)
    os.replace(tmp, args.out)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
