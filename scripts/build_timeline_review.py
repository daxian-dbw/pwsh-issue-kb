#!/usr/bin/env python3
"""对照表：把每条 resolved 相关 issue 的三方证据并排，便于裁决 status。

输入：
- data/knowledge_base.json（记录：status + 文本里引用的 PR）
- data/issues_pr_refs_api.json（搜索 API 找到的引用 PR：merged_at/标题/正文）
- data/issues_timeline_api.json（closed 事件、标签历史、duplicate 标记）
- data/issues_index_2023-2026.json（Resolution-Fixed 标签）
输出 data/timeline_pr_review.json：每 issue 一条，含记录、证据与自动标记：
- A: resolved 记录引用的 PR 未合入（或搜索不到）→ 可能降级
- B: 非 resolved 记录，但有已合入 PR 且正文写明 Fix/Fixes/Closes #N → 可能升级
- C: resolved 记录未引用任何 PR，且最后一次关闭是 stale-bot → 弱 resolved
- D: 证据一致 → 无需改动
本脚本只做证据并排与标记，不做裁决；裁决口径见 docs/DESIGN.md 附录 C.3。
"""
import json
import re

PR_EXPLICIT = re.compile(
    r"(?:PR\s*#\s*(\d+)|github\.com/[\w.-]+/[\w.-]+/pull/(\d+))")
FIX_POSSIBLE = re.compile(
    r"(?:fix(?:ed|es)?|close(?:d|s)?|resolve(?:d|s)?)\s+(?:by\s+)?#\s*(\d+)",
    re.I)
BARE_PR = re.compile(r"PR\s*#\s*(\d+)")


def cited_prs(rec):
    text = " ".join([rec.get("summary", ""), rec.get("detail", ""),
                     rec.get("confidence_reason", "")])
    explicit = set()
    for m in PR_EXPLICIT.finditer(text):
        explicit.add(int(m.group(1) or m.group(2)))
    possibles = set()
    for m in FIX_POSSIBLE.finditer(text):
        possibles.add(int(m.group(1)))
    return sorted(explicit), sorted(possibles - explicit)


def main():
    kb = json.load(open("data/knowledge_base.json"))
    idx = {i["number"]: i for i in json.load(open("data/issues_index_2023-2026.json"))}
    refs = json.load(open("data/issues_pr_refs_api.json"))
    tl = json.load(open("data/issues_timeline_api.json"))
    by_issue = {}
    for r in kb:
        by_issue.setdefault(r["issue_number"], []).append(r)
    out = []
    for n_str, pr_list in sorted(refs.items(), key=lambda kv: int(kv[0])):
        n = int(n_str)
        records = by_issue.get(n, [])
        merged = [p for p in pr_list if p.get("merged_at")]
        merged_fix = [p for p in merged
                      if re.search(rf"(fix(?:es|ed)?|close(?:s|d)?)\s+#?{n}\b",
                                   (p.get("body") or "") + " " + (p.get("title") or ""),
                                   re.I)]
        evs = tl.get(n_str, []) or tl.get(n, [])
        closes = [e for e in evs if e.get("event") == "closed"]
        last_close = closes[-1] if closes else None
        rf_adds = [e for e in evs if e.get("event") == "labeled"
                   and (e.get("label") or {}).get("name") == "Resolution-Fixed"]
        dup = [e for e in evs if e.get("event") == "marked_as_duplicate"]
        rec_rows = []
        for r in records:
            exp, poss = cited_prs(r)
            rec_rows.append({
                "record_id": r["record_id"], "type": r["type"],
                "status": r["status"], "confidence": r["confidence"],
                "cited_prs_explicit": exp, "cited_prs_possible": poss,
            })
        flags = []
        for r in rec_rows:
            if r["status"] == "resolved":
                cited = r["cited_prs_explicit"] + r["cited_prs_possible"]
                if cited:
                    bad = [c for c in cited
                           if not any(p["pr_number"] == c and p.get("merged_at")
                                      for p in pr_list)]
                    if bad:
                        flags.append(f"A:{r['record_id']} cites unmerged/absent PR {bad}")
                elif not merged:
                    actor = (last_close.get("actor") or {}).get("login") if last_close else None
                    if actor == "microsoft-github-policy-service[bot]":
                        flags.append(f"C:{r['record_id']} no PR cited, last closed by stale-bot")
            elif r["status"] in ("known_limitation", "workaround_available"):
                if merged_fix:
                    flags.append(f"B:{r['record_id']} merged fix PR {[p['pr_number'] for p in merged_fix]}")
        out.append({
            "issue_number": n,
            "has_resolution_fixed_label": "Resolution-Fixed" in (idx.get(n, {}).get("labels") or []),
            "records": rec_rows,
            "search_pr_refs": [{
                "pr_number": p["pr_number"], "title": p.get("title"),
                "state": p.get("state"), "merged_at": p.get("merged_at"),
                "author": p.get("author"),
                "body_fix_mention": bool(re.search(
                    rf"(fix(?:es|ed)?|close(?:s|d)?)\s+#?{n}\b",
                    (p.get("body") or ""), re.I)),
            } for p in pr_list],
            "timeline": {
                "close_count": len(closes),
                "last_closed_by": (last_close.get("actor") or {}).get("login") if last_close else None,
                "last_closed_at": last_close.get("created_at") if last_close else None,
                "resolution_fixed_added": len(rf_adds) > 0,
                "marked_duplicate": len(dup) > 0,
            },
            "flags": flags,
        })
    json.dump(out, open("data/timeline_pr_review.json", "w"), ensure_ascii=False, indent=1)
    from collections import Counter
    c = Counter()
    for o in out:
        for f in o["flags"]:
            c[f[0]] += 1
        if not o["flags"]:
            c["D"] += 1
    print("issues reviewed:", len(out))
    print("flags:", dict(c))
    print("flagged issues:", sum(1 for o in out if o["flags"]))


if __name__ == "__main__":
    main()
