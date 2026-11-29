#!/usr/bin/env python3
"""按改动清单文件应用 timeline/PR 复核的改动（每轮一个清单文件，见 --changes）。

主审复核修正（2026-11-27，口径见 docs/DESIGN.md 附录 C.3；该轮清单
data/timeline_pr_changes.json 已删除，仅存于 git 历史）：
- 7 条 workaround 记录的 status 翻转被撤销（PS-8106-2、PS-9552-3、PS-16306-2、
  PS-16886-1、PS-20400-2、PS-20747-2、PS-20768-2）：按记录结论判定 status 时，
  workaround 记录的结论是"有绕法"，bug 修掉后结论仍为真，修复由同 issue 的
  resolved 兄弟记录承载；翻转会造成同 issue 双份 resolved 与内容自相矛盾。
  其中 PS-16306-2 的 detail 改写（"Until Escape() is fixed" 已过时）保留。
- PS-25203-1 的 detail："one second after the merge" 实为两秒（合入
  20:05:03Z、关闭 20:05:05Z），已更正。
- sources_add 的裸 PR 链接须转成 source 对象 {author, author_association,
  is_maintainer, url}；作者与身份已逐一核实（见 SOURCE_MAP），未知作者时
  报错退出，绝不猜测。
用法：python3 scripts/apply_timeline_changes.py --changes FILE [--kb FILE]
只改 status/confidence/confidence_reason/summary/detail/sources；
record_id/issue_number/issue_url/labels/closed_at 受到保护，改动清单里出现
这些键时直接报错退出。
"""
import argparse
import json
import sys

# 主审撤销的 status 翻转（workaround 记录，见上）
REVERT_STATUS = {
    "PS-8106-2", "PS-9552-3", "PS-16306-2", "PS-16886-1",
    "PS-20400-2", "PS-20747-2", "PS-20768-2",
}
# PS-16306-2 只保留 detail 改写
KEEP_DETAIL_ONLY = {"PS-16306-2"}
# 生存下来的 sources_add：PR 链接 -> 已核实身份的 source 对象
SOURCE_MAP = {
    "https://github.com/PowerShell/PowerShell/pull/25497": {
        "author": "mawosoft", "author_association": "CONTRIBUTOR",
        "is_maintainer": False},
    "https://github.com/PowerShell/PowerShell/pull/21115": {
        "author": "ArmaanMcleod", "author_association": "CONTRIBUTOR",
        "is_maintainer": False},
    "https://github.com/PowerShell/PowerShell/pull/20451": {
        "author": "ArmaanMcleod", "author_association": "CONTRIBUTOR",
        "is_maintainer": False},
}
PROTECTED = {"record_id", "issue_number", "issue_url", "labels", "closed_at"}
DETAIL_FIXES = {
    "PS-25203-1": [("one second after the merge",
                    "two seconds after the merge")],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--changes", required=True,
                    help="改动清单 JSON（每轮一个文件；无默认值，须显式传入）")
    ap.add_argument("--kb", default="data/knowledge_base.json")
    args = ap.parse_args()
    changes = json.load(open(args.changes))
    kb = json.load(open(args.kb))
    by_id = {r["record_id"]: r for r in kb}
    applied, skipped = [], []
    for c in changes:
        rid = c["record_id"]
        if rid not in by_id:
            print(f"ERROR: {rid} not in KB", file=sys.stderr)
            sys.exit(1)
        rec = by_id[rid]
        if rec["issue_number"] != c["issue_number"]:
            print(f"ERROR: {rid} issue mismatch", file=sys.stderr)
            sys.exit(1)
        ch = dict(c["change"])
        if set(ch) & PROTECTED:
            print(f"ERROR: {rid} tries to change protected field",
                  file=sys.stderr)
            sys.exit(1)
        if rid in REVERT_STATUS:
            ch.pop("status", None)
            ch.pop("sources_add", None)
            if rid not in KEEP_DETAIL_ONLY:
                ch.pop("detail", None)
            if not ch:
                skipped.append((rid, "status 翻转已撤销，无剩余改动"))
                continue
        for old, new in DETAIL_FIXES.get(rid, []):
            if "detail" in ch and old in ch["detail"]:
                ch["detail"] = ch["detail"].replace(old, new)
        for k, v in ch.items():
            if k == "sources_add":
                continue
            rec[k] = v
        for url in ch.get("sources_add", []):
            if url not in SOURCE_MAP:
                print(f"ERROR: {rid} sources_add {url} 作者身份未核实",
                      file=sys.stderr)
                sys.exit(1)
            obj = dict(SOURCE_MAP[url])
            obj["url"] = url
            if url not in [s.get("url") for s in rec.get("sources", [])]:
                rec.setdefault("sources", []).append(obj)
        applied.append(rid)
    kb.sort(key=lambda r: r["record_id"])
    json.dump(kb, open(args.kb, "w"), ensure_ascii=False, indent=1)
    from collections import Counter
    print(f"applied: {len(applied)} records: {applied}")
    print(f"skipped (reverted): {len(skipped)}: {[s[0] for s in skipped]}")
    print("status counts now:", dict(Counter(r["status"] for r in kb)))
    print("total records:", len(kb))


if __name__ == "__main__":
    main()
