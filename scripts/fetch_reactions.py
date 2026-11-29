#!/usr/bin/env python3
"""Fetch reactions (+1 etc.) for every comment in the full API corpus.

Reads the GitHub PAT from stdin (first line only; never stored, never logged).
For each comment in data/issues_raw_api.json, calls
  GET /repos/PowerShell/PowerShell/issues/comments/{comment_id}/reactions?per_page=100
and stores per-comment reaction counts in data/comment_reactions.json.

Checkpointed: progress is saved every 25 comments and on exit, so an
interrupted run resumes by skipping comment ids already present in the
output file. Rate-limit aware: on 403/429 with X-RateLimit-Remaining == 0
it sleeps until X-RateLimit-Reset (+5s buffer). A single stubborn comment
is recorded in data/reactions_skipped.json and skipped instead of killing
the run. Token is kept only in process memory.

Usage:
    python3 scripts/fetch_reactions.py < /dev/stdin   # token on stdin
    # or: echo "$TOKEN" | python3 scripts/fetch_reactions.py

Reuse: to fetch reactions for an earlier time window, point --src at that
window's raw API file and --out at a different output file.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.request
import urllib.error

REPO = "PowerShell/PowerShell"
BASE = f"https://api.github.com/repos/{REPO}/issues/comments"
TIMEOUT = 60
MAX_RETRIES = 8
CHECKPOINT_EVERY = 25


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--src", default="data/issues_raw_api.json",
                   help="raw API corpus file (default: data/issues_raw_api.json)")
    p.add_argument("--out", default="data/comment_reactions.json",
                   help="output file (default: data/comment_reactions.json)")
    p.add_argument("--skipfile", default="data/reactions_skipped.json",
                   help="skipped comment ids (default: data/reactions_skipped.json)")
    return p.parse_args()


def collect_comment_ids(src_path):
    """Return list of (comment_id:int, url:str) in corpus order."""
    with open(src_path, encoding="utf-8") as f:
        issues = json.load(f)
    out = []
    for iss in issues:
        for c in iss.get("comments", []):
            m = re.search(r"#issuecomment-(\d+)$", c.get("url", ""))
            if m:
                out.append((int(m.group(1)), c["url"]))
    return out


def load_json(path, default):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return default


def save_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def fetch_reactions(comment_id, token):
    """Return list of reaction objects for one comment id."""
    url = f"{BASE}/{comment_id}/reactions?per_page=100"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "powershell-kb-reactions-fetch",
    })
    for attempt in range(MAX_RETRIES):
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                return json.load(resp), resp.headers
        except urllib.error.HTTPError as e:
            headers = e.headers or {}
            remaining = headers.get("X-RateLimit-Remaining")
            if e.code in (403, 429) and remaining == "0":
                reset = int(headers.get("X-RateLimit-Reset", "0"))
                wait = max(reset - int(time.time()) + 5, 5)
                print(f"[rate-limit] sleeping {wait}s until reset", flush=True)
                time.sleep(wait)
                continue
            if e.code in (403, 429, 500, 502, 503) and attempt < MAX_RETRIES - 1:
                time.sleep(2 ** attempt)
                continue
            raise
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < MAX_RETRIES - 1:
                time.sleep(2 ** attempt)
                continue
            raise
    raise RuntimeError(f"exhausted retries for comment {comment_id}")


def summarize(reactions):
    counts = {}
    for r in reactions:
        c = r.get("content")
        if c:
            counts[c] = counts.get(c, 0) + 1
    return {"total": len(reactions), "counts": counts}


def main():
    args = parse_args()
    token = sys.stdin.readline().strip()
    if not token:
        print("error: no token on stdin", file=sys.stderr)
        sys.exit(2)

    comment_ids = collect_comment_ids(args.src)
    done = load_json(args.out, {})
    skipped = load_json(args.skipfile, [])
    skipped_set = set(skipped)
    total = len(comment_ids)
    print(f"comments total: {total}, already fetched: {len(done)}, "
          f"skipped: {len(skipped)}", flush=True)

    fetched_this_run = 0
    try:
        for i, (cid, url) in enumerate(comment_ids):
            key = str(cid)
            if key in done or cid in skipped_set:
                continue
            try:
                reactions, _headers = fetch_reactions(cid, token)
            except Exception as e:
                print(f"[skip] comment {cid}: {e}", flush=True)
                skipped.append(cid)
                skipped_set.add(cid)
                save_json(args.skipfile, skipped)
                continue
            done[key] = {"url": url, **summarize(reactions)}
            fetched_this_run += 1
            if fetched_this_run % CHECKPOINT_EVERY == 0:
                save_json(args.out, done)
                print(f"progress: {len(done)}/{total} fetched "
                      f"({fetched_this_run} this run)", flush=True)
            # gentle pacing to stay well under abuse limits
            time.sleep(0.05)
    finally:
        save_json(args.out, done)
        save_json(args.skipfile, skipped)

    print(f"DONE: {len(done)}/{total} comments have reactions data, "
          f"{len(skipped)} skipped", flush=True)


if __name__ == "__main__":
    main()
