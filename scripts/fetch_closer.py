#!/usr/bin/env python3
"""Find the pull request that closed each given issue, in batch.

WHAT THIS ANSWERS
    GitHub's web page shows a line like "daxian-dbw closed this in #26291",
    but the REST API timeline does NOT carry that link: all 1,814 closed
    events in our corpus have empty commit fields. The link lives only in
    GraphQL, on the ClosedEvent.closer field ("the object which triggered
    the creation of this event" -- a PullRequest, a Commit, or nothing).
    This script asks GraphQL for the closer of every issue you list, and
    saves the answer as JSON.

WHEN TO USE IT
    Only on demand, when a verification question needs it. It is NOT a
    bulk-fetch step and it is NOT part of building the knowledge base.
    The project rule (docs/DESIGN.md, Appendix C.3) says:
      - An issue labelled Resolution-Fixed: check the fix ONLY when the
        comments in the thread cannot confirm that it merged.
      - Any other issue: check ONLY when the comments mention a fix but
        it is unclear whether it merged.
      - If the comments never mention a fix, do not check at all.
    So a normal run lists a handful of issue numbers, never the whole
    corpus. If you need closers for many issues at once, that is a sign
    the trigger rule above is being stretched -- re-read it first.

WHICH CLOSE COUNTS
    An issue can be closed more than once (for example #14054 was first
    closed by the stale bot, then reopened, then closed again by a
    maintainer with a real fix PR). Only the LAST close event matters:
    an earlier close was undone by the reopen. The output therefore
    keeps every close event AND highlights the last one separately
    ("last_close", "last_closer_pr", "last_closer_merged_at").

    A close with closer = null means "closed with no PR attached"
    (typical for the stale bot). That is a real answer, not an error.

A RELIABILITY GOTCHA (FOUND 2026-11-28, FIXED IN THIS SCRIPT)
    GitHub silently drops timeline nodes when one GraphQL request asks
    for many issues at once. Observed: a 20-issue batch returned only
    22 of 29 nodes for #19742, 4 of 9 for #20222, 11 of 14 for #20648
    -- and the dropped nodes included the issues' ONLY ClosedEvent,
    even though the close is the newest timeline node. The same three
    issues re-fetched in a 3-issue batch came back complete. The cause
    on GitHub's side is unknown (not a plain node-count cap: the batch
    returned 477 nodes in total), so this script does NOT trust a
    batch answer: it asks for timelineItems.totalCount, compares it
    with the number of nodes actually returned, and re-fetches every
    incomplete issue on its own. An issue whose single re-fetch still
    comes back short is reported with "timeline_complete": false and
    a loud warning -- never silently accepted. A timeline with more
    than 100 nodes is fine by design: only the last 100 are asked for,
    and the last close lives in that window.

TOKEN
    Reads a GitHub PAT from stdin, first line only. The token is kept
    only in memory for this run and is NEVER written to disk, logs, or
    any output file. A read-only token is enough: this script only reads.

USAGE
    echo <PAT> | python3 scripts/fetch_closer.py --numbers 26277,27969,14054
    echo <PAT> | python3 scripts/fetch_closer.py --issues numbers.json
    echo <PAT> | python3 scripts/fetch_closer.py --numbers 26277 \\
        --out data/issues_closer_api.json

    --issues takes a JSON file holding a list of issue numbers, e.g. [26277].
    --numbers takes the same list on the command line, comma-separated.
    Give exactly one of the two. --out defaults to
    data/issues_closer_api.json. Re-running skips numbers already in the
    output file (resume); use --force to re-fetch them.

OUTPUT (data/issues_closer_api.json)
    A JSON object keyed by issue number (as a string). Each value looks
    like this:
      {
        "number": 26277,
        "state": "CLOSED",
        "timeline_complete": true,
        "timeline_total_count": 42,
        "closes": [
          {"closed_by": "daxian-dbw", "closed_at": "2025-10-23T23:19:56Z",
           "closer_kind": "PullRequest", "closer_number": 26291,
           "closer_title": "Fix ...", "closer_state": "MERGED",
           "merged_at": "2025-10-23T23:19:55Z", "closer_commit": null}
        ],
        "last_close": { ... same shape as one entry of "closes" ... },
        "last_closer_pr": 26291,
        "last_closer_merged_at": "2025-10-23T23:19:55Z"
      }
    "timeline_complete" is false only when GitHub returned fewer
    timeline nodes than totalCount even after a solo re-fetch -- see
    the RELIABILITY GOTCHA below. Never trust such a record's closer
    without checking it by hand.
    "closer_kind" is "PullRequest", "Commit", or null (closed with no
    linked object). "merged_at" is set only for a merged PR.

HOW IT WAS VERIFIED
    The query below is the same one scripts/test_closer.py used on
    2026-11-28 for #26277 -> PR #26291 (merged 2025-10-23),
    #27969 -> PR #28141 (merged 2026-10-09) and #14054 -> PR #25497
    (merged 2025-05-13, on the LAST close). Re-running this script on
    those three numbers must reproduce those three answers.
"""
import argparse
import json
import os
import sys
import time
import urllib.request
import urllib.error

# The repo this project covers. Both scripts and docs assume it.
REPO_OWNER = "PowerShell"
REPO_NAME = "PowerShell"

# Where the results go unless --out says otherwise.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_OUT = os.path.join(ROOT, "data", "issues_closer_api.json")

# How many issues to ask about in a single GraphQL request. Each issue
# costs one aliased sub-query; 5 keeps the request small and the
# answer easy to read if something goes wrong. Larger batches were
# observed to silently drop timeline nodes (see the docstring's
# RELIABILITY GOTCHA), so keep this small; the completeness check
# below is the real safety net, this is just the first layer.
BATCH_SIZE = 5

# How many timeline nodes to ask for per issue. We ask for the LAST 100
# (not the first 100) on purpose: close events sit at the END of a
# timeline, so the last 100 nodes always include the final close, even
# for an issue with hundreds of comments. The first 100 could miss it.
TIMELINE_LAST = 100

GRAPHQL_URL = "https://api.github.com/graphql"


def build_query(numbers):
    """Build one GraphQL query asking for the close events of `numbers`.

    GraphQL lets us ask for many issues in one request by giving each
    one an alias (i0, i1, ...). The answer comes back under those same
    aliases, so we can match every answer to its issue number.
    """
    fields = []
    for pos, number in enumerate(numbers):
        fields.append(f"""
    i{pos}: issue(number: {number}) {{
      number state
      timelineItems(last: {TIMELINE_LAST}) {{
        totalCount
        nodes {{
          __typename
          ... on ClosedEvent {{
            actor {{ login }}
            createdAt
            closer {{
              __typename
              ... on PullRequest {{ number title state mergedAt }}
              ... on Commit {{ oid messageHeadline }}
            }}
          }}
        }}
      }}
    }}""")
    return ("query {\n"
            f'  repository(owner: "{REPO_OWNER}", name: "{REPO_NAME}") {{'
            + "".join(fields) +
            "\n  }\n}\n")


def graphql_post(query, token, tries=5):
    """Send one GraphQL request, with retries.

    Rate limits (HTTP 403/429) are the only errors worth waiting out:
    GitHub tells us when the limit resets (X-RateLimit-Reset header),
    so we sleep until then plus a few seconds of margin. Anything else
    that fails after all retries is raised to the caller.
    """
    body = json.dumps({"query": query}).encode()
    for attempt in range(1, tries + 1):
        req = urllib.request.Request(
            GRAPHQL_URL, data=body,
            headers={"Authorization": f"Bearer {token}",
                     "Content-Type": "application/json"},
            method="POST")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                reset = e.headers.get("X-RateLimit-Reset")
                wait = 60
                if reset:
                    wait = max(int(reset) - int(time.time()) + 5, 10)
                print(f"  [rate-limit] HTTP {e.code}, sleeping {wait}s ...",
                      flush=True)
                time.sleep(wait)
                continue
            raise
        except Exception as e:  # network hiccup / read timeout
            if attempt == tries:
                raise
            print(f"  [retry {attempt}/{tries}] GraphQL -> {e}", flush=True)
            time.sleep(2 ** attempt)
    raise RuntimeError("GraphQL request failed after retries")


def parse_close_event(node):
    """Turn one raw ClosedEvent node into a plain, readable dict.

    `closer` can be three things:
      - a PullRequest: the PR that closed the issue (the usual case);
      - a Commit: the issue was closed by a direct commit;
      - null: closed with nothing attached (stale bot, manual close).
    We keep all three shapes so "no PR" stays visible as an answer
    instead of looking like missing data.
    """
    closer = node.get("closer") or {}
    kind = closer.get("__typename")  # "PullRequest", "Commit", or None
    return {
        "closed_by": (node.get("actor") or {}).get("login"),
        "closed_at": node.get("createdAt"),
        "closer_kind": kind,
        "closer_number": closer.get("number") if kind == "PullRequest" else None,
        "closer_title": closer.get("title") if kind == "PullRequest" else None,
        "closer_state": closer.get("state") if kind == "PullRequest" else None,
        "merged_at": closer.get("mergedAt") if kind == "PullRequest" else None,
        # For a Commit closer, keep the commit id and message headline.
        "closer_commit": closer.get("oid") if kind == "Commit" else None,
    }


def parse_issue_result(issue):
    """Turn one issue's GraphQL answer into the output record.

    Keeps every close event in order, then pulls out the LAST one,
    because only the last close counts (see "WHICH CLOSE COUNTS" above).

    Also reports whether the timeline answer is complete. GitHub can
    silently return fewer nodes than the timeline holds (see the
    docstring's RELIABILITY GOTCHA), so we compare the nodes we got
    against totalCount. A timeline longer than TIMELINE_LAST is
    complete by design when we got exactly TIMELINE_LAST nodes --
    only the last window was asked for, and the last close lives in
    it. Anything short of that is incomplete and must be re-fetched,
    never trusted.
    """
    timeline = issue.get("timelineItems") or {}
    nodes = timeline.get("nodes") or []
    total = timeline.get("totalCount")
    expected = min(total, TIMELINE_LAST) if isinstance(total, int) else None
    complete = expected is None or len(nodes) >= expected
    closes = []
    for node in nodes:
        if node.get("__typename") == "ClosedEvent":
            closes.append(parse_close_event(node))
    last = closes[-1] if closes else None
    return {
        "number": issue.get("number"),
        "state": issue.get("state"),
        "timeline_complete": complete,
        "timeline_total_count": total,
        "closes": closes,
        "last_close": last,
        # Shortcuts for the two questions this script is usually run to
        # answer: "which PR closed it?" and "when did that PR merge?"
        "last_closer_pr": (last or {}).get("closer_number"),
        "last_closer_merged_at": (last or {}).get("merged_at"),
    }


def fetch_records(numbers, token):
    """Fetch closer records for `numbers` in one GraphQL request.

    Returns {number: record}. Issues the API does not return at all
    are skipped with a message; issues whose timeline came back short
    are returned with timeline_complete=False, so the caller can
    re-fetch them on their own (see the docstring's RELIABILITY
    GOTCHA).
    """
    payload = graphql_post(build_query(numbers), token)
    if payload.get("errors"):
        print("GRAPHQL ERRORS:",
              json.dumps(payload["errors"], ensure_ascii=False),
              flush=True)
        sys.exit(1)
    repo = (payload.get("data") or {}).get("repository") or {}
    records = {}
    for pos, number in enumerate(numbers):
        issue = repo.get(f"i{pos}")
        if not issue:
            print(f"  #{number}: no such issue (or no access), skipped",
                  flush=True)
            continue
        records[number] = parse_issue_result(issue)
    return records


def describe(record):
    """One-line human summary of a closer record, for progress output."""
    last = record["last_close"] or {}
    return (f"{len(record['closes'])} close(s), "
            f"last by {last.get('closed_by')} at {last.get('closed_at')}, "
            f"closer PR #{last.get('closer_number')}, "
            f"merged at {last.get('merged_at')}")


def save_json(path, obj):
    """Write JSON via a temp file, then rename: a crash mid-write can
    never leave a half-written output file behind."""
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def load_numbers(args):
    """Read the issue numbers from --issues (JSON file) or --numbers
    (comma-separated list). Exactly one of the two must be given."""
    if bool(args.issues) == bool(args.numbers):
        print("give exactly one of --issues (JSON file) or "
              "--numbers (e.g. 26277,27969)", file=sys.stderr)
        sys.exit(2)
    if args.issues:
        with open(args.issues, encoding="utf-8") as f:
            numbers = json.load(f)
    else:
        numbers = [s.strip() for s in args.numbers.split(",") if s.strip()]
    try:
        numbers = sorted({int(n) for n in numbers})
    except (TypeError, ValueError):
        print("--issues/--numbers must be issue numbers (integers)",
              file=sys.stderr)
        sys.exit(2)
    if not numbers:
        print("no issue numbers given", file=sys.stderr)
        sys.exit(2)
    return numbers


def main():
    ap = argparse.ArgumentParser(
        description="Find the PR that closed each given issue, via "
                    "GraphQL ClosedEvent.closer. On-demand verification "
                    "only -- see the script docstring for when to use it.")
    ap.add_argument("--issues", default=None,
                    help="JSON file holding a list of issue numbers, e.g. [26277]")
    ap.add_argument("--numbers", default=None,
                    help="comma-separated issue numbers, e.g. 26277,27969,14054")
    ap.add_argument("--out", default=DEFAULT_OUT,
                    help="output JSON file (default: data/issues_closer_api.json)")
    ap.add_argument("--batch-size", type=int, default=BATCH_SIZE,
                    help=f"issues per GraphQL request (default: {BATCH_SIZE})")
    ap.add_argument("--force", action="store_true",
                    help="re-fetch numbers already in the output file")
    args = ap.parse_args()

    # Token: first line of stdin only, never from a file, never logged.
    # A read-only token is enough; this script only reads.
    token = sys.stdin.readline().strip()
    if not token:
        print("no token on stdin, aborting", flush=True)
        sys.exit(2)

    numbers = load_numbers(args)

    # Resume: whatever is already in the output file counts as done,
    # unless --force asks for a fresh answer.
    done = {}
    if os.path.exists(args.out):
        try:
            done = json.load(open(args.out, encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            done = {}
    todo = [n for n in numbers if args.force or str(n) not in done]
    print(f"[closer] targets: {len(numbers)} issues, "
          f"already have {len(done)}, to fetch {len(todo)}", flush=True)

    for start in range(0, len(todo), args.batch_size):
        batch = todo[start:start + args.batch_size]
        records = fetch_records(batch, token)
        for number, record in records.items():
            done[str(number)] = record
            print(f"  #{number}: {describe(record)}", flush=True)
        # Completeness safety net (see the docstring's RELIABILITY
        # GOTCHA): any issue whose timeline came back short is fetched
        # again on its own, where GitHub has always returned it whole.
        incomplete = [n for n, r in records.items()
                      if not r.get("timeline_complete")]
        for number in incomplete:
            print(f"  #{number}: timeline incomplete in batch, "
                  f"re-fetching alone ...", flush=True)
            retry = fetch_records([number], token)
            if number in retry:
                done[str(number)] = retry[number]
                print(f"  #{number}: retry -> {describe(retry[number])}",
                      flush=True)
                if not retry[number].get("timeline_complete"):
                    print(f"  WARNING #{number}: timeline STILL incomplete "
                          f"after solo re-fetch; do NOT trust its closer, "
                          f"check it by hand", flush=True)
        # Save after every batch, so an interrupted run resumes cleanly.
        save_json(args.out, done)

    save_json(args.out, done)
    print(f"[closer] DONE: {len(done)} issues in {args.out}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
