# PowerShell Issue 知识库（PS-KB）

把 `PowerShell/PowerShell` 仓库里散落的 issue 知识（已解答的问题、未修复 issue 的
workaround、design decision 解释）抽取出来，建成结构化、可检索、可引用的知识库。
首要用途：查已有答案（新问题先找现成答案/绕法/定论）；其次：问答与研究。
不是 duplicate triage（仓库已有 similar-issues-ai bot 做重复上报）。

- **目标仓库**：`PowerShell/PowerShell`
- **当前范围**：2016-01-20 至 2026-11-26 之间已关闭的 issue；两个索引窗口合计 12,386 个 issue（不含 PR）
- **状态（2026-12-25）**：active KB 已合并并清理，为 **7,880 条记录 / 6,174 个 issue**；
  combined 159-case 结果为 BM25 131/159、vector 139/159、hybrid 139/159、
  global hybrid rerank **145/159**；combined BM25 smoke baseline 为 131/159。
  硬拒答阈值仍不成立；当前 global rerank 尚未接入生产。详见
  `docs/RERANK_RESULT_2026-12-25.md`。
  流程见 `docs/PIPELINE.md`。
- **设计文档**：`docs/DESIGN.md`（架构、数据模型、抽取流程、检索设计、评估方法）
- **检索实验**：`docs/VECTOR_RESULT_OLD_2026-11-30.md`（向量）与 `docs/RERANK_RESULT_OLD_2026-12-17.md`
  （reranker：global / issue-locked；运行说明见 `docs/PIPELINE.md`「向量 / rerank 运行」）
- **进度与待办**：`docs/PROGRESS.md`（项目级待办与已定的关键设计决策）
- **演进路线图**：`docs/ROADMAP.md`（补齐 closed/open issue、自动增量更新、
  云部署与向量搜索选型）

## Quickstart

```bash
git clone <repo-url> powershell-kb
cd powershell-kb

# 本地 Python 3.12；所有项目命令使用同一个虚拟环境解释器
python3 -m venv .venv
.venv/bin/python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.15.0
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/build_mvp.py
.venv/bin/python -m uvicorn api.main:app --reload
# 浏览器打开 http://localhost:8000；API 文档在 http://localhost:8000/docs
```

贡献方式见 `CONTRIBUTING.md`。注意：任何地方都不要保存 token——GitHub PAT
与 API key 只通过标准输入/环境变量传入，永不写进文件、日志或报告。

## 目录结构

```text
powershell-kb/
├── README.md                  # 本文件：项目说明 + 复用手册
├── CONTRIBUTING.md            # 贡献指南：搭建、流水线、规则、评审
├── requirements.txt           # 向量 + API 阶段依赖（当前流水线只需标准库）
├── .gitignore                 # 代码与数据分离：原始抓取数据不进 git
├── docs/
│   ├── DESIGN.md                            # 总体架构、数据模型、规则与评估设计
│   ├── PIPELINE.md                          # 抓取、抽取、核查、合并与重评测流程
│   ├── PROGRESS.md                          # 当前进度、基线、待办与关键决策
│   ├── ROADMAP.md                           # snapshot、自动更新与云部署三阶段路线图
│   ├── EVAL_AUDIT.md                        # eval.json 的只读语义/引用审计
│   ├── CLEANUP_AUDIT.md                     # 是否应清理：只读候选与判断依据
│   ├── CLEANUP_LOG.md                       # 已执行清理：删除/改写/备份/命令/哈希
│   ├── APPLICABILITY_REVIEW_STANDARD.md     # 时效性审核规则、基线与统计口径
│   ├── APPLICABILITY_REVIEW_AUDIT_2026-12-24.md # 2016–2023 时效性审核归档
│   ├── VECTOR_RESULT_OLD_2026-11-30.md       # 旧 2,028 条 KB 的向量实验
│   ├── RERANK_RESULT_OLD_2026-12-17.md       # 旧 KB 的 rerank 实验
│   └── RERANK_RESULT_2026-12-25.md           # 当前 7,880 条 KB 的检索/rerank 结论
├── api/                       # FastAPI 服务：health/stats/search + 单例 RetrievalEngine
├── scripts/                   # 27 个可复用的程序（详见下表）
│   ├── fetch_index_search.py  # Search API 建索引（需只读 PAT，唯一建索引路线）
│   ├── fetch_api.py           # REST API 抓取：issue + 完整评论（推荐路线，需只读 PAT）
│   ├── fetch_timeline.py      # REST API 抓取：每个 issue 的 timeline events（必抓项，需只读 PAT）
│   ├── split_api.py           # 把 API 全量切成抽取分片
│   ├── build_mvp.py           # 由 knowledge_base.json 生成 MVP 检索页
│   └── ……（其余见下表）
├── data/                      # 数据（约 25 MB；进 git 的 6 个文件约 4.1 MB；generated/ 约 21 MB 本地）
│   ├── README.md              # 本目录说明：各数据文件的作用与使用
│   ├── issues_index_2016-2023.json # 2016–2023 索引：10,759 个 closed issue
│   ├── issues_index_2023-2026.json # 2023–2026 索引：1,627 个 closed issue
│   ├── knowledge_base.json    # active 知识库：7,880 条记录，覆盖 6,174 个 issue
│   ├── knowledge_base_2016-2023.json # 清理后的 2016–2023 分区归档：5,859 条
│   ├── author_weights.json    # 抽取权重规则：maintainer / WG 总结 / 社区专家名单与判定规则（2026-11-27；详见 docs/DESIGN.md 附录 C）
│   ├── eval.json              # 统一评估集：combined 159；三个 split 仅作诊断
│   └── generated/             # 本地生成物（向量/评估结果；除 README 外不进 git）
├── mvp/
│   └── index.html             # 薄静态检索页（只调用 FastAPI，不嵌入 KB）
└── logs/                      # （本地，不进 git）各次抓取的日志（fetch_api.log、fetch_remaining.log）
```

大小说明：合并后的 `knowledge_base.json` 约 15 MB，数据工作树规模已高于
早期 MVP；`data/generated/` 仍用于本地可重建的向量、备份和评估产物，不进 git。
如需交接给别人：
抓取类中间产物不用带——脚本可重抓（复现方法见下文复用手册），原始数据快照
也在 GitHub Release 里（raw-data-2026-11-26，34 MB）。

## 脚本一览（全部可直接复用）

| 脚本 | 用途 | 依赖 | 典型命令 |
|---|---|---|---|
| `scripts/fetch_index_search.py` | **建索引（唯一路线）**：走 Search API（需只读 PAT），不用 HTML；state/state_reason 已归一化为 GraphQL 枚举串、labels 已排序；单次查询超 1000 条时拒绝执行，须按关闭日期分段；第 10 页后停止请求，避免 901–1000 条时第 11 页 422 | 标准库（urllib） | `echo <PAT> \| python3 scripts/fetch_index_search.py --query "is:issue is:closed repo:PowerShell/PowerShell closed:<A>..<B>"` |
| `scripts/fetch_api.py` | **推荐**：走 REST API 抓 issue 全文 + **完整**评论（分页拉全），断点续跑 | 标准库（urllib） | 见下 |
| `scripts/fetch_timeline.py` | 走 REST API 抓每个 issue 的 timeline events（`closed` / `cross-referenced` / `labeled`；**必抓项**，见 DESIGN.md §2.2 与附录 C.3），断点续跑；skip 文件写到 `--out` 同目录（默认 `data/`） | 标准库（urllib） | `echo <PAT> \| python3 scripts/fetch_timeline.py` |
| `scripts/fetch_pr_refs.py` | 搜索 API 按 issue 号找引用 PR（修复 PR 发现渠道，30 次/分钟；REST/GraphQL timeline 均不返回 cross-referenced 事件，见 DESIGN.md 附录 C.3） | 标准库（urllib） | `echo <PAT> \| python3 scripts/fetch_pr_refs.py` |
| `scripts/fetch_reactions.py` | 走 reactions API 抓每条评论的点赞数（+1 等），断点续跑（每 25 条存一次） | 标准库（urllib） | `echo <PAT> \| python3 scripts/fetch_reactions.py [--src ... --out ...]` |
| `scripts/fetch_crossrefs.py` | GraphQL 查每个 issue 的 CrossReferencedEvent（实测全库 0 条，阴性结果留档；默认只查 resolved 相关 issue） | 标准库（urllib） | `echo <PAT> \| python3 scripts/fetch_crossrefs.py [--issues ... --out ...]` |
| `scripts/check_prs.py` | 批量核对一批 PR 号的合入状态（state/merged/merged_at） | 标准库（urllib） | `echo <PAT> \| python3 scripts/check_prs.py <numbers.json>` |
| `scripts/verify_pr_status.py` | 核对靠 PR 定 status 的记录：顺着引用查每个 PR 的实际合入状态，输出 data/pr_status_check.json | 标准库（urllib） | `echo <PAT> \| python3 scripts/verify_pr_status.py [--dry-run]` |
| `scripts/test_closer.py` | 验证 GraphQL ClosedEvent.closer（只测 #26277/#27969/#14054 三例；无 --help，token 从 stdin 读）；批量版见 `fetch_closer.py` | 标准库（urllib） | `echo <PAT> \| python3 scripts/test_closer.py` |
| `scripts/fetch_closer.py` | **按需核查用**：批量查一批 issue 各是被哪个 PR 关闭的（GraphQL ClosedEvent.closer；只看最后一次关闭，closer 为空即"无 PR 关闭"）；不是批量采集步骤，何时用见 DESIGN.md 附录 C.3 的核查触发规则 | 标准库（urllib） | `echo <PAT> \| python3 scripts/fetch_closer.py --numbers 26277,27969,14054` |
| `scripts/build_timeline_review.py` | 生成逐 issue 证据对照表（记录 status + 搜索 PR + timeline 关闭事件 + 自动标记 A/B/C/D） | 标准库 | `python3 scripts/build_timeline_review.py` |
| `scripts/apply_timeline_changes.py` | 应用复核改动清单（含主审撤销规则与 sources_add 身份核对；只改 status/confidence/reason/summary/detail/sources） | 标准库 | `python3 scripts/apply_timeline_changes.py` |
| `scripts/split_api.py` | 把 API 全量按 issue 号切成每片 100 个的分片，供抽取使用 | 标准库 | `python3 scripts/split_api.py [每片个数]` |
| `scripts/merge_batches.py` | 增量合并：以现有 knowledge_base.json 为基底，新批次按 record_id upsert（新记录插入、冲突默认保留 KB 版、须 `--update <record_id>` 显式指定才覆盖）；校验唯一性、14 字段、无空来源、无 bot 来源 | 标准库 | `python3 scripts/merge_batches.py [批次 ...] [--update ...] [--dry-run]` |
| `scripts/build_mvp.py` | 生成不嵌入 KB 的轻量 `mvp/index.html`；页面只调用 FastAPI `/search` 与 `/stats` | 标准库 | `.venv/bin/python scripts/build_mvp.py` |
| `scripts/bm25.py` | BM25 检索实现（Okapi，标题/正文分字段），被评估脚本与 MVP 共用；库文件，无 CLI | 标准库 | `from bm25 import BM25Index, load_kb` |
| `scripts/eval_bm25.py` | 默认跑 combined 159 条，并输出 formal / extended / historical 分项 | 标准库 | `python3 scripts/eval_bm25.py` |
| `scripts/embed_bge_m3.py` | 用 BGE-M3 给全部 KB 记录编码（一记录一向量），存 `data/generated/vectors_bge_m3.npz`；需约 2.5–3 GB 内存 | torch + sentence-transformers（见脚本内安装说明） | `python3 scripts/embed_bge_m3.py` |
| `scripts/eval_vector.py` | 在 BM25 / 向量 / 混合 RRF 三种检索下对照；默认跑 combined 159 条并同时输出三个 split 分项 | BM25 模式只需标准库；向量/混合需 torch + sentence-transformers | `python3 scripts/eval_vector.py [--split combined\|formal\|extended\|historical]` |
| `scripts/rerank.py` | CrossEncoder 封装：加载 BGE reranker、批量打分、按 CE 分数重排；库文件，无 CLI | torch + sentence-transformers | `from rerank import Reranker` |
| `scripts/retrieval.py` | 产品检索核心：统一 BM25 / vector / hybrid / global_rerank，惰性加载模型、进程内查询缓存、严格向量/KB ID 校验 | BM25 只需标准库；其他模式需 torch + sentence-transformers | `from retrieval import RetrievalEngine` |
| `scripts/search_kb.py` | `RetrievalEngine` 的 CLI smoke/调试入口；支持 text 或 JSON 输出 | 同 `retrieval.py` | `python3 scripts/search_kb.py "<query>" [--mode ...] [--json]` |
| `scripts/prune_records.py` | 按显式 record_id 列表从 KB 删除记录；备份、14 字段校验、原子写入；用于过期知识清理 | 标准库 | `python3 scripts/prune_records.py --remove ... --reason ...` |
| `scripts/apply_record_changes.py` | 按审核过的 manifest 改写 summary/detail/status/confidence 或追加 source；备份、校验、原子写入 | 标准库 | `python3 scripts/apply_record_changes.py --changes /path/to/reviewed-edits.json` |
| `scripts/eval_cases.py` | 统一读取 `eval.json` 并按 `split` 过滤；库文件，也可直接显示计数 | 标准库 | `python3 scripts/eval_cases.py data/eval.json` |
| `scripts/eval_rerank.py` | rerank 对照；默认跑 combined 159 条并同时输出三个 split 分项 | torch + sentence-transformers | `python3 scripts/eval_rerank.py` |
| `scripts/test_retrieval.py` | `RetrievalEngine` 的轻量单元测试：RRF、缓存、BM25 无模型依赖、ID/schema 失败 | numpy 仅在向量模式需要；测试本身使用标准库 | `python3 -m unittest scripts.test_retrieval` |

## Token 的处理（重要）

- 项目里**任何地方都没有保存 token**：脚本、数据、文档、日志里都没有。
  `fetch_api.py` 只在启动时从标准输入读一行 token，仅保留在当次进程的内存里；
  进程结束或机器重启后 token 即消失，下次运行需重新提供。
- 只读 PAT 即可（fine-grained PAT，只需 `PowerShell/PowerShell` 的读权限）。
  实测：认证后 core 限额 5000 次/小时；全量 1627 个 issue 约需 3000–3500 次调用。
- 匿名调用 `api.github.com` 在本机共享出口 IP 上会被限流（403），不要用匿名方式跑 API 脚本。

## 复用手册：抓取更早的已关闭 issue（例如 2023-11-27 之前）

按以下顺序跑，不需要重写任何程序。注意两点前提：

1. **GitHub 搜索单次查询最多返回 1000 条**，所以索引必须按关闭日期分段抓，
   每段的 issue 数控制在 1000 以内（五段划分见 `scripts/fetch_index_search.py`
   的 docstring，段与段按关闭日期衔接，不要重叠也不要留空）。
2. 建索引与抓详情都走 API。当前脚本默认把 2023–2026 当前窗口写入
   `data/issues_index_2023-2026.json`；如抓新时间窗，显式传 `--out data/issues_index_<窗口>.json`
   或在对应脚本中传 `--index`，不要把不同窗口的数据混入同一索引。

步骤（在 `~/workspace/powershell-kb` 下执行，`<A>..<B>` 换成实际日期段）：

```bash
# 1. 分段抓新时间窗的索引（每段 <1000 条；段与段按关闭日期衔接，不要重叠也不要留空）
echo <PAT> | python3 scripts/fetch_index_search.py \
    --query "is:issue is:closed repo:PowerShell/PowerShell closed:<A>..<B>" \
    --out data/issues_index_<A>_<B>.json
# 2. 用 PAT 走 API 抓新时间窗的详情与完整评论（--index/--out 指定新文件；token 从 stdin 读，不落盘）
echo <PAT> | python3 scripts/fetch_api.py --index data/issues_index_<A>_<B>.json \
    --out data/issues_raw_api_<A>_<B>.json
# 3b. 抓新时间窗的 timeline events（必抓项，与详情同一份 token；断点续跑靠 --out 文件本身）
echo <PAT> | python3 scripts/fetch_timeline.py --index data/issues_index_<A>_<B>.json \
    --out data/issues_timeline_api_<A>_<B>.json
# 3c. 抓新时间窗的 reactions（每条评论的点赞数；断点续跑靠 --out 文件本身）
echo <PAT> | python3 scripts/fetch_reactions.py --src data/issues_raw_api_<A>_<B>.json \
    --out data/comment_reactions_<A>_<B>.json
# 3d. 找新时间窗的引用 PR（搜索 API 按 issue 号找；默认查 KB 里 resolved 的 issue +
#     索引里带 Resolution-Fixed 标签的 issue；新窗口如需限定范围，用 --issues 传 issue 号 JSON 列表）
echo <PAT> | python3 scripts/fetch_pr_refs.py \
    --out data/issues_pr_refs_api_<A>_<B>.json
# 3e. 查新时间窗的 GraphQL cross-references（预期仍为空，阴性结果留档；默认查的集合与 3d 相同）
echo <PAT> | python3 scripts/fetch_crossrefs.py \
    --out data/issues_crossrefs_api_<A>_<B>.json
# 注：3c–3e 是核查用的辅助数据，不影响抽取；但要完整复现 raw data 就都要抓。
# 3f. 按需核查关闭 PR（不是批量步骤，不必对新窗口全量跑）：抽取或复核中某条记录的
#     resolved 状态需要确认"到底是哪个 PR 修掉的、何时合入的"，才对那几个 issue 号跑一次；
#     何时触发见 docs/DESIGN.md 附录 C.3 的核查触发规则（只看最后一次关闭）
# echo <PAT> | python3 scripts/fetch_closer.py --numbers <N1>,<N2> \
#     --out data/issues_closer_api_<A>_<B>.json
# 4. 切片（每片 100 个 issue；--src/--outdir 可指向新时间窗的文件）
python3 scripts/split_api.py --src data/issues_raw_api_<A>_<B>.json \
    --outdir data/api_slices_<A>_<B> 100
# 5. 抽取：按 docs/DESIGN.md 第 3、4 章的记录格式与置信度规则，
#    对每个分片抽取 knowledge record，写入 data/knowledge_batch_<窗>_N.json，
#    再合并进 data/knowledge_base.json（去重 key：record_id）
# 6. 重新生成 MVP 页并重跑评估（build_mvp.py 默认合并 data/ 下全部
#    issues_index*.json，多窗口的索引页一次生成；--index 可指定文件）
.venv/bin/python scripts/build_mvp.py
.venv/bin/python scripts/eval_bm25.py
```

中断后续跑：`fetch_api.py`、`fetch_timeline.py`、`fetch_reactions.py`、`fetch_pr_refs.py`、`fetch_crossrefs.py`、`fetch_closer.py` 与 `fetch_index_search.py` 都是断点续跑的，
重跑同一条命令会自动跳过已完成的部分（checkpoint 在 `data/checkpoint_*.json`；timeline、reactions、PR 引用、cross-references 靠 `--out` 文件本身续跑；`fetch_timeline.py` 的 `timeline_skipped.json` 写在 `--out` 同目录，因此把 `--out` 放 `data/generated/` 时 skip 文件也在那里）。

## 数据格式要点

- `issues_raw_api.json`（本地中间产物，重抓后才有）：每条一个 issue，
  字段含 `number, title, body（Markdown 原文）, labels, state, state_reason,
  author, created_at, closed_at, url, comments[]`，
  每条评论含 `author, author_association, is_maintainer, created_at, url, body`。
- `knowledge_base.json`：active 合并库（7,880 条），每条记录含
  `record_id（PS-<issue号>-<序号>）, issue_number,
  issue_title, issue_url, type（answer / workaround / design_decision / root_cause /
  known_limitation / troubleshooting）, summary, detail, status, confidence（high/medium/low）,
  confidence_reason, sources[]（作者 + 评论链接 + 是否 maintainer）, labels, closed_at,
  timeline_fully_covered`。记录的 `summary/detail` 为英文（保留原文术语与代码）。
- 抽取规则见 `docs/DESIGN.md` 第 3、4 章；评估方法见第 6 章。

## 已知局限（截至 2026-12-25）

- 评估只测检索是否命中 issue/记录，不测答案内容的忠实度；Faithfulness / 引用准确率
  仍需人工抽检。
- 正式评估集（60 条）与向量扩展集（49 条）均由实现者编写，不是盲测；结论只代表这两个集合。
- 旧 57/60、旧 vector/rerank 结论仅对应清理前 2,028 条知识库，见
  `VECTOR_RESULT_OLD_2026-11-30.md` / `RERANK_RESULT_OLD_2026-12-17.md`。
- 当前生产仍以 combined BM25 smoke baseline 131/159 为基线；global rerank 是已验证候选，
  不是已上线路径。硬拒答仍不成立。
- merged active KB 覆盖 6,174 个 issue；历史 2023–2026 窗口仍有 314 个零记录 issue。8 个 issue 各缺 1–2 条已被删除的
  评论，46 个 issue 零评论；这些缺口不影响检索代码，但影响“全量”表述。
- 前端为薄静态页，不嵌入 KB；检索由 FastAPI 单例 `RetrievalEngine` 提供。
  MCP Server、反馈入口与搜索统计仍未实现。
- 原始抓取语料（正文、评论、timeline）已删除，重抓需要只读 PAT；见下方复用手册。
