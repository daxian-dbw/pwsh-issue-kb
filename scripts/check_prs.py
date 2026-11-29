#!/usr/bin/env python3
"""批量核对 PR 的合入状态（供核查脚本复用）。

用法：echo <PAT> | python3 scripts/check_prs.py <numbers.json> [--out FILE]
- numbers.json：PR 号列表（JSON array）。
- 输出：{pr_number: {state, merged, merged_at, title, html_url} | {"error": ...}}。
- token 只从 stdin 第一行读，绝不写文件、日志。
"""
import argparse
import json
import sys
import time
import urllib.request
import urllib.error


def check_pr(n, token, tries=4):
    url = f"https://api.github.com/repos/PowerShell/PowerShell/pulls/{n}"
    req = urllib.request.Request(
        url, headers={"Authorization": f"Bearer {token}",
                      "Accept": "application/vnd.github+json",
                      "User-Agent": "powershell-kb-pr-check"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                d = json.load(resp)
                return {"state": d.get("state"), "merged": bool(d.get("merged_at")),
                        "merged_at": d.get("merged_at"),
                        "title": d.get("title"), "html_url": d.get("html_url")}
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return {"error": "not found (404)"}
            if e.code in (403, 429):
                time.sleep(60)
                continue
            raise
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 ** i)
    raise RuntimeError("failed after retries")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("numbers")
    ap.add_argument("--out", default="data/pr_merged_check.json")
    args = ap.parse_args()
    token = sys.stdin.readline().strip()
    if not token:
        print("no token on stdin", file=sys.stderr)
        sys.exit(2)
    numbers = json.load(open(args.numbers))
    try:
        done = json.load(open(args.out))
    except Exception:
        done = {}
    for i, n in enumerate(numbers):
        if str(n) in done:
            continue
        try:
            done[str(n)] = check_pr(n, token)
        except Exception as e:
            done[str(n)] = {"error": str(e)[:200]}
        if (i + 1) % 25 == 0:
            json.dump(done, open(args.out, "w"), ensure_ascii=False)
            print(f"[{i + 1}/{len(numbers)}]", file=sys.stderr)
    json.dump(done, open(args.out, "w"), ensure_ascii=False)
    print(f"DONE: {len(done)}/{len(numbers)}", file=sys.stderr)


if __name__ == "__main__":
    main()
