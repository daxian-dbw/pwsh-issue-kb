#!/usr/bin/env python3
"""核对知识库里靠 PR 定 status 的记录：顺着引用查每个 PR 的实际合入状态。

用法：echo <PAT> | python3 scripts/verify_pr_status.py [--dry-run]
- token 只从 stdin 第一行读，绝不写文件、日志。
- --dry-run：只抽取候选记录与 PR 引用，不调 API。
- 输出：data/pr_status_check.json（PR 状态 + 每条候选记录的 flag）。

候选规则：
- status == resolved 且文本提到 PR 作为修复证据（"fixed by PR #N" 等）。
- status != resolved 但文本提到 "will be fixed by PR #N" / "fixed by PR #N"
  （PS-26458-1 方向：PR 已合入但 status 被误标为 known_limitation）。
- PR 引用只认显式写法：PR #N、pull #N、github.com/<owner>/<repo>/pull/N、
  <owner>/<repo>#N。单纯 "#N" 不认（分不清 issue 还是 PR）。
"""
import json
import re
import sys
import time
import urllib.request
import urllib.error

KB = "data/knowledge_base.json"
OUT = "data/pr_status_check.json"
DEFAULT_REPO = ("PowerShell", "PowerShell")

# 显式 PR 引用
RE_PR_HASH = re.compile(r"\bPR\s*#(\d+)\b", re.I)
RE_PULL_HASH = re.compile(r"\bpull\s*#(\d+)\b", re.I)
RE_PR_URL = re.compile(r"github\.com/([\w.-]+)/([\w.-]+)/pull/(\d+)", re.I)
RE_REPO_HASH = re.compile(r"\b([\w.-]+)/([\w.-]+)#(\d+)\b")
# "fixed by" 类表述（即使没写 PR 二字，也可能是 PR 引用，先标为 possible）
RE_FIX_BY = re.compile(r"(?:fixed|fix|addressed|resolved)\s+(?:by|in)\s+(?:PR\s*)?#(\d+)", re.I)
RE_WILL_FIX = re.compile(r"will be fixed\s+(?:by\s+)?(?:PR\s*)?#(\d+)", re.I)


def find_prs(text):
    """返回 (prs, possibles)：prs 为 {(owner, repo, n)}，possibles 为 [#N]（未写明 PR）"""
    prs = set()
    for m in RE_PR_URL.finditer(text):
        prs.add((m.group(1), m.group(2), int(m.group(3))))
    for m in RE_REPO_HASH.finditer(text):
        prs.add((m.group(1), m.group(2), int(m.group(3))))
    for m in RE_PR_HASH.finditer(text):
        prs.add((DEFAULT_REPO[0], DEFAULT_REPO[1], int(m.group(1))))
    for m in RE_PULL_HASH.finditer(text):
        prs.add((DEFAULT_REPO[0], DEFAULT_REPO[1], int(m.group(1))))
    possibles = set()
    for m in RE_FIX_BY.finditer(text):
        possibles.add(int(m.group(1)))
    for m in RE_WILL_FIX.finditer(text):
        possibles.add(int(m.group(1)))
    # possibles 里已是显式 PR 的去掉
    explicit_nums = {n for (_, _, n) in prs}
    possibles -= explicit_nums
    return prs, possibles


def api_get(url, token, tries=3):
    req = urllib.request.Request(
        url, headers={"Authorization": f"Bearer {token}",
                      "Accept": "application/vnd.github+json",
                      "User-Agent": "powershell-kb-pr-check"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.status, json.load(resp), resp.headers
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                reset = e.headers.get("X-RateLimit-Reset")
                wait = 60
                if reset:
                    wait = max(int(reset) - int(time.time()) + 5, 10)
                print(f"  rate limited, sleeping {wait}s ...", file=sys.stderr)
                time.sleep(wait)
                continue
            return e.code, None, e.headers
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(2 ** i)
    return None, None, {}


def check_pr(owner, repo, n, token):
    status, data, headers = api_get(
        f"https://api.github.com/repos/{owner}/{repo}/pulls/{n}", token)
    if status == 200 and data:
        return {"repo": f"{owner}/{repo}", "number": n, "exists": True,
                "is_pr": True, "state": data.get("state"),
                "merged": bool(data.get("merged")),
                "merged_at": data.get("merged_at"),
                "title": (data.get("title") or "")[:120]}
    if status == 404:
        # 可能是同号 issue，不是 PR
        s2, d2, _ = api_get(
            f"https://api.github.com/repos/{owner}/{repo}/issues/{n}", token)
        if s2 == 200 and d2:
            return {"repo": f"{owner}/{repo}", "number": n, "exists": True,
                    "is_pr": False, "state": d2.get("state"),
                    "merged": None, "merged_at": None,
                    "title": (d2.get("title") or "")[:120],
                    "note": "not a PR, same-number issue"}
        return {"repo": f"{owner}/{repo}", "number": n, "exists": False,
                "is_pr": None, "state": None, "merged": None,
                "merged_at": None, "title": "",
                "note": f"pulls 404, issues {s2}"}
    return {"repo": f"{owner}/{repo}", "number": n, "exists": None,
            "is_pr": None, "state": None, "merged": None, "merged_at": None,
            "title": "", "note": f"pulls HTTP {status}"}


def main():
    dry_run = "--dry-run" in sys.argv
    kb = json.load(open(KB))
    candidates = []
    for r in kb:
        text = " ".join([r.get("summary", ""), r.get("detail", ""),
                         r.get("confidence_reason", "")])
        prs, possibles = find_prs(text)
        if not prs and not possibles:
            continue
        status = r.get("status")
        is_fix_pr = bool(prs) and bool(
            RE_FIX_BY.search(text) or RE_WILL_FIX.search(text)
            or RE_PR_HASH.search(text) or RE_PR_URL.search(text))
        # 纳入条件：resolved 且提到 PR；或任何 status 但明确说 PR 修掉它
        if status == "resolved" and (prs or possibles):
            flag = "check"
        elif prs and (RE_FIX_BY.search(text) or RE_WILL_FIX.search(text)):
            flag = "check_reverse"  # 非 resolved 但称 PR 已修/将修
        else:
            continue
        candidates.append({
            "record_id": r["record_id"], "issue_number": r["issue_number"],
            "status": status, "confidence": r.get("confidence"),
            "prs": sorted(f"{o}/{p}#{n}" for (o, p, n) in prs),
            "possible_prs": sorted(possibles), "flag": flag,
        })
    print(f"candidate records: {len(candidates)} "
          f"(resolved-check: {sum(1 for c in candidates if c['flag'] == 'check')}, "
          f"reverse: {sum(1 for c in candidates if c['flag'] == 'check_reverse')})")
    uniq = set()
    uniq_possible = set()
    for c in candidates:
        for p in c["prs"]:
            m = re.match(r"([\w.-]+)/([\w.-]+)#(\d+)", p)
            uniq.add((m.group(1), m.group(2), int(m.group(3))))
        for n in c["possible_prs"]:
            uniq_possible.add((DEFAULT_REPO[0], DEFAULT_REPO[1], n))
    uniq_possible -= {(o, r, n) for (o, r, n) in uniq}
    print(f"unique explicit PRs: {len(uniq)}; possible refs: {len(uniq_possible)}")
    result = {"candidates": candidates, "prs": {}}
    if dry_run:
        json.dump(result, open(OUT, "w"), ensure_ascii=False, indent=1)
        print(f"dry-run: wrote {OUT}")
        return
    token = sys.stdin.readline().strip()
    if not token:
        print("no token on stdin", file=sys.stderr)
        sys.exit(2)
    all_refs = [(o, r, n, False) for (o, r, n) in sorted(uniq)] + \
        [(o, r, n, True) for (o, r, n) in sorted(uniq_possible)]
    for i, (owner, repo, n, possible) in enumerate(all_refs):
        info = check_pr(owner, repo, n, token)
        info["possible_ref"] = possible
        result["prs"][f"{owner}/{repo}#{n}"] = info
        print(f"[{i + 1}/{len(all_refs)}] {owner}/{repo}#{n}: "
              f"merged={info['merged']} state={info['state']}", file=sys.stderr)
    json.dump(result, open(OUT, "w"), ensure_ascii=False, indent=1)
    merged = sum(1 for v in result["prs"].values() if v.get("merged") is True)
    unmerged = [k for k, v in result["prs"].items()
                if v.get("merged") is False]
    print(f"PRs merged: {merged}/{len(all_refs)}; not merged: {len(unmerged)}")
    print("not merged:", unmerged)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
