#!/usr/bin/env python3
"""抓取 PowerShell 仓库 issue 的 timeline events（时间顺序）。

用法：echo <PAT> | python3 scripts/fetch_timeline.py [--index FILE] [--out FILE]
- token 只从 stdin 第一行读，绝不写文件、日志。
- timeline 是判断 issue 如何被关闭的权威记录：closed 事件（谁关的、是否由 PR
  合入自动关闭）、cross-referenced 事件（哪些 PR/issue 引用过本 issue，含 PR
  正文里的 "Fix #N"）、labeled/unlabeled 事件。评论里看不到的修复 PR
  （如 #26277 的 #26291）会在 timeline 里出现。
- 断点续跑：每 25 个 issue 写一次 data/issues_timeline_api.json（即 --out 文件本身）；
  已抓的 issue 跳过。顽固失败记入 data/timeline_skipped.json。
"""
import argparse
import json
import os
import sys
import time
import urllib.request
import urllib.error

REPO = "PowerShell/PowerShell"


def api_get(url, token, tries=5):
    req = urllib.request.Request(
        url, headers={"Authorization": f"Bearer {token}",
                      "Accept": "application/vnd.github+json",
                      "User-Agent": "powershell-kb-timeline"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.status, json.load(resp), resp.headers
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
            if e.code == 404:
                return 404, None, e.headers
            if i == tries - 1:
                raise
            time.sleep(2 ** i)
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 ** i)
    return None, None, {}


def next_page_url(headers):
    link = headers.get("Link", "")
    for part in link.split(","):
        if 'rel="next"' in part:
            return part.split(";")[0].strip().strip("<>")
    return None


def fetch_timeline(number, token):
    events = []
    url = (f"https://api.github.com/repos/{REPO}/issues/{number}/timeline"
           f"?per_page=100")
    while url:
        status, data, headers = api_get(url, token)
        if status == 404:
            return None
        if status != 200 or data is None:
            raise RuntimeError(f"issue #{number}: HTTP {status}")
        events.extend(data)
        url = next_page_url(headers)
    return events


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", default="data/issues_index.json")
    ap.add_argument("--out", default="data/issues_timeline_api.json")
    args = ap.parse_args()
    token = sys.stdin.readline().strip()
    if not token:
        print("no token on stdin", file=sys.stderr)
        sys.exit(2)
    index = json.load(open(args.index))
    numbers = [i["number"] for i in index]
    try:
        done = json.load(open(args.out))
    except Exception:
        done = {}
    skipped_path = os.path.join(os.path.dirname(args.out), "timeline_skipped.json")
    skipped = []
    try:
        skipped = json.load(open(skipped_path))
    except Exception:
        pass
    skipped_nums = {s["number"] for s in skipped}
    print(f"total {len(numbers)}, already have {len(done)}, "
          f"skipped before {len(skipped_nums)}", file=sys.stderr)
    for i, n in enumerate(numbers):
        if str(n) in done or n in done or n in skipped_nums:
            continue
        try:
            events = fetch_timeline(n, token)
        except Exception as e:
            print(f"#{n} FAILED: {e}", file=sys.stderr)
            skipped.append({"number": n, "error": str(e)[:200]})
            json.dump(skipped, open(skipped_path, "w"),
                      ensure_ascii=False, indent=1)
            continue
        done[str(n)] = events if events is not None else []
        if (i + 1) % 25 == 0 or i == len(numbers) - 1:
            json.dump(done, open(args.out, "w"), ensure_ascii=False)
            print(f"[{i + 1}/{len(numbers)}] #{n}: "
                  f"{len(done[str(n)])} events, saved {len(done)}",
                  file=sys.stderr)
    json.dump(done, open(args.out, "w"), ensure_ascii=False)
    print(f"DONE: {len(done)}/{len(numbers)} issues, "
          f"skipped {len(skipped)}", file=sys.stderr)


if __name__ == "__main__":
    main()
