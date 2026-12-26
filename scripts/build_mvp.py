#!/usr/bin/env python3
"""Build the PS-KB MVP static page: embeds knowledge_base.json and the issue
index, and implements client-side token search + duplicate-check mode.
No server needed.

The index may span several time windows, one file per window
(data/issues_index_2016-2023.json, data/issues_index_2023-2026.json, ...). This
script merges them: --index accepts one or more files (repeatable, and
the shell can glob: --index data/issues_index*.json); with no --index
it reads every data/issues_index*.json. Entries are deduped by issue
number (a later file wins on conflict) and sorted by number, so the
merged index is the same no matter which order the files are given in
-- the per-window files stay the single source of truth and no combined
index file is maintained (a maintained copy would go stale, the way
the old batch files lagged the KB).

Display counts (records, indexed issues, covered issues, zero-record
issues, date range, comment total) are computed from the loaded data,
never hardcoded -- with a second window every total changes.

Usage:
    python3 scripts/build_mvp.py [--index FILE ...] [--kb FILE] [--out FILE]
Defaults: --index = all data/issues_index*.json, --kb =
data/knowledge_base.json, --out = mvp/index.html.
"""
import argparse
import glob
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--index", nargs="+", action="append", default=None,
                help="index file(s); repeatable, shell glob works "
                     "(default: all data/issues_index*.json)")
ap.add_argument("--kb", default=os.path.join(ROOT, "data", "knowledge_base.json"),
                help="knowledge base JSON (default: data/knowledge_base.json)")
ap.add_argument("--out", default=os.path.join(ROOT, "mvp", "index.html"),
                help="output HTML file (default: mvp/index.html)")
ARGS = ap.parse_args()


def load_index(paths):
    """Union of one or more index files, deduped by issue number.

    Later files win on conflict (same rule as the fetch scripts' union
    merge); the result is sorted by issue number.
    """
    union = {}
    for p in paths:
        for it in json.load(open(p, encoding="utf-8")):
            union[it["number"]] = it
    return [union[n] for n in sorted(union)]


if ARGS.index:
    index_paths = sorted({p for group in ARGS.index for p in group})
else:
    index_paths = sorted(glob.glob(os.path.join(ROOT, "data", "issues_index*.json")))
if not index_paths:
    raise SystemExit("no index file found (looked for data/issues_index*.json)")
KB = json.load(open(ARGS.kb, encoding="utf-8"))
IDX = load_index(index_paths)

from collections import Counter
by_type = dict(Counter(r['type'] for r in KB))
by_status = dict(Counter(r['status'] for r in KB))
by_conf = dict(Counter(r['confidence'] for r in KB))
issues_covered = len(set(r['issue_number'] for r in KB))

kb_json = json.dumps(KB, ensure_ascii=False).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
idx_json = json.dumps(
    [{'number': i['number'], 'title': i['title'], 'closed_at': i.get('closed_at'),
      'comment_count': i.get('comment_count'), 'state_reason': i.get('state_reason'),
      'url': i['url']} for i in IDX], ensure_ascii=False)

HTML = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PowerShell Issue 知识库 · MVP</title>
<style>
* { box-sizing: border-box; }
body { font-family: -apple-system, "Segoe UI", Roboto, "PingFang SC", "Microsoft YaHei", sans-serif;
  margin: 0; padding: 0 16px 40px; background: var(--hatch-widget-bg, #f6f6f4);
  color: var(--hatch-widget-text, #1a1a1a); }
h1 { font-size: 20px; margin: 18px 0 4px; }
.sub { color: var(--hatch-widget-muted, #666); font-size: 13px; margin: 0 0 14px; line-height: 1.5; }
.stats { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 14px; }
.stat { background: var(--hatch-widget-surface, #fff); border: 1px solid var(--hatch-widget-border, #ddd);
  border-radius: 8px; padding: 8px 12px; font-size: 13px; }
.stat b { font-size: 16px; }
.tabs { display: flex; gap: 8px; margin-bottom: 12px; }
.tabs button { padding: 8px 14px; border-radius: 8px; border: 1px solid var(--hatch-widget-border, #ccc);
  background: var(--hatch-widget-surface, #fff); color: var(--hatch-widget-text, #1a1a1a);
  cursor: pointer; font-size: 14px; }
.tabs button.active { background: var(--hatch-widget-accent, #0b5fff); color: var(--hatch-widget-on-accent, #fff);
  border-color: var(--hatch-widget-accent, #0b5fff); }
#q, #dq { width: 100%; padding: 10px 12px; font-size: 15px; border-radius: 8px;
  border: 1px solid var(--hatch-widget-border, #ccc); background: var(--hatch-widget-surface, #fff);
  color: var(--hatch-widget-text, #1a1a1a); }
#dq { min-height: 90px; font-family: inherit; resize: vertical; }
.filters { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0; font-size: 13px; align-items: center; }
.filters select { padding: 6px; border-radius: 6px; border: 1px solid var(--hatch-widget-border, #ccc);
  background: var(--hatch-widget-surface, #fff); color: var(--hatch-widget-text, #1a1a1a); }
#count { color: var(--hatch-widget-muted, #666); font-size: 13px; margin: 8px 0; }
.card { background: var(--hatch-widget-surface, #fff); border: 1px solid var(--hatch-widget-border, #ddd);
  border-radius: 10px; padding: 12px 14px; margin-bottom: 10px; }
.card h3 { margin: 0 0 6px; font-size: 15px; line-height: 1.4; }
.card p { margin: 6px 0; font-size: 14px; line-height: 1.55; }
.badge { display: inline-block; font-size: 11px; padding: 2px 7px; border-radius: 20px; margin-right: 5px;
  border: 1px solid var(--hatch-widget-border, #ccc); color: var(--hatch-widget-muted, #555); }
.badge.type { background: var(--hatch-widget-surface-muted, #eef2ff); }
.badge.high { border-color: #2e7d32; color: #2e7d32; }
.badge.medium { border-color: #b26a00; color: #b26a00; }
.badge.low { border-color: #888; color: #888; }
.src { font-size: 12px; color: var(--hatch-widget-muted, #666); line-height: 1.6; word-break: break-all; }
.src a { color: var(--hatch-widget-accent, #0b5fff); }
.score { float: right; font-size: 12px; color: var(--hatch-widget-muted, #888); }
.note { font-size: 12px; color: var(--hatch-widget-muted, #666); line-height: 1.6; margin-top: 18px;
  border-top: 1px solid var(--hatch-widget-border, #ddd); padding-top: 10px; }
.idx { font-size: 13px; }
.idx li { margin: 3px 0; }
.hidden { display: none; }
</style></head><body>
<h1>PowerShell Issue 知识库 · MVP</h1>
<p class="sub">范围：PowerShell/PowerShell __RANGE__ 间已关闭的 issue（共 __IDX_COUNT__ 个），全量抽取 __KB_COUNT__ 条知识记录，覆盖 __COVERED__ 个 issue。
搜索在浏览器本地进行，不上传数据。</p>
<div class="stats" id="stats"></div>
<div class="tabs">
  <button id="tabSearch" class="active" onclick="showTab('search')">🔎 查知识</button>
  <button id="tabDup" onclick="showTab('dup')">🧭 新问题查答案</button>
  <button id="tabIdx" onclick="showTab('idx')">📋 全部 __IDX_COUNT__ 个 issue 索引</button>
</div>
<div id="paneSearch">
  <input id="q" type="text" placeholder="输入问题，例如：Export-Csv milliseconds / PSReadLine crash / Ctrl+Z suspend…" autocomplete="off">
  <div class="filters">
    <label>类型 <select id="fType"><option value="">全部</option></select></label>
    <label>状态 <select id="fStatus"><option value="">全部</option></select></label>
    <label>置信度 <select id="fConf"><option value="">全部</option><option>high</option><option>medium</option><option>low</option></select></label>
  </div>
  <div id="count"></div>
  <div id="results"></div>
</div>
<div id="paneDup" class="hidden">
  <p class="sub">粘贴新问题的标题和描述，系统会按词项匹配在知识库里找已有的答案、绕法或定论，并给出匹配词。这个库只收已关闭 issue 的结论，定位是"查已有答案"；仓库已有 bot（similar-issues-ai）做纯粹的重复 issue 上报，这里不做 triage。检索用 BM25（k1=1.2，b=0.75，标题与正文分字段）加轻量词干提取；向量检索在后续版本接入。</p>
  <textarea id="dq" placeholder="粘贴新问题的标题 + 描述，例如：PowerShell 7.5 启动时崩溃，报错与 PSReadLine 有关…"></textarea>
  <div style="margin:10px 0"><button onclick="dupCheck()" style="padding:9px 16px;border-radius:8px;border:0;background:var(--hatch-widget-accent,#0b5fff);color:var(--hatch-widget-on-accent,#fff);font-size:14px;cursor:pointer">查已有答案</button></div>
  <div id="dupResults"></div>
</div>
<div id="paneIdx" class="hidden">
  <p class="sub">__IDX_COUNT__ 个已关闭 issue 的标题索引（按 issue 号排序）。点击标题打开 GitHub 原 issue。</p>
  <input id="iq" type="text" placeholder="在索引里过滤，例如：输入 cmdlet 名或关键词…" autocomplete="off" style="width:100%;padding:10px 12px;font-size:15px;border-radius:8px;border:1px solid var(--hatch-widget-border,#ccc);background:var(--hatch-widget-surface,#fff);color:var(--hatch-widget-text,#1a1a1a)">
  <div id="idxCount" style="color:var(--hatch-widget-muted,#666);font-size:13px;margin:8px 0"></div>
  <ul id="idxList" class="idx"></ul>
</div>
<p class="note">已知局限：全量语料来自 GitHub API（__COMMENTS__ 条评论），8 个 issue 各缺 1–2 条评论（应为评论被删，无法恢复）；__ZERO__ 个 issue 无结论性内容、记零记录；low 置信度记录多为未经证实的社区说法，使用时请点进原 issue 核对。点赞（reactions）数据正在另行抓取，尚未纳入置信度。检索为 BM25 关键词匹配（未含语义向量）：换说法可能查不到；没有可靠的拒答机制，与主题无关的查询（如某个未覆盖的操作系统）仍可能返回不相关的记录，需向量检索或重排阶段解决。每条记录都附有出处链接，回答时请以原 issue 为准。</p>
<script>
const KB = __KB__;
const IDX = __IDX__;
const STATS = __STATS__;
const STOP = new Set("to of in on for a an the is are was were be by with and or not no why what how does do did can could should would it its this that from at as per like than then when where which who will has have had my your his her their our i you he she we they me him us them but if so very just about into over under after before between through during without within upon via am been being".split(" "));
function esc(s){return String(s==null?"":s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");}
function stem(w){
  if(w.length>4&&w.endsWith("ies"))return w.slice(0,-3)+"y";
  if(w.length>5&&w.endsWith("ing")&&w!=="string"){let s=w.slice(0,-3);if(s.length>=2&&s[s.length-1]===s[s.length-2]&&"aeiou".indexOf(s[s.length-1])<0)s=s.slice(0,-1);return s.length>=3?s:w;}
  if(w.length>4&&w.endsWith("ed"))return w.slice(0,-2);
  if(w.length>3&&w.endsWith("es")){const b=w.slice(0,-2);if(b.endsWith("s")||b.endsWith("x")||b.endsWith("z")||b.endsWith("ch")||b.endsWith("sh"))return b;return w.slice(0,-1);}
  if(w.length>3&&w.endsWith("s")&&!w.endsWith("ss")&&!w.endsWith("us"))return w.slice(0,-1);
  return w;
}
function tokens(s){return String(s||"").toLowerCase().split(/[^a-z0-9_\\-]+/).map(t=>t.replace(/^-+|-+$/g,"")).filter(t=>t.length>1&&!STOP.has(t)).map(stem);}
// BM25 (Okapi, k1=1.2, b=0.75; title and body scored as separate fields, no
// title boost — see scripts/bm25.py for the matching Python implementation
// and the parameter sweep that set these values). Index is built once at load.
const K1=1.2, B=0.75, TITLE_BOOST=1.0, BODY_BOOST=1.0, MIN_SCORE=1.0;
KB.forEach(r=>{r._t=tokens(r.issue_title);r._b=tokens(r.summary+" "+r.detail);});
const _N=KB.length, _df={};
KB.forEach(r=>{new Set([...r._t,...r._b]).forEach(t=>{_df[t]=(_df[t]||0)+1;});});
const _avgT=KB.reduce((a,r)=>a+r._t.length,0)/_N, _avgB=KB.reduce((a,r)=>a+r._b.length,0)/_N;
const _idf={}; for(const t in _df)_idf[t]=Math.log(1+(_N-_df[t]+0.5)/(_df[t]+0.5));
function _field(qt, toks, avg){
  const tf={}; for(const t of toks)if(qt.has(t))tf[t]=(tf[t]||0)+1;
  let s=0; for(const t in tf){const f=tf[t];s+=(_idf[t]||0)*(f*(K1+1))/(f+K1*(1-B+B*toks.length/avg));}
  return s;
}
function scoreRec(r, toks){
  const qt=new Set(toks);
  const matched=[...qt].filter(t=>r._t.includes(t)||r._b.includes(t));
  const s=TITLE_BOOST*_field(qt,r._t,_avgT)+BODY_BOOST*_field(qt,r._b,_avgB);
  return {s, matched};
}function fillSelect(id, values){ const el=document.getElementById(id); values.forEach(v=>{const o=document.createElement("option");o.value=v;o.textContent=v;el.appendChild(o);}); }
fillSelect("fType", [...new Set(KB.map(r=>r.type))].sort());
fillSelect("fStatus", [...new Set(KB.map(r=>r.status))].sort());
document.getElementById("stats").innerHTML =
  `<span class="stat"><b>${KB.length}</b> 条知识记录</span><span class="stat"><b>${STATS.issues}</b> 个 issue</span>`+
  Object.entries(STATS.by_type).map(([k,v])=>`<span class="stat">${esc(k)}: <b>${v}</b></span>`).join("")+
  `<span class="stat">high 置信度: <b>${STATS.by_conf.high||0}</b></span>`;
function card(r, extra){
  const srcs = (r.sources||[]).map(s=>`<a href="${esc(s.url||s.comment_url||r.issue_url)}" target="_blank" rel="noopener">${esc(s.author||s.comment_author||"")}${s.is_maintainer?" (maintainer)":""}</a>`).join(" · ");
  return `<div class="card"><span class="score">${extra||""}</span><h3>${esc(r.summary)}</h3>
  <div><span class="badge type">${esc(r.type)}</span><span class="badge">${esc(r.status)}</span>
  <span class="badge ${esc(r.confidence)}">置信度 ${esc(r.confidence)}</span>
  <span class="badge">#${r.issue_number}</span></div>
  <p>${esc(r.detail)}</p>
  <p style="font-size:13px;color:var(--hatch-widget-muted,#666)">${esc(r.issue_title)}</p>
  <div class="src">出处：<a href="${esc(r.issue_url)}" target="_blank" rel="noopener">PowerShell/PowerShell#${r.issue_number}</a>${srcs?" · 评论："+srcs:""}<br>置信度理由：${esc(r.confidence_reason||"")}${r.timeline_fully_covered===false?" · 注意：该 issue 中间评论未完全抓取":""}</div></div>`;
}
function doSearch(){
  const q = document.getElementById("q").value.trim();
  const ft = document.getElementById("fType").value, fs = document.getElementById("fStatus").value, fc = document.getElementById("fConf").value;
  let pool = KB.filter(r=>(!ft||r.type===ft)&&(!fs||r.status===fs)&&(!fc||r.confidence===fc));
  const toks = tokens(q);
  let rows;
  if (toks.length===0){ rows = pool.slice().sort((a,b)=> (b.confidence==="high")-(a.confidence==="high") || a.issue_number-b.issue_number).slice(0,20).map(r=>({r,s:0,matched:[]})); }
  else { rows = pool.map(r=>{const sc=scoreRec(r,toks);return {r,s:sc.s,matched:sc.matched};}).filter(x=>x.s>=MIN_SCORE).sort((a,b)=>b.s-a.s).slice(0,20); }
  document.getElementById("count").textContent = toks.length===0 ? `共 ${pool.length} 条记录，默认显示前 20 条（输入关键词后按匹配度排序）` : `找到 ${rows.length} 条（最多显示 20 条）`;
  document.getElementById("results").innerHTML = rows.length? rows.map(x=>card(x.r, x.matched.length?("匹配词："+esc(x.matched.join(", "))):"")).join("") : "<p>没有匹配的记录，换个关键词试试（例如 cmdlet 名、报错关键词）。</p>";
}
function dupCheck(){
  const q = document.getElementById("dq").value.trim();
  const toks = tokens(q);
  const box = document.getElementById("dupResults");
  if (toks.length===0){ box.innerHTML="<p>请先粘贴新 issue 的标题和描述。</p>"; return; }
  const rows = KB.map(r=>{const sc=scoreRec(r,toks);return {r,s:sc.s,matched:sc.matched};}).filter(x=>x.s>=MIN_SCORE).sort((a,b)=>b.s-a.s).slice(0,10);
  box.innerHTML = rows.length? `<p style="font-size:13px;color:var(--hatch-widget-muted,#666)">最可能相关的 ${rows.length} 条已有答案（按匹配词排序；关键词匹配，仅供参考，请以原 issue 为准）：</p>`+rows.map(x=>card(x.r,"相关 · 匹配词："+esc(x.matched.join(", ")))).join("") : "<p>在知识库里没有找到相关的已有答案（注意：关键词匹配仅供参考）。</p>";
}
function renderIdx(filter){
  const f = (filter||"").toLowerCase();
  const rows = IDX.filter(i=>!f || i.title.toLowerCase().includes(f) || String(i.number).includes(f)).slice(0,200);
  document.getElementById("idxCount").textContent = `共 ${IDX.length} 条`+(f?`，过滤后 ${IDX.filter(i=>i.title.toLowerCase().includes(f)||String(i.number).includes(f)).length} 条（最多显示 200 条）`:"（最多显示 200 条）");
  document.getElementById("idxList").innerHTML = rows.map(i=>`<li><a href="${esc(i.url)}" target="_blank" rel="noopener">#${i.number} ${esc(i.title)}</a> <span style="color:var(--hatch-widget-muted,#888)">(${esc(i.state_reason||"")} · ${i.comment_count||0} 条评论 · 关闭于 ${esc((i.closed_at||"").slice(0,10))})</span></li>`).join("");
}
function showTab(t){
  for (const [id,btn] of [["search","tabSearch"],["dup","tabDup"],["idx","tabIdx"]]){
    document.getElementById("pane"+id.charAt(0).toUpperCase()+id.slice(1)).classList.toggle("hidden", id!==t);
    document.getElementById(btn).classList.toggle("active", id===t);
  }
  if (t==="idx") renderIdx(document.getElementById("iq").value);
}
document.getElementById("q").addEventListener("input", doSearch);
["fType","fStatus","fConf"].forEach(id=>document.getElementById(id).addEventListener("change", doSearch));
document.getElementById("iq").addEventListener("input", e=>renderIdx(e.target.value));
doSearch();
</script></body></html>
"""

# Display counts are computed from the loaded data, never hardcoded:
# with a second window every total changes, and a hardcoded number
# silently goes stale (the page used to say 2,019 records / 1,289
# issues after the KB had already grown to 2,046 / 1,315).
closed_dates = sorted(i.get('closed_at', '')[:10] for i in IDX if i.get('closed_at'))
date_range = f"{closed_dates[0]} 至 {closed_dates[-1]}" if closed_dates else "—"
total_comments = sum(i.get('comment_count') or 0 for i in IDX)
stats = {'issues': issues_covered, 'by_type': by_type, 'by_status': by_status, 'by_conf': by_conf}
html = (HTML.replace('__KB__', kb_json)
            .replace('__IDX__', idx_json)
            .replace('__STATS__', json.dumps(stats, ensure_ascii=False))
            .replace('__IDX_COUNT__', f"{len(IDX):,}")
            .replace('__KB_COUNT__', f"{len(KB):,}")
            .replace('__COVERED__', f"{issues_covered:,}")
            .replace('__ZERO__', f"{len(IDX) - issues_covered:,}")
            .replace('__RANGE__', date_range)
            .replace('__COMMENTS__', f"{total_comments:,}"))
os.makedirs(os.path.dirname(ARGS.out) or '.', exist_ok=True)
open(ARGS.out, 'w', encoding='utf-8').write(html)
print(f"wrote {ARGS.out} ({os.path.getsize(ARGS.out)} bytes): "
      f"{len(KB)} records, {len(IDX)} indexed issues "
      f"from {len(index_paths)} index file(s)")
