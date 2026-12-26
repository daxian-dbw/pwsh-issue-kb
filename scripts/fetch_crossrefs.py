#!/usr/bin/env python3
"""用 GraphQL 抓取 issue 的 CrossReferencedEvent（PR/issue 交叉引用）。

背景：REST timeline 接口（scripts/fetch_timeline.py）不返回 cross-referenced
事件（2026-11-27 全量核实：31,909 条 events 里 0 条）。网页时间线里看到的
"referenced this issue in #N" 只能经由 GraphQL timelineItems 拿到。
本脚本只抓 status 核查相关的 issue：库中有 resolved 记录的 issue +
带 Resolution-Fixed 标签的 issue（默认 390 个），也可 --issues 指定编号列表。
结果存 data/issues_crossrefs_api.json：{issue_number: [ {created_at, actor,
is_cross_repo, source_type, source_number, source_title, source_state,
merged, merged_at, source_author, source_url} ]}。

用法：echo <PAT> | python3 scripts/fetch_crossrefs.py [--issues FILE] [--out FILE]
token 只从 stdin 第一行读，绝不写文件、日志。
"""
import argparse
import json
import sys
import time
import urllib.request
import urllib.error

QUERY = """
query($owner: String!, $name: String!, $number: Int!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    issue(number: $number) {
      timelineItems(first: 100, after: $cursor, itemTypes: [CROSS_REFERENCED_EVENT]) {
        pageInfo { hasNextPage endCursor }
        nodes {
          __typename
          ... on CrossReferencedEvent {
            createdAt
            actor { login }
            isCrossRepository
            source {
              __typename
              ... on PullRequest { number title state merged mergedAt author { login } url }
              ... on Issue { number title state url }
            }
          }
        }
      }
    }
  }
}
"""


def gql(token, variables, tries=5):
    body = json.dumps({"query": QUERY, "variables": variables}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": f"Bearer {token}",
                 "Content-Type": "application/json",
                 "User-Agent": "powershell-kb-crossrefs"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                time.sleep(60)
                continue
            raise
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 ** i)
    raise RuntimeError("graphql failed after retries")


def fetch_issue(number, token):
    out, cursor = [], None
    while True:
        data = gql(token, {"owner": "PowerShell", "name": "PowerShell",
                           "number": number, "cursor": cursor})
        if "errors" in data:
            msgs = "; ".join(e.get("message", "") for e in data["errors"])
            if "RATE_LIMITED" in msgs or "rate limit" in msgs.lower():
                print("  rate limited, sleeping 60s ...", file=sys.stderr)
                time.sleep(60)
                continue
            raise RuntimeError(f"issue #{number}: {msgs[:200]}")
        items = data["data"]["repository"]["issue"]["timelineItems"]
        for n in items["nodes"]:
            src = n.get("source") or {}
            author = (src.get("author") or {})
            out.append({
                "created_at": n.get("createdAt"),
                "actor": (n.get("actor") or {}).get("login"),
                "is_cross_repo": n.get("isCrossRepository"),
                "source_type": src.get("__typename"),
                "source_number": src.get("number"),
                "source_title": src.get("title"),
                "source_state": src.get("state"),
                "merged": src.get("merged"),
                "merged_at": src.get("mergedAt"),
                "source_author": author.get("login"),
                "source_url": src.get("url"),
            })
        if not items["pageInfo"]["hasNextPage"]:
            return out
        cursor = items["pageInfo"]["endCursor"]


def default_numbers():
    kb = json.load(open("data/knowledge_base.json"))
    idx = json.load(open("data/issues_index_2023-2026.json"))
    nums = {r["issue_number"] for r in kb if r["status"] == "resolved"}
    nums |= {i["number"] for i in idx
             if "Resolution-Fixed" in (i.get("labels") or [])}
    return sorted(nums)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--issues", default=None,
                    help="JSON list of issue numbers; default: resolved-relevant set")
    ap.add_argument("--out", default="data/issues_crossrefs_api.json")
    args = ap.parse_args()
    token = sys.stdin.readline().strip()
    if not token:
        print("no token on stdin", file=sys.stderr)
        sys.exit(2)
    numbers = json.load(open(args.issues)) if args.issues else default_numbers()
    try:
        done = json.load(open(args.out))
    except Exception:
        done = {}
    try:
        skipped = json.load(open("data/crossrefs_skipped.json"))
    except Exception:
        skipped = []
    skipped_nums = {s["number"] for s in skipped}
    print(f"total {len(numbers)}, already have {len(done)}, "
          f"skipped before {len(skipped_nums)}", file=sys.stderr)
    for i, n in enumerate(numbers):
        if str(n) in done or n in done or n in skipped_nums:
            continue
        try:
            done[str(n)] = fetch_issue(n, token)
        except Exception as e:
            print(f"#{n} FAILED: {e}", file=sys.stderr)
            skipped.append({"number": n, "error": str(e)[:200]})
            json.dump(skipped, open("data/crossrefs_skipped.json", "w"),
                      ensure_ascii=False, indent=1)
            continue
        if (i + 1) % 25 == 0 or i == len(numbers) - 1:
            json.dump(done, open(args.out, "w"), ensure_ascii=False)
            print(f"[{i + 1}/{len(numbers)}] #{n}: "
                  f"{len(done[str(n)])} cross-refs, saved {len(done)}",
                  file=sys.stderr)
    json.dump(done, open(args.out, "w"), ensure_ascii=False)
    print(f"DONE: {len(done)}/{len(numbers)} issues, "
          f"skipped {len(skipped)}", file=sys.stderr)


if __name__ == "__main__":
    main()
