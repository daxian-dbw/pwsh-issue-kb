#!/usr/bin/env python3
"""用搜索 API 找引用过指定 issue 的 PR（修复 PR 发现渠道）。

背景（2026-11-27 两次核实）：
- REST timeline 不返回 cross-referenced 事件（31,909 条 events 里 0 条）。
- GraphQL timelineItems 也不返回 CrossReferencedEvent（#26277 不加过滤
  17 个节点里 0 条；但 PR 侧的 closingIssuesReferences 证实 #26291 确实
  指向 #26277——引用关系存在，只是公开 timeline 接口不暴露它）。
- 唯一可靠的按 issue 查引用 PR 的渠道是搜索 API：q=<issue 号> type:pr
  （#26291 就是这么找到的）。搜索限额 30 次/分钟（认证后），本脚本
  每请求间隔 2.2 秒；390 个 issue 约需 15 分钟。
结果存 data/issues_pr_refs_api.json：
{issue_number: [ {pr_number, title, state, merged_at, author, created_at,
html_url, body} ]}。注意：搜索按词匹配，可能返回仅提及该 issue 号而非
修复它的 PR——是否修复须由人工/核查对照 body 与 merged_at 判定。

用法：echo <PAT> | python3 scripts/fetch_pr_refs.py [--issues FILE] [--out FILE]
token 只从 stdin 第一行读，绝不写文件、日志。
"""
import argparse
import json
import sys
import time
import urllib.parse
import urllib.request
import urllib.error


def search_prs(number, token, tries=5):
    q = urllib.parse.quote(f"{number} type:pr repo:PowerShell/PowerShell")
    url = (f"https://api.github.com/search/issues?q={q}&per_page=100")
    req = urllib.request.Request(
        url, headers={"Authorization": f"Bearer {token}",
                      "Accept": "application/vnd.github+json",
                      "User-Agent": "powershell-kb-pr-refs"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.load(resp)
                out = []
                for it in data.get("items", []):
                    pr = it.get("pull_request") or {}
                    out.append({
                        "pr_number": it.get("number"),
                        "title": it.get("title"),
                        "state": it.get("state"),
                        "merged_at": pr.get("merged_at"),
                        "author": (it.get("user") or {}).get("login"),
                        "created_at": it.get("created_at"),
                        "html_url": it.get("html_url"),
                        "body": it.get("body") or "",
                    })
                return out
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                reset = e.headers.get("X-RateLimit-Reset")
                wait = 60
                if reset:
                    wait = max(int(reset) - int(time.time()) + 5, 10)
                print(f"  rate limited, sleeping {wait}s ...",
                      file=sys.stderr)
                time.sleep(wait)
                continue
            raise
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 ** i)
    raise RuntimeError("search failed after retries")


def default_numbers():
    kb = json.load(open("data/knowledge_base.json"))
    idx = json.load(open("data/issues_index_2023-2026.json"))
    nums = {r["issue_number"] for r in kb if r["status"] == "resolved"}
    nums |= {i["number"] for i in idx
             if "Resolution-Fixed" in (i.get("labels") or [])}
    return sorted(nums)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--issues", default=None)
    ap.add_argument("--out", default="data/issues_pr_refs_api.json")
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
        skipped = json.load(open("data/pr_refs_skipped.json"))
    except Exception:
        skipped = []
    skipped_nums = {s["number"] for s in skipped}
    print(f"total {len(numbers)}, already have {len(done)}, "
          f"skipped before {len(skipped_nums)}", file=sys.stderr)
    for i, n in enumerate(numbers):
        if str(n) in done or n in done or n in skipped_nums:
            continue
        try:
            done[str(n)] = search_prs(n, token)
        except Exception as e:
            print(f"#{n} FAILED: {e}", file=sys.stderr)
            skipped.append({"number": n, "error": str(e)[:200]})
            json.dump(skipped, open("data/pr_refs_skipped.json", "w"),
                      ensure_ascii=False, indent=1)
            continue
        if (i + 1) % 25 == 0 or i == len(numbers) - 1:
            json.dump(done, open(args.out, "w"), ensure_ascii=False)
            print(f"[{i + 1}/{len(numbers)}] #{n}: "
                  f"{len(done[str(n)])} PR refs, saved {len(done)}",
                  file=sys.stderr)
        time.sleep(2.2)
    json.dump(done, open(args.out, "w"), ensure_ascii=False)
    print(f"DONE: {len(done)}/{len(numbers)} issues, "
          f"skipped {len(skipped)}", file=sys.stderr)


if __name__ == "__main__":
    main()
