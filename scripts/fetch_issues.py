#!/usr/bin/env python3
"""
PowerShell/PowerShell issue 知识库 · 第一阶段数据采集（MVP）

目标范围：3 年内已关闭的 issue（closed:>2023-11-26），不含 PR。
数据来源：github.com HTML 页面（api.github.com 匿名调用已被共享出口 IP
限流 403，本脚本不调用任何 api.github.com 接口）。

解析依据（2026-11-27 实测）：
- 列表页 https://github.com/PowerShell/PowerShell/issues?q=<query>&page=N
  每页 25 条；页面内最大的 <script type="application/json"> 含
  payload.issuesIndexContentRoute.results / .pageInfo。
  注意：pageInfo.totalPages=40 与 totalCount=1627 自相矛盾（1627/25≈66 页），
  因此翻页以“结果为空”作为终止条件，不信任 totalPages。
  更关键的是 GitHub 搜索结果有 1000 条上限：单次查询最多返回前 1000 条，
  第 41 页会返回空。实测全量查询只拿到 1000 条（关闭于 2024-04-09 之后），
  剩余 627 条必须按关闭日期分段补抓。已验证的分段（各段 totalCount 均 <1000，
  五段之和恰好等于 1627）：
    closed:2023-11-27..2024-04-09 → 342
    closed:2024-04-10..2024-12-31 → 431
    closed:2025-01-01..2025-06-30 → 235
    closed:2025-07-01..2025-12-31 → 269
    closed:2026-01-01..2026-11-26 → 350
  因此全量索引 = 五段按 number 去重后的并集。脚本支持 --query 指定任意
  查询、按查询分 checkpoint，最终写 issues_index.json 时做并集合并。
  列表 payload 里 commentCount 为 null 的 issue 实测 totalCommentsCount=0，
  故 null 按 0 处理。
- 详情页 https://github.com/PowerShell/PowerShell/issues/<number>
  最大的 application/json 脚本含 payload.issueViewerRoute.data.repository.issue，
  其中 body/comments.body 是 Markdown 原文（比 bodyHTML 更干净，直接采用；
  body 为空时才回退到 bodyHTML 转纯文本）。评论在
  issue.timelineItems.edges 里 __typename == "IssueComment" 的节点。

行为：
- 请求间隔 1.5–2.0 秒（随机），浏览器 UA，单请求重试 3 次（429/403 不重试，
  立即停下保存 checkpoint 并以退出码 2 退出）。
- 每页 / 每个详情写盘一次 checkpoint，可断点续跑。
- 原始 HTML 存 raw/，解析结果存 data/。

用法（在 ~/workspace/powershell-kb 下）：
    python3 scripts/fetch_issues.py index            # 只抓全量索引
    python3 scripts/fetch_issues.py details          # 只抓详情（默认前 150）
    python3 scripts/fetch_issues.py all              # 索引 + 详情（默认）
    python3 scripts/fetch_issues.py details --limit 150 --offset 150
    python3 scripts/fetch_issues.py index --max-pages 2   # 自测用
    python3 scripts/fetch_issues.py reparse         # 解析逻辑改后，用已存 raw/ 重算样本，不重新请求
    # 全量索引需按关闭日期分段（GitHub 搜索 1000 条上限），五段依次跑：
    python3 scripts/fetch_issues.py index --query "is:issue is:closed closed:2023-11-27..2024-04-09"
    python3 scripts/fetch_issues.py index --query "is:issue is:closed closed:2024-04-10..2024-12-31"
    python3 scripts/fetch_issues.py index --query "is:issue is:closed closed:2025-01-01..2025-06-30"
    python3 scripts/fetch_issues.py index --query "is:issue is:closed closed:2025-07-01..2025-12-31"
    python3 scripts/fetch_issues.py index --query "is:issue is:closed closed:2026-01-01..2026-11-26"
"""

import argparse
import json
import random
import re
import sys
import time
import urllib.parse
from html.parser import HTMLParser
from pathlib import Path

try:
    import requests
    HAVE_REQUESTS = True
except ImportError:  # 回退到标准库 urllib
    HAVE_REQUESTS = False
    import urllib.request
    import urllib.error

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw"
DATA_DIR = ROOT / "data"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
DEFAULT_QUERY = "is:issue is:closed closed:>2023-11-26"
ISSUE_URL = "https://github.com/PowerShell/PowerShell/issues/{number}"


def list_url(query, page):
    return ("https://github.com/PowerShell/PowerShell/issues?q="
            + urllib.parse.quote(query, safe="") + f"&page={page}")


def query_tag(query):
    return re.sub(r"[^A-Za-z0-9]+", "_", query).strip("_")[:80]
DELAY_MIN, DELAY_MAX = 1.5, 2.0
MAX_RETRIES = 3
TIMEOUT = 30


class RateLimited(Exception):
    """遇到 429/403：立即停止，不再重试。"""


# ---------------------------------------------------------------- HTTP
def fetch(url):
    """GET 一次，429/403 直接抛 RateLimited，其它 5xx/网络错重试 3 次。"""
    last_exc = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            if HAVE_REQUESTS:
                r = requests.get(url, headers={"User-Agent": UA}, timeout=TIMEOUT)
                status = r.status_code
                if status in (429, 403):
                    raise RateLimited(f"HTTP {status} for {url}")
                r.raise_for_status()
                return r.text
            else:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                    return resp.read().decode("utf-8", "replace")
        except RateLimited:
            raise
        except Exception as e:  # noqa: BLE001 - 网络层异常统一重试
            if HAVE_REQUESTS:
                pass
            # urllib 的 HTTPError 带 code
            code = getattr(e, "code", None)
            if code in (429, 403):
                raise RateLimited(f"HTTP {code} for {url}")
            last_exc = e
            print(f"  [retry {attempt}/{MAX_RETRIES}] {url} -> {e}", flush=True)
            time.sleep(2 ** attempt)
    raise RuntimeError(f"GET failed after {MAX_RETRIES} retries: {url}: {last_exc}")


def sleep_between():
    time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))


# ---------------------------------------------------------------- 解析
def extract_payload_scripts(html):
    """返回页面内所有 application/json 脚本解析后的 dict 列表。"""
    out = []
    for m in re.finditer(
            r'<script type="application/json"[^>]*>(.*?)</script>', html, re.S):
        try:
            out.append(json.loads(m.group(1)))
        except json.JSONDecodeError:
            continue
    return out


def find_payload(html, route_key):
    """在页面 JSON 脚本里找含 payload.<route_key> 的那个（通常是最大的）。"""
    best = None
    for d in extract_payload_scripts(html):
        payload = d.get("payload") if isinstance(d, dict) else None
        if isinstance(payload, dict) and route_key in payload:
            if best is None or len(json.dumps(d)) > len(json.dumps(best)):
                best = payload[route_key]
    return best


class _HTMLToText(HTMLParser):
    """极简 HTML->纯文本：保留代码块（```围栏 / `行内`），其余只取文本。"""

    def __init__(self):
        super().__init__()
        self.parts = []
        self.in_pre = False
        self.in_code = False
        self.in_script_style = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.in_script_style = True
        elif tag == "pre":
            self.in_pre = True
            self.parts.append("\n```\n")
        elif tag == "code" and not self.in_pre:
            self.in_code = True
            self.parts.append("`")
        elif tag in ("p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "li", "tr"):
            self.parts.append("\n")
        elif tag == "br":
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.in_script_style = False
        elif tag == "pre":
            self.in_pre = False
            self.parts.append("\n```\n")
        elif tag == "code" and not self.in_pre:
            self.in_code = False
            self.parts.append("`")
        elif tag in ("p", "div", "li"):
            self.parts.append("\n")

    def handle_data(self, data):
        if self.in_script_style:
            return
        self.parts.append(data)

    def text(self):
        raw = "".join(self.parts)
        # 连续 3 个以上换行压到 2 个，行尾空格清理
        raw = re.sub(r"\n{3,}", "\n\n", raw)
        raw = re.sub(r"[ \t]+\n", "\n", raw)
        return raw.strip()


def html_to_text(html):
    if not html:
        return ""
    p = _HTMLToText()
    p.feed(html)
    return p.text()


def body_to_text(issue):
    """详情正文：优先用 Markdown 原文 body；为空才用 bodyHTML 转换。"""
    body = issue.get("body") or ""
    if body.strip():
        return body.strip(), "markdown"
    return html_to_text(issue.get("bodyHTML") or ""), "html"


def label_names(issue_or_labels):
    """列表 payload: labels 是 list；详情 payload: labels.edges[].node.name。"""
    if isinstance(issue_or_labels, list):
        return [lb.get("name") for lb in issue_or_labels if lb.get("name")]
    edges = (issue_or_labels or {}).get("edges") or []
    return [e.get("node", {}).get("name") for e in edges
            if e.get("node", {}).get("name")]


MAINTAINER_ASSOC = {"OWNER", "MEMBER", "COLLABORATOR"}


def parse_issue_detail(html, closed_at_from_index=None):
    """解析单个 issue 详情页 HTML，返回结构化 dict；解析失败返回 None。"""
    route = find_payload(html, "issueViewerRoute")
    if not route:
        return None
    issue = ((route.get("data") or {}).get("repository") or {}).get("issue") or {}
    if not issue.get("number"):
        return None

    body_text, body_source = body_to_text(issue)

    # 评论：timelineItems 是时间线前半窗口，backTimelineItems 是后半窗口，
    # 两者基本不重叠（实测 #20750 前 14 条、后 12 条、重叠 0 条；#21367
    # 前 12、后 6、重叠 2，合并后 16/16 全覆盖）。只取前者会丢一半以上
    # 评论（150 个样本：43.6%），合并后覆盖率 74.1%，76/150 个 issue 全覆盖。
    # 中间仍有缺口的 issue 由 timeline_has_next_page / fully_covered 标出。
    edges = []
    for key in ("timelineItems", "backTimelineItems"):
        tl = issue.get(key) or {}
        edges.extend(tl.get("edges") or [])
    timeline = issue.get("timelineItems") or {}
    back_tl = issue.get("backTimelineItems") or {}
    comments = []
    seen_comment_ids = set()
    closed_at = closed_at_from_index
    closed_by_pr = []
    for node in (e.get("node") or {} for e in edges):
        t = node.get("__typename")
        if t == "IssueComment":
            cid = node.get("databaseId") or node.get("url")
            if cid in seen_comment_ids:
                continue
            seen_comment_ids.add(cid)
            author = node.get("author") or {}
            assoc = node.get("authorAssociation")
            comments.append({
                "author": author.get("login"),
                "author_association": assoc,
                "is_maintainer": assoc in MAINTAINER_ASSOC,
                "created_at": node.get("createdAt"),
                "url": node.get("url"),
                "body": (node.get("body") or "").strip(),
            })
        elif t == "ClosedEvent" and not closed_at:
            closed_at = node.get("createdAt")
    comments.sort(key=lambda c: c.get("created_at") or "")

    for key in ("closedByPullRequestsReferences", "linkedPullRequests"):
        nodes = (issue.get(key) or {}).get("nodes") or []
        nums = [n.get("number") for n in nodes if n.get("number") is not None]
        if key == "closedByPullRequestsReferences":
            closed_by_pr = nums
        else:
            linked_prs = nums
    else:
        linked_prs = []

    return {
        "number": issue.get("number"),
        "title": issue.get("title"),
        "state": issue.get("state"),
        "state_reason": issue.get("stateReason"),
        "author": (issue.get("author") or {}).get("login"),
        "created_at": issue.get("createdAt"),
        "updated_at": issue.get("updatedAt"),
        "closed_at": closed_at,
        "labels": label_names(issue.get("labels")),
        "body": body_text,
        "body_source": body_source,
        "total_comments": issue.get("totalCommentsCount"),
        "comments_extracted": len(comments),
        "timeline_total_count": timeline.get("totalCount"),
        "timeline_has_next_page": (timeline.get("pageInfo") or {}).get("hasNextPage"),
        "timeline_fully_covered": (
            len(comments) >= (issue.get("totalCommentsCount") or 0)),
        "timeline_windows_merged": True,
        "comments": comments,
        "closed_by_pr": closed_by_pr,
        "linked_prs": linked_prs,
        "url": issue.get("url"),
    }


def parse_list_page(html):
    """解析列表页，返回 (items, page_info)。"""
    route = find_payload(html, "issuesIndexContentRoute")
    if not route:
        return [], {}
    items = []
    for row in route.get("results") or []:
        iss = row.get("issue") or {}
        if not iss.get("number"):
            continue
        cc = iss.get("commentCount")
        items.append({
            "number": iss.get("number"),
            "title": iss.get("title"),
            "labels": label_names(iss.get("labels") or []),
            "author": (iss.get("author") or {}).get("login"),
            "state": iss.get("state"),
            "state_reason": iss.get("stateReason"),
            "created_at": iss.get("createdAt"),
            "updated_at": iss.get("updatedAt"),
            "closed_at": iss.get("closedAt"),
            "comment_count": cc if isinstance(cc, int) else 0,
            "comment_count_raw": cc,
            "url": iss.get("permalink"),
        })
    return items, route.get("pageInfo") or {}


# ---------------------------------------------------------------- 持久化
def save_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


# ---------------------------------------------------------------- 索引
def load_index_union():
    """读出现有 issues_index.json（若有），返回 {number: item}。"""
    path = DATA_DIR / "issues_index.json"
    if not path.exists():
        return {}
    try:
        return {it["number"]: it for it in json.loads(path.read_text(encoding="utf-8"))}
    except (json.JSONDecodeError, KeyError):
        return {}


def run_index(query=DEFAULT_QUERY, max_pages=None):
    tag = query_tag(query)
    ckpt_path = DATA_DIR / f"checkpoint_index_{tag}.json"
    ckpt = {}
    if ckpt_path.exists():
        ckpt = json.loads(ckpt_path.read_text(encoding="utf-8"))
    items_by_num = {it["number"]: it for it in ckpt.get("items", [])}
    page = ckpt.get("next_page", 1)
    total_claimed = ckpt.get("total_count_claimed")
    failures = ckpt.get("failures", [])

    print(f"[index:{tag}] resume from page {page}, "
          f"already have {len(items_by_num)} items in this query",
          flush=True)
    try:
        while True:
            if max_pages is not None and page > max_pages:
                break
            url = list_url(query, page)
            print(f"[index:{tag}] page {page} ...", flush=True)
            html = fetch(url)
            (RAW_DIR / f"list_{tag}_page_{page:03d}.html").write_text(
                html, encoding="utf-8")
            items, page_info = parse_list_page(html)
            if total_claimed is None:
                total_claimed = page_info.get("totalCount")
            if not items:
                print(f"[index:{tag}] page {page} empty -> stop", flush=True)
                page += 1
                break
            new = 0
            for it in items:
                if it["number"] not in items_by_num:
                    new += 1
                items_by_num[it["number"]] = it
            print(f"[index:{tag}] page {page}: {len(items)} rows, {new} new, "
                  f"total so far {len(items_by_num)} "
                  f"(server totalCount={page_info.get('totalCount')})",
                  flush=True)
            page += 1
            save_json(ckpt_path, {
                "query": query,
                "next_page": page,
                "total_count_claimed": total_claimed,
                "items": sorted(items_by_num.values(), key=lambda x: x["number"]),
                "failures": failures,
            })
            # 并集合并：与已有全量索引按 number 去重后写回
            union = load_index_union()
            union.update(items_by_num)
            save_json(DATA_DIR / "issues_index.json",
                      sorted(union.values(), key=lambda x: x["number"]))
            if page > 200:  # 安全上限
                print(f"[index:{tag}] safety cap 200 pages reached", flush=True)
                break
            sleep_between()
    except RateLimited as e:
        save_json(ckpt_path, {
            "query": query,
            "next_page": page,
            "total_count_claimed": total_claimed,
            "items": sorted(items_by_num.values(), key=lambda x: x["number"]),
            "failures": failures,
        })
        print(f"[index:{tag}] RATE LIMITED, stopped at page {page}: {e}", flush=True)
        print(f"[index:{tag}] progress saved: {len(items_by_num)} items in this "
              f"query, resume with: python3 scripts/fetch_issues.py index "
              f"--query \"{query}\"", flush=True)
        return 2

    union = load_index_union()
    union.update(items_by_num)
    items = sorted(union.values(), key=lambda x: x["number"])
    save_json(DATA_DIR / "issues_index.json", items)
    print(f"[index:{tag}] DONE: {len(items_by_num)} issues in this query "
          f"(server totalCount={total_claimed}); "
          f"union index now {len(items)} issues", flush=True)
    return 0


# ---------------------------------------------------------------- 详情
def run_details(limit=150, offset=0):
    index_path = DATA_DIR / "issues_index.json"
    if not index_path.exists():
        print("[details] issues_index.json not found, run index first", flush=True)
        return 1
    index = json.loads(index_path.read_text(encoding="utf-8"))
    closed_at_map = {it["number"]: it.get("closed_at") for it in index}
    ranked = sorted(index,
                    key=lambda x: (-(x.get("comment_count") or 0), x["number"]))
    targets = [it["number"] for it in ranked[offset:offset + limit]]
    print(f"[details] targets: {len(targets)} issues "
          f"(offset={offset}, limit={limit}), "
          f"comment_count range "
          f"{ranked[offset].get('comment_count') if targets else '-'}.."
          f"{ranked[offset + len(targets) - 1].get('comment_count') if targets else '-'}",
          flush=True)

    ckpt_path = DATA_DIR / "checkpoint_details.json"
    ckpt = {}
    if ckpt_path.exists():
        ckpt = json.loads(ckpt_path.read_text(encoding="utf-8"))
    done = {it["number"]: it for it in ckpt.get("items", [])}
    failures = ckpt.get("failures", [])
    failed_nums = {f["number"] for f in failures}

    def save_ckpt():
        save_json(ckpt_path, {
            "done_numbers": sorted(done),
            "items": sorted(done.values(), key=lambda x: x["number"]),
            "failures": failures,
        })
        save_json(DATA_DIR / "issues_raw_sample.json",
                  sorted(done.values(), key=lambda x: x["number"]))

    try:
        for i, num in enumerate(targets, 1):
            if num in done or num in failed_nums:
                print(f"[details] {i}/{len(targets)} #{num} skipped (done/failed)",
                      flush=True)
                continue
            print(f"[details] {i}/{len(targets)} #{num} ...", flush=True)
            html = fetch(ISSUE_URL.format(number=num))
            (RAW_DIR / f"issue_{num}.html").write_text(html, encoding="utf-8")
            parsed = parse_issue_detail(html, closed_at_from_index=closed_at_map.get(num))
            if parsed is None:
                failures.append({"number": num, "error": "payload parse failed"})
                print(f"[details] #{num} PARSE FAILED", flush=True)
            else:
                done[num] = parsed
                flag = ""
                if parsed["timeline_has_next_page"]:
                    flag = " [timeline truncated: hasNextPage]"
                if parsed["comments_extracted"] != (parsed["total_comments"] or 0):
                    flag += (f" [comments {parsed['comments_extracted']}/"
                             f"{parsed['total_comments']}]")
                print(f"[details] #{num} ok: "
                      f"{parsed['comments_extracted']} comments{flag}", flush=True)
            save_ckpt()
            sleep_between()
    except RateLimited as e:
        save_ckpt()
        print(f"[details] RATE LIMITED, stopped: {e}", flush=True)
        print(f"[details] progress saved: {len(done)} done, {len(failures)} failed. "
              f"Resume with: python3 scripts/fetch_issues.py details "
              f"--limit {limit} --offset {offset}", flush=True)
        return 2

    save_ckpt()
    print(f"[details] DONE: {len(done)} parsed, {len(failures)} failed", flush=True)
    return 0


# ---------------------------------------------------------------- 详情重解析
def run_reparse():
    """不重新请求网络：用 raw/issue_*.html 重跑解析，重建样本文件。

    用于解析逻辑修正后（如合并前后两个 timeline 窗口）的原地重算。
    """
    index_path = DATA_DIR / "issues_index.json"
    closed_at_map = {}
    if index_path.exists():
        closed_at_map = {it["number"]: it.get("closed_at")
                         for it in json.loads(index_path.read_text(encoding="utf-8"))}
    done, failures = {}, []
    for path in sorted(RAW_DIR.glob("issue_*.html")):
        try:
            num = int(path.stem.split("_", 1)[1])
        except (IndexError, ValueError):
            continue
        html = path.read_text(encoding="utf-8")
        parsed = parse_issue_detail(html, closed_at_from_index=closed_at_map.get(num))
        if parsed is None:
            failures.append({"number": num, "error": "payload parse failed"})
        else:
            done[num] = parsed
    save_json(DATA_DIR / "issues_raw_sample.json",
              sorted(done.values(), key=lambda x: x["number"]))
    save_json(DATA_DIR / "checkpoint_details.json", {
        "done_numbers": sorted(done),
        "items": sorted(done.values(), key=lambda x: x["number"]),
        "failures": failures,
    })
    tot = sum(i["total_comments"] or 0 for i in done.values())
    ext = sum(i["comments_extracted"] for i in done.values())
    print(f"[reparse] DONE: {len(done)} parsed, {len(failures)} failed; "
          f"comments {ext}/{tot} ({100 * ext / tot:.1f}%)", flush=True)
    return 0


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=["index", "details", "all", "reparse"],
                    default="all", nargs="?")
    ap.add_argument("--limit", type=int, default=150,
                    help="details: how many issues to fetch (default 150)")
    ap.add_argument("--offset", type=int, default=0,
                    help="details: offset into comment-count ranking (default 0)")
    ap.add_argument("--max-pages", type=int, default=None,
                    help="index: cap pages (testing only)")
    ap.add_argument("--query", type=str, default=DEFAULT_QUERY,
                    help="index: GitHub issues search query "
                         "(default: %(default)s)")
    args = ap.parse_args()

    if args.mode == "reparse":
        return run_reparse()
    if args.mode in ("index", "all"):
        rc = run_index(query=args.query, max_pages=args.max_pages)
        if rc != 0:
            return rc
    if args.mode in ("details", "all"):
        rc = run_details(limit=args.limit, offset=args.offset)
        if rc != 0:
            return rc
    return 0


if __name__ == "__main__":
    sys.exit(main())
