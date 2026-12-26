#!/usr/bin/env python3
"""Build a thin static frontend for the FastAPI search service.

The page contains no knowledge records or issue index. It calls the same API
used by CLI, MCP, and future hosted clients.
"""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

HTML = """<!DOCTYPE html>
<html lang=\"zh-CN\"><head><meta charset=\"utf-8\">
<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
<title>PowerShell Issue 知识库</title>
<style>
* { box-sizing: border-box; }
body { font-family: -apple-system, Segoe UI, sans-serif; margin: 0; background: #f6f6f4; color: #1a1a1a; }
main { max-width: 960px; margin: 0 auto; padding: 28px 18px 48px; }
h1 { font-size: 22px; margin: 0 0 6px; }
.sub { color: #666; margin: 0 0 18px; line-height: 1.5; }
.controls { display: grid; grid-template-columns: 1fr auto auto; gap: 8px; }
input, select, button { font: inherit; border-radius: 8px; border: 1px solid #ccc; padding: 10px 12px; }
button { border-color: #0b5fff; background: #0b5fff; color: white; cursor: pointer; }
button:disabled { opacity: .6; }
#status { min-height: 22px; color: #666; margin: 12px 0; }
.card { background: white; border: 1px solid #ddd; border-radius: 10px; padding: 14px; margin: 10px 0; }
.card h2 { font-size: 16px; margin: 0 0 8px; line-height: 1.4; }
.card p { line-height: 1.55; }
.meta { color: #666; font-size: 13px; }
.badges span { display: inline-block; border: 1px solid #ddd; border-radius: 12px; padding: 2px 7px; margin-right: 5px; font-size: 12px; }
a { color: #0b5fff; }
pre { white-space: pre-wrap; word-break: break-word; }
@media (max-width: 640px) { .controls { grid-template-columns: 1fr; } }
</style></head><body><main>
<h1>PowerShell Issue 知识库</h1>
<p class=\"sub\">服务端检索已连接统一 KB；本页面不嵌入知识库或向量。</p>
<form id=\"search\" class=\"controls\">
  <input id=\"query\" required maxlength=\"4000\" placeholder=\"输入问题、命令、报错或 issue 关键词…\" autofocus>
  <select id=\"mode\"><option value=\"global_rerank\">Global rerank</option><option value=\"hybrid\">Hybrid</option><option value=\"vector\">Vector</option><option value=\"bm25\">BM25</option></select>
  <button id=\"submit\" type=\"submit\">搜索</button>
</form>
<div id=\"status\"></div><div id=\"results\"></div>
<script>
const form=document.getElementById('search'), q=document.getElementById('query'), mode=document.getElementById('mode'), button=document.getElementById('submit'), status=document.getElementById('status'), results=document.getElementById('results');
function esc(v){return String(v??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\"/g,'&quot;');}
async function run(query){
  button.disabled=true; status.textContent='检索中…'; results.innerHTML='';
  try{
    const response=await fetch('/search?'+new URLSearchParams({q:query,mode:mode.value,top_k:'5'}));
    const data=await response.json();
    if(!response.ok) throw new Error(data.error||JSON.stringify(data));
    status.textContent=`${data.results.length} 条结果 · ${data.mode}`;
    results.innerHTML=data.results.map(x=>{
      const r=x.record, sources=(r.sources||[]).map(s=>`<a href=\"${esc(s.url)}\" target=\"_blank\" rel=\"noopener\">${esc(s.author)}</a>`).join(' · ');
      return `<article class=\"card\"><h2>${x.rank}. ${esc(r.summary)}</h2><div class=\"badges\"><span>${esc(r.type)}</span><span>${esc(r.status)}</span><span>${esc(r.confidence)}</span><span>#${r.issue_number}</span></div><p>${esc(r.detail)}</p><p class=\"meta\"><a href=\"${esc(r.issue_url)}\" target=\"_blank\" rel=\"noopener\">${esc(r.issue_title)}</a>${sources?' · '+sources:''}</p></article>`;
    }).join('')||'<p>没有找到结果。</p>';
  }catch(error){status.textContent='请求失败：'+error.message;}
  finally{button.disabled=false;}
}
form.addEventListener('submit',e=>{e.preventDefault();run(q.value.trim());});
fetch('/stats').then(r=>r.json()).then(x=>{status.textContent=`服务就绪 · ${x.records.toLocaleString()} 条记录 · ${x.issues.toLocaleString()} 个 issue`;}).catch(()=>{status.textContent='无法连接 API';});
</script></main></body></html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=str(ROOT / "mvp" / "index.html"))
    args = parser.parse_args()
    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(HTML, encoding="utf-8")
    print(f"wrote {output} ({output.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
