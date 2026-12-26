#!/usr/bin/env python3
"""Build the issue index (data/issues_index_2023-2026.json) via the GitHub Search API.

WHAT THIS IS
    The "index" is the corpus inventory: one short entry per closed issue
    (number, title, labels, author, dates, comment count, URL). Every
    later fetch step reads it to know which issues exist -- that is why
    scripts/fetch_api.py takes an --index argument. This script builds
    that inventory by asking api.github.com, with a token. It never
    touches a web page.

WHY THIS IS THE ONLY INDEX SCRIPT
    The first index builder, scripts/fetch_issues.py, was HTML-only: it
    scraped github.com list pages because anonymous api.github.com calls
    were rate-limited from this machine. On 2026-11-29 the user decided
    all fetching goes through the API (they provide a PAT), so the HTML
    builder was deleted and this script became the only index builder.
    Its output entries have exactly the same shape as the committed
    data/issues_index_2023-2026.json, so every later step works unchanged.

WHEN TO USE IT
    Only when building a NEW index (a new time window, or a rebuild from
    scratch). The current index (1,627 issues, closed 2023-11-27 to
    2026-11-26) is already in git -- do not rebuild it for fun.
    For the existing corpus, the next steps after the index are the same
    as in the README reuse manual: fetch_api.py, then the rest.

THE 1000-RESULT LIMIT (READ THIS BEFORE RUNNING)
    GitHub Search returns at most the FIRST 1000 results of any query,
    silently. A query matching more than 1000 issues would produce an
    incomplete index that LOOKS complete. This script therefore refuses
    to run when total_count > 1000: it prints an error and exits, and
    you must split the query into smaller date ranges and run once per
    range (the results merge into the same output file). The five ranges
    that produced the current index are (table kept here; the original
    report data/fetch_report.md was deleted 2026-11-29, in git history):
      closed:2023-11-27..2024-04-09 -> 342
      closed:2024-04-10..2024-12-31 -> 431
      closed:2025-01-01..2025-06-30 -> 235
      closed:2025-07-01..2025-12-31 -> 269
      closed:2026-01-01..2026-11-26 -> 350
    Rule of thumb: keep each range under ~6 months so its count stays
    well below 1000, and always check the printed total_count.
    A query may return 901-1000 matches; after page 10 is saved, the script
    stops instead of requesting page 11 (GitHub returns HTTP 422 beyond
    the 1000-result page ceiling).

TOKEN
    Reads a GitHub PAT from stdin, first line only. The token is kept
    only in memory for this run and is NEVER written to disk, logs, or
    any output file. A read-only token is enough: this script only reads.
    Search is rate-limited to 30 requests/minute when authenticated;
    the script sleeps 2.2 seconds between pages, which stays under it.

USAGE
    # One date segment (the normal case -- see the 1000-result limit):
    echo <PAT> | python3 scripts/fetch_index_search.py \\
        --query "is:issue is:closed repo:PowerShell/PowerShell closed:2026-11-20..2026-11-26"
    # A different output file (for testing, so the real index is untouched):
    echo <PAT> | python3 scripts/fetch_index_search.py --query "..." --out /tmp/index_test.json
    # Start over for this query instead of resuming the checkpoint:
    echo <PAT> | python3 scripts/fetch_index_search.py --query "..." --fresh

    Default --query is the full current window
    ("is:issue is:closed repo:PowerShell/PowerShell closed:>2023-11-26").
    Default --out is data/issues_index_2023-2026.json. Results are MERGED into the
    output file by issue number, never overwritten wholesale, so running
    the five segments in any order ends with the same union index.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import urllib.error

# The repo this project covers. Both scripts and docs assume it.
REPO = "PowerShell/PowerShell"

# Where the index goes unless --out says otherwise.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_OUT = os.path.join(ROOT, "data", "issues_index_2023-2026.json")

# Default query: the full current window. Note the repo: qualifier is
# part of the query itself -- the Search API searches all of GitHub
# unless you tell it which repo to look in.
DEFAULT_QUERY = "is:issue is:closed repo:PowerShell/PowerShell closed:>2023-11-26"

# GitHub Search returns at most this many results per query. More than
# this means the query is too wide and the result would be silently
# incomplete -- so we refuse to run (see the module docstring).
SEARCH_RESULT_LIMIT = 1000

# Search results per page (the API maximum). Fewer pages = fewer
# requests against the 30/minute search rate limit.
PER_PAGE = 100

# Pause between page requests. 2.2 seconds keeps us under the
# authenticated search limit of 30 requests per minute, with margin.
PAGE_DELAY = 2.2


def query_tag(query):
    """Turn a query into a short, file-safe tag for the checkpoint file.

    One checkpoint per query, so different date segments resume
    independently.
    """
    return re.sub(r"[^A-Za-z0-9]+", "_", query).strip("_")[:80]


def search_page(query, page, token, tries=5):
    """Fetch one page of Search API results, with retries.

    Returns (total_count, items, incomplete_results). total_count is the
    server's own count of matching issues -- the number we check against
    the 1000-result limit. incomplete_results is GitHub's own flag for
    "this answer may have been cut short"; we warn loudly if it is set.
    """
    params = urllib.parse.urlencode({
        "q": query,
        "per_page": PER_PAGE,
        "page": page,
        # Fixed sort order, so paging is stable: the same issue always
        # lands on the same page, run after run.
        "sort": "created",
        "order": "asc",
    })
    url = f"https://api.github.com/search/issues?{params}"
    for attempt in range(1, tries + 1):
        req = urllib.request.Request(url, headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "User-Agent": "ps-kb-index-search/1.0",
        })
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.load(resp)
                return (data.get("total_count", 0),
                        data.get("items", []),
                        bool(data.get("incomplete_results")))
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
            if e.code == 401:
                print("[auth] 401: token invalid or expired, aborting",
                      flush=True)
                sys.exit(3)
            raise
        except Exception as e:  # network hiccup / read timeout
            if attempt == tries:
                raise
            print(f"  [retry {attempt}/{tries}] page {page} -> {e}",
                  flush=True)
            time.sleep(2 ** attempt)
    raise RuntimeError("search request failed after retries")


def to_index_entry(item):
    """Convert one Search API result into an index entry.

    The field names and shapes match the committed data/issues_index_2023-2026.json
    exactly, so an index built by this script can be used by every later
    step without changes. Three normalizations make that promise true --
    the two APIs spell the same facts differently, and without these a
    merged index would hold two spellings side by side:
      - state / state_reason: the committed index stores GitHub's GraphQL
        enum strings (REPO_ISSUE_STATE_CLOSED,
        REPO_ISSUE_STATE_REASON_COMPLETED, ...), while the REST API
        returns short lowercase words ("closed", "completed"). We
        convert the REST words back to the enum strings, so old and new
        entries look identical -- the MVP displays state_reason
        verbatim, and a mixed index would show two spellings.
      - labels: sorted alphabetically. Neither API guarantees an
        order, so sorting is the only way two builds stay comparable.
      - comment_count_raw: the old HTML builder kept the raw value because
        the page sometimes returned null (meaning 0). The Search API
        always returns a plain integer, so raw and count are the same
        here; both fields are still written, so the shape stays identical.
      - author_association is NOT in the index; it only appears later,
        in the full issue + comments data that fetch_api.py collects.
    """
    comments = item.get("comments", 0)
    return {
        "number": item.get("number"),
        "title": item.get("title"),
        "labels": sorted({lb.get("name") for lb in item.get("labels", [])
                          if lb.get("name")}),
        "author": (item.get("user") or {}).get("login"),
        "state": STATE_MAP.get(item.get("state"), item.get("state")),
        "state_reason": STATE_REASON_MAP.get(item.get("state_reason"),
                                             item.get("state_reason")),
        "created_at": item.get("created_at"),
        "updated_at": item.get("updated_at"),
        "closed_at": item.get("closed_at"),
        "comment_count": comments if isinstance(comments, int) else 0,
        "comment_count_raw": comments,
        "url": item.get("html_url"),
    }


# REST words -> the GraphQL enum strings the HTML builder stored.
# Unknown values fall through unchanged (see to_index_entry): inventing
# an enum spelling for a value GitHub adds later would be worse than
# keeping the raw word.
STATE_MAP = {
    "open": "REPO_ISSUE_STATE_OPEN",
    "closed": "REPO_ISSUE_STATE_CLOSED",
}
STATE_REASON_MAP = {
    "completed": "REPO_ISSUE_STATE_REASON_COMPLETED",
    "not_planned": "REPO_ISSUE_STATE_REASON_NOT_PLANNED",
    "duplicate": "REPO_ISSUE_STATE_REASON_DUPLICATE",
    "reopened": "REPO_ISSUE_STATE_REASON_REOPENED",
}


def save_json(path, obj):
    """Write JSON via a temp file, then rename: a crash mid-write can
    never leave a half-written output file behind."""
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def load_union(path):
    """Read an existing index file into {number: entry}; missing or
    broken files count as empty, so a fresh --out just starts empty."""
    if not os.path.exists(path):
        return {}
    try:
        return {it["number"]: it
                for it in json.load(open(path, encoding="utf-8"))}
    except (json.JSONDecodeError, KeyError, OSError):
        return {}


def main():
    ap = argparse.ArgumentParser(
        description="Build the issue index via the GitHub Search API "
                    "(no HTML). For a new index / new time window only.")
    ap.add_argument("--query", default=DEFAULT_QUERY,
                    help="GitHub issues search query "
                         "(default: %(default)s)")
    ap.add_argument("--out", default=DEFAULT_OUT,
                    help="output index JSON (default: data/issues_index_2023-2026.json)")
    ap.add_argument("--fresh", action="store_true",
                    help="ignore the checkpoint for this query and start "
                         "from page 1")
    args = ap.parse_args()

    # Token: first line of stdin only, never from a file, never logged.
    # A read-only token is enough; this script only reads.
    token = sys.stdin.readline().strip()
    if not token:
        print("no token on stdin, aborting", flush=True)
        sys.exit(2)

    tag = query_tag(args.query)
    ckpt_path = os.path.join(os.path.dirname(args.out) or ".",
                             f"checkpoint_index_search_{tag}.json")
    ckpt = {}
    if not args.fresh and os.path.exists(ckpt_path):
        try:
            ckpt = json.load(open(ckpt_path, encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            ckpt = {}
    items_by_num = {it["number"]: it for it in ckpt.get("items", [])}
    page = ckpt.get("next_page", 1)
    total_claimed = ckpt.get("total_count_claimed")

    print(f"[index-search:{tag}] resume from page {page}, "
          f"already have {len(items_by_num)} items in this query",
          flush=True)
    while True:
        # GitHub Search caps a query at 1000 results (10 pages of 100).
        # Once page 10 is saved, asking for page 11 returns HTTP 422 even
        # when total_count is between 901 and 1000. Stop before that
        # request; the checkpoint already contains every available item.
        if page > SEARCH_RESULT_LIMIT // PER_PAGE:
            print(f"[index-search:{tag}] reached the Search API page "
                  f"ceiling -> stop", flush=True)
            break
        total_count, items, incomplete = search_page(
            args.query, page, token)
        if total_claimed is None:
            total_claimed = total_count
            print(f"[index-search:{tag}] server total_count={total_count}",
                  flush=True)
            if incomplete:
                print("[index-search] WARNING: GitHub flagged these "
                      "results as incomplete -- treat the count with "
                      "suspicion", flush=True)
            if total_count > SEARCH_RESULT_LIMIT:
                # Refuse, do not guess: any index built from this query
                # would silently miss (total_count - 1000) issues.
                print(f"[index-search] REFUSING: {total_count} matches "
                      f"exceed the Search API limit of "
                      f"{SEARCH_RESULT_LIMIT}. Split --query into "
                      f"smaller closed: date ranges (each well under "
                      f"1000) and run once per range.", flush=True)
                return 2
        if not items:
            print(f"[index-search:{tag}] page {page} empty -> stop",
                  flush=True)
            break
        new = 0
        for item in items:
            entry = to_index_entry(item)
            if entry["number"] not in items_by_num:
                new += 1
            items_by_num[entry["number"]] = entry
        print(f"[index-search:{tag}] page {page}: {len(items)} rows, "
              f"{new} new, total so far {len(items_by_num)}", flush=True)
        page += 1
        save_json(ckpt_path, {
            "query": args.query,
            "next_page": page,
            "total_count_claimed": total_claimed,
            "items": sorted(items_by_num.values(),
                            key=lambda x: x["number"]),
        })
        # Merge into the output file after every page: the output is
        # always the union of everything fetched so far, keyed by issue
        # number.
        union = load_union(args.out)
        union.update(items_by_num)
        save_json(args.out, sorted(union.values(),
                                   key=lambda x: x["number"]))
        if page > 200:  # safety cap: 200 pages
            print("[index-search] safety cap 200 pages reached", flush=True)
            break
        time.sleep(PAGE_DELAY)

    union = load_union(args.out)
    union.update(items_by_num)
    save_json(args.out, sorted(union.values(), key=lambda x: x["number"]))
    print(f"[index-search:{tag}] DONE: {len(items_by_num)} issues in this "
          f"query (server total_count={total_claimed}); "
          f"union index now {len(union)} issues in {args.out}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
