# PowerShell GitHub Issue 知识库：设计文档

- **项目**：PowerShell Issue 知识库（PowerShell Knowledge Base，简称 PS-KB）
- **目标仓库**：`PowerShell/PowerShell`
- **版本**：v0.5（2026-12-22 清理已退役的采集说明）
- **日期**：2026-11-26 初稿；2026-12-22 更新
- **范围（MVP）**：2023-11-27 至 2026-11-26 之间已关闭的 issue
- **已验证规模**：该时间窗内已关闭 issue 共 **1627 个（不含 PR）**；当前开放 issue 约 **1696 个**（第三方统计口径，截至 2026-11-26 前后）
- **状态说明**：本文数字只采用上述已验证数字；凡未实测的量（如平均 token 数、抽取耗时、检索准确率）一律标注为「待实测」，不做编造。

> **定位修正（2026-11-27）**：本库的首要用途已由"新 issue 的 duplicate triage"改为**"查已有答案"**——给定一个新问题，返回已有的答案、绕法或定论。原因是库只收已关闭 issue，查重只能在已关闭的里面查，而真正的 duplicate triage 需要开放 issue 语料；且 PowerShell 仓库已有 similar-issues-ai bot 做纯粹的重复 issue 上报。本文中 UC-1、§1.2 目标 2、§5 评估指标里"duplicate triage"相关表述，应按"已解答检查"理解：返回的是"最可能相关的已有答案"而非"疑似重复的旧 issue"。MVP 页面已同步改名（"新 issue 去重检查"→"新问题查答案"）。

---

## 1. 目标、非目标、用例与成功标准

### 1.1 问题陈述

`PowerShell/PowerShell` 的 issue 中沉淀了大量有价值的知识：已解答的问题、未修复 issue 的 workaround、以及“为什么这样设计”的 design decision 解释。但这些知识散落在长讨论串里，GitHub 原生搜索只能按关键词匹配，无法做到“按问题语义找答案、按决策理由找依据、按新 issue 找重复旧 issue”。本项目要把这些散落的知识抽取出来，建成结构化、可检索、可引用的知识库。

### 1.2 目标

1. **建立知识库**：把 MVP 范围内的 1627 个已关闭 issue 变成结构化的 `knowledge_record`，每条记录都有明确类型、置信度和可回链的出处。
2. **服务 duplicate triage**：给定一个新 issue，能返回最可能重复的旧 issue 候选，并给出重复理由和出处链接。
3. **服务问答与研究**：给定一个自然语言问题，能返回有引用支撑的答案，区分“已解决”“有 workaround”“已知限制”“设计如此”四种结论。
4. **可维护**：支持增量更新（新关闭的 issue 能进入库），支持纠错（一条记录被推翻时能标记过时，而不是静默保留）。

### 1.3 非目标（MVP 不做）

- 不做 PowerShell 代码本身的检索（不索引源码仓库的 `.cs` / `.ps1` 文件）。
- 不做自动关闭、自动回复、自动打 label 等写操作；triage 机器人只做“建议”，最终判断留给人。
- 不做全仓库历史（2016 年以来的全部 issue）一次性全量；MVP 只做 3 年窗内的 1627 个。
- 不做 GraphRAG、多跳图推理和 Agentic triage（见第 8 章，作为后续演进）。
- 不做微调（fine-tuning）：知识更新靠检索与抽取，不靠把知识烧进模型权重；微调也不解决“必须引用具体 issue 号”的要求。

### 1.4 用例

| 编号 | 用例 | 输入 | 输出 | 关键要求 |
|---|---|---|---|---|
| UC-1 | **Duplicate triage** | 新 issue 标题 + 正文（可选：报错文本、复现步骤、版本） | Top-k 候选旧 issue，每条含相似度/理由、状态、关闭方式、链接 | 宁可少报，不可把不相关的旧 issue 说成重复；必须能区分“同一问题”与“症状相似但根因不同” |
| UC-2 | **问答** | 自然语言问题，如“`Get-ChildItem` 在某场景下为什么报错？” | 一段答案 + 引用列表（issue 号 + 评论出处）+ 结论类型（已解决 / workaround / 已知限制 / 设计如此） | 每个事实断言都要有引用；答不出时明确说“库中未找到”，不编造 |
| UC-3 | **设计决策查询** | 自然语言问题，如“为什么 PowerShell 不支持某某行为？” | 决策摘要、理由、决策者/定性评论出处、是否仍有效、是否被后续 issue 推翻 | 必须区分 maintainer 的定性回答与社区猜测；被推翻的决策要标注 `superseded` |

### 1.5 成功标准（MVP 验收口径）

成功标准分两档：**必须达到**与**争取达到**。第一轮基线已完成（2026-11-30：正式评估 57/60，Recall@5 0.98、MRR 0.88）；下列条目中尚未测量的项仍标注「待实测」。

- **覆盖**：两个窗口合计 12,386 个目标 issue 已全部采集；active KB 为 7,880 条记录，
  覆盖 6,174 个 issue（窗口索引零重叠；统计与合并见 `docs/PROGRESS.md`）。
- **可引用**：100% 的 `knowledge_record` 都有可回链的出处（issue 号 + 评论定位）；抽检中引用指向错误 issue / 错误评论的比例应趋近于 0。
- **Duplicate triage**：在 50–100 条测试集上，Precision@5 与 Recall@5 均优于“只用 GitHub 关键词搜索”的基线（当前正式集 duplicate 25/25 通过；Precision@5 与困难负例误报率尚未由脚本统计）。
- **问答**：引用支撑率（Faithfulness，见 6.2）达到可接受水平；过时答案占比（返回了已被推翻的结论）应趋近于 0。
- **可用性**：一次查询端到端延迟在可接受范围（具体阈值待实测后定，以 P50/P95 记录为准）。

---

## 2. 总体架构

### 2.1 分层图（文字描述）

```
┌─────────────────────────────────────────────────────────────────┐
│  用户 / 调用方                                                    │
│  - 人：Web 问答界面 / CLI 查询                                    │
│  - 机器：MCP 客户端（AI 助手调用） / GitHub triage 机器人（设想）  │
└──────────────────────────────┬──────────────────────────────────┘
                               │ 自然语言问题 / 新 issue 文本
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│  服务层（Service Layer）                                          │
│  - 查询 API：/search /ask /duplicates                            │
│  - MCP Server：把上述能力暴露为工具（search_kb / ask_kb /        │
│    find_duplicates），供 AI 助手调用                               │
│  - Triage 建议器（设想）：新 issue 触发时生成候选重复列表，        │
│    只评论建议，不自动关闭                                         │
│  - 引用强制：所有回答必须附出处，缺引用则拒绝输出事实断言           │
└──────────────────────────────┬──────────────────────────────────┘
                               │ 检索请求（含过滤条件）
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│  索引层（Index / Retrieval Layer）                                │
│  - 当前：BM25（内存索引，标题 + 正文分字段；scripts/bm25.py）      │
│  - 实验：BGE-M3 向量（data/generated/vectors_bge_m3.npz）+ RRF 融合          │
│  - 元数据过滤：type / status / confidence / labels / closed_at     │
│  - Reranker：2026-12-25 global hybrid rerank 为候选；未接入生产       │
│  - 当前没有向量库：7,880 条规模下仍可先用内存暴力余弦评估（见 3.8、D2）│
└──────────────────────────────┬──────────────────────────────────┘
                               │ knowledge_record（+ 实验向量）
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│  清洗与知识抽取层（Cleaning & Extraction Layer）                   │
│  - 清洗：规范化正文、去模板样板、去机器人噪声、去重、语言识别        │
│  - 结构化抽取：LLM 按第 4 章规则抽取 knowledge_record             │
│  - 去噪：区分 maintainer 定性 vs 社区猜测；识别过时 / 被推翻结论    │
│  - 人工抽检：抽样复核抽取质量，错误回流修正                        │
└──────────────────────────────┬──────────────────────────────────┘
                               │ 清洗后 issue + 评论 + 抽取记录
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│  原始存储层（Raw Store）                                          │
│  - issues_index_*.json：按时间窗划分的 issue 索引（进 git）       │
│  - knowledge_base.json：抽取后的知识记录，金标准（进 git，见 3.3）  │
│  - issues_raw_api.json / timeline / reactions：本地中间产物，可重抓 │
│  - 向量：data/generated/vectors_bge_m3.npz（实验 sidecar，不进 git，见 3.8）  │
└──────────────────────────────┬──────────────────────────────────┘
                               │ 采集请求
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│  采集层（Ingestion Layer）                                        │
│  - 首选：GitHub REST / GraphQL（需只读 PAT，5000 次/小时）         │
│  - 采集一律走 GitHub API（用户提供只读 PAT，见 2.2）                  │
│  - 增量同步：按 updated_at / closed_at 增量拉取，幂等写入           │
└─────────────────────────────────────────────────────────────────┘
```

数据只向一个方向流动：采集 → 原始语料 → 抽取 → `knowledge_base.json` → BM25 / 向量索引 → 服务。任何一层重跑都不应破坏上游原始数据；抽取与索引都可以从原始快照重建。

### 2.2 采集层：现状约束与策略

**已验证的约束（直接采用，不重新猜测）：**

- 本机未登录 GitHub；匿名 REST API 在共享出口 IP 上已被限流，返回 403 `rate limit exceeded`。
- 当前采集走 GitHub REST + Search API（需只读 PAT，5,000 次/小时）；GraphQL 只用于 `ClosedEvent.closer` 等 REST 给不出的字段（见下）。

**采集策略（2026-11-29 起，用户决定：抓取信息都走 API，由用户提供 PAT）：**

- 索引用 `scripts/fetch_index_search.py`（Search API）建；
- 详情、正文与评论用 `scripts/fetch_api.py`（REST）抓；
- timeline 用 `scripts/fetch_timeline.py`；
- GraphQL 只用于 `ClosedEvent.closer` 这类 REST 给不出的字段（脚本 `scripts/fetch_closer.py`）。

**采集范围界定：**

- 只采 issue，不采 PR 本体；PR 号只作为正文/评论中的引用或 `sources[].url` 出现，当前没有独立的 `links` 表。
- 时间窗以 `closed_at` 落在 2023-11-27 至 2026-11-26 为准；`created_at` 可以早于窗口。
- 状态只取 `closed`；`open` 的 issue 不进入 MVP 知识库（避免把未定论的问题当成知识）。
- **timeline events 是标准采集内容（2026-11-27 用户决定）**：每个 issue 除正文、评论外，必须抓取 timeline（`GET /repos/{owner}/{repo}/issues/{n}/timeline`，脚本 `scripts/fetch_timeline.py`，结果存 `data/issues_timeline_api.json`）。timeline 给出：`closed` 事件（谁关的、何时关的、关过几次——812 个 issue 至少被 stale-bot 关过一次，161 个 issue 被 reopen 过）、`labeled`/`unlabeled` 历史（Resolution-Fixed 何时加上）、`marked_as_duplicate`（31 个）、`referenced` 事件（221 条，均为 commit 引用，带 commit_url）。
  - **重要更正（2026-11-27 19:24、19:28 两次核实）**：REST timeline **不返回 `cross-referenced` 事件**——全量 31,909 条 events 里 0 条；GraphQL `timelineItems` 同样不返回 `CrossReferencedEvent`（#26277 不加过滤的 17 个节点里 0 条）。网页时间线里看到的"daxian-dbw referenced this issue in #26291"在两个公开 timeline 接口里都不存在。引用关系只存在于 PR 侧（`PR #26291.closingIssuesReferences` 证实指向 #26277）。因此 PR 交叉引用须走**搜索 API**（`q=<issue 号> type:pr`，脚本 `scripts/fetch_pr_refs.py`，结果存 `data/issues_pr_refs_api.json`；限额 30 次/分钟，390 个 issue 约 15 分钟；搜索按词匹配，可能返回仅提及而非修复的 PR，须对照 body 与 merged_at 判定）。#26277 的修复 PR #26291 就是搜索 API 找到的。新时间窗复用抓取时，timeline 与正文/评论/reactions 同为必抓项；核查修复 PR 时再补搜索 API 的引用 PR 清单。

### 2.3 技术选型（MVP 推荐，允许替换）

选型原则：1627 个 issue 是小规模语料，优先选“本地能跑、能重跑、成本低”的方案，不上重型分布式组件。

| 层 | MVP 推荐 | 备注 |
|---|---|---|
| 关系存储 | **JSON 文件**：`issues_index*.json` + `knowledge_base.json` | 当前实现；7,880 条仍以 JSON 为金标准（D1）；备份就是 git + 复制文件 |
| 向量存储 | **无向量库**：`data/generated/vectors_bge_m3.npz` + 内存暴力余弦 | 当前实现（D2）；FAISS / Chroma / Qdrant 只在规模暴涨或需要服务端并发时再考虑 |
| BM25 | `scripts/bm25.py` 现建内存索引；MVP 页内 JS 同逻辑 | Okapi BM25，k1=1.2、b=0.75，标题/正文分字段；见 5.2 |
| Embedding 模型 | **BGE-M3（旧结果已测，2026-12-25 已复测）** | 选型标准是扩展评估集上的 Recall@5 / MRR 与拒答信号；旧 2,028 条结果见 `docs/VECTOR_RESULT_OLD_2026-11-30.md`，当前 7,880 条结果见 `docs/RERANK_RESULT_2026-12-25.md` |
| Reranker | Global hybrid rerank 为当前候选；issue-locked 为低延迟备选 | 7,880 条复测：formal 58/60、extended 37/49、historical 50/50；candidate_top=20；旧结论见 `RERANK_RESULT_OLD_2026-12-17.md`，新结论见 `docs/RERANK_RESULT_2026-12-25.md` |
| LLM 抽取 | 待实测后选型 | 选型标准是抽取准确率与成本；prompt 见第 4 章 |
| 服务 | 当前是静态 MVP 页；后端 FastAPI 待定 | MCP Server 与 FastAPI 共用同一检索核心（见 PROGRESS 待办 2） |

以上凡写“待实测”的，均指“在 100 个样本上跑完再定”，不先拍板。

---

## 3. 数据模型

> **实现口径（2026-11-30）**：本章以仓库里实际进 git 的 JSON 文件为准。
> 原设计稿的 `issues` / `comments` / `knowledge_records` / `links` /
> `embeddings` 五张关系表没有落地；当前实现是“JSON 文件 + 内存索引”，
> 决策见 `docs/PROGRESS.md` 的 D1/D2。未落地的字段与表在 3.9 集中列出；
> 检索、评估、抽取与合并程序不得依赖它们。

### 3.1 文件与规模

当前知识库由两个核心 JSON 数据文件、两个评估集、一个规则文件，以及 `data/generated/` 目录（仅 README 进 git）组成：

| 文件 | 进 git | 大小 | 作用 | 主要使用者 |
|---|---|---|---|---|
| `data/issues_index_2023-2026.json` | 是 | 0.9 MB | 1,627 个已关闭 issue 的索引（不含正文） | `build_mvp.py`、`fetch_api.py`、`fetch_timeline.py`、`fetch_pr_refs.py`、`fetch_crossrefs.py`、`build_timeline_review.py` |
| `data/knowledge_base.json` | 是 | ~15 MB | 7,880 条合并知识记录，**active 金标准** | `bm25.py`、`eval_bm25.py`、`eval_vector.py`、`build_mvp.py`、`embed_bge_m3.py` |
| `data/knowledge_base_2016-2023.json` | 是 | ~12 MB | 5,859 条清理后历史分区归档 | 审计、回滚、分区重建 |
| `data/author_weights.json` | 是 | 9 KB | 冻结的作者权重规则；**没有脚本读取**，供抽取/核查查阅 | 人工、抽取模型 |
| `data/eval.json` | 是 | 31 KB | 统一评估集：combined 159；formal/extended/historical 为诊断分项 | `eval_bm25.py`、`eval_vector.py`、`eval_rerank.py` |
| `data/generated/README.md` | 是 | 3 KB | 本地生成物清单、格式与重建命令 | 人工查阅 |
| `data/generated/eval_bm25_result.json` | 否 | 约 12 KB | 正式评估输出 | 人工查阅 |
| `data/generated/vectors_bge_m3.npz` | 否 | 约 8.5 MB | 向量 sidecar（实验阶段） | `eval_vector.py` |
| `data/generated/eval_vector_result.json` | 否 | 约 69 KB | 正式集 BM25 / 向量 / 混合对照结果 | 人工查阅 |
| `data/generated/eval_vector_ext_result.json` | 否 | 约 71 KB | 扩展集对照结果 | 人工查阅 |
| `data/issues_raw_api.json`、`data/issues_timeline_api.json`、`data/comment_reactions*.json`、`data/api_slices/` | 否 | — | 抓取与抽取的本地中间产物；2026-11-29 已删，可重抓 | `split_api.py`、抽取、核查 |

**当前规模（从上面两个 JSON 直接计算）**：

- 两个窗口索引合计 12,386 个 issue；active KB：7,880 条记录，覆盖 6,174 个 issue。
- 每 issue 记录数：1 条 720 个、2 条 480 个、3 条 104 个、4 条 9 个。
- 记录类型：`workaround` 511、`root_cause` 464、`answer` 435、`design_decision` 424、`known_limitation` 141、`troubleshooting` 53。
- 状态：`workaround_available` 557、`known_limitation` 493、`resolved` 418、`by_design` 355、`not_planned` 205。
- 置信度：`high` 1,619、`medium` 284、`low` 125。

**通用约定**：

- UTF-8 编码；时间字段一律是 UTC ISO 8601 字符串（如 `2025-10-23T23:19:56Z`），原样保存，不转成本地时区，也不解析成其它格式回写。
- 记录只通过 `scripts/merge_batches.py` 增量合并；修正走脚本与 git 历史。**没有** `is_superseded` 之类的逻辑删除字段。
- JSON 的键顺序不是契约；**字段集合与语义是契约**。当前每条记录恰好 14 个键，不允许可选键。
- `knowledge_base.json` 按 `record_id` 的**字典序**排列（不是按 issue 号数值序）；程序不要依赖文件中的插入顺序。

### 3.2 `issues_index_*.json`（按时间窗的 issue 索引）

一行一个 issue，当前 1,627 条，按 `number` 升序。索引不含正文与评论；正文/评论在本地原始语料里，见 3.7。

| 字段 | 类型 | 说明 |
|---|---|---|
| `number` | int | GitHub issue 号，主键；URL 为 `https://github.com/PowerShell/PowerShell/issues/<number>` |
| `title` | string | issue 原标题；保留 GitHub 原样，可能有尾随空格（如 #12784） |
| `labels` | string[] | label 名数组，原样保存；311 条为空数组 |
| `author` | string | 提问者 GitHub 登录名 |
| `state` | string | 当前全为 `REPO_ISSUE_STATE_CLOSED`（GraphQL 枚举串） |
| `state_reason` | string | 关闭原因（GraphQL 枚举串）：`REPO_ISSUE_STATE_REASON_COMPLETED` 1,480、`REPO_ISSUE_STATE_REASON_NOT_PLANNED` 90、`REPO_ISSUE_STATE_REASON_DUPLICATE` 57 |
| `created_at` | string | 创建时间，UTC ISO 8601 |
| `updated_at` | string | 最后更新时间，UTC ISO 8601 |
| `closed_at` | string | 关闭时间，UTC ISO 8601；当前范围 `2023-11-27T05:50:25Z` 至 `2026-11-25T14:44:21Z` |
| `comment_count` | int | 归一化评论数：`comment_count_raw` 为 `null` 时补 0 |
| `comment_count_raw` | int \| null | 列表页返回的原值；46 条为 `null` |
| `url` | string | issue URL |

**口径说明**：

- `comment_count` 与 `comment_count_raw` 的差异只在“原值为 `null`”的 46 条（归一化为 0），两条字段各自汇总都是 **11,597**。早期 `issues_raw_api.json` 抓取报告的是 **11,588 条评论**；两者差 9 条，原始语料已删除，无法回溯，引用评论总数时必须注明口径。
- 一个时间窗一个索引文件；抓新窗口时用
  `--out data/issues_index_<窗口>.json`，不要把不同窗口的数据混入当前窗口文件。
- `build_mvp.py` 会合并 `data/issues_index*.json`，按 `number` 去重（后读入的文件胜），因此多窗口的索引页可以一次生成。

### 3.3 `knowledge_base.json`（知识库本体）

7,880 条记录，覆盖 6,174 个 issue；按 `record_id` 字典序排列。**每条记录严格 14 个字段**：

| 字段 | 类型 | 说明 |
|---|---|---|
| `record_id` | string | 主键，格式 `PS-<issue_number>-<seq>`，如 `PS-9284-1`；`seq` 从 1 开始、不补零、按 issue 内顺序编；全库唯一 |
| `issue_number` | int | 所属 issue 号；必须存在于对应的 `issues_index_*.json` |
| `issue_title` | string | 抽取时的 issue 标题（GitHub 原文，不翻译）；尾随空格会被去掉，当前与索引有 3 条仅尾部空格差异（#12784） |
| `issue_url` | string | issue URL，`https://github.com/PowerShell/PowerShell/issues/<number>` |
| `type` | string | 记录类型枚举，见 3.4；**不是** `record_type` |
| `summary` | string | 英文结构化摘要，1–5 句：什么问题 / 什么结论 / 适用条件；不得编造 |
| `detail` | string | 英文细节：复现要点、命令/代码、参数、版本差异；保留原文代码；当前无空值 |
| `status` | string | 记录结论的状态枚举，见 3.4；**不是** issue 的关闭状态 |
| `confidence` | string | `high` / `medium` / `low`，见 3.4 |
| `confidence_reason` | string | 英文一句话理由，说明为什么是该置信度；可能引用已核对合入的 PR |
| `sources` | object[] | 出处数组，1–6 条，见 3.5；**不允许为空** |
| `labels` | string[] | 所属 issue 的 label 数组；可能为空（282 条记录为空） |
| `closed_at` | string | 所属 issue 的关闭时间，UTC ISO 8601；与索引一致 |
| `timeline_fully_covered` | boolean | **历史遗留字段**：原 HTML 抓取时代标记 issue 页面内嵌 timeline 的评论窗口是否覆盖全部评论，不是 REST timeline events 的完整性，也不表示修复 PR 已合入。REST `fetch_api.py` 接管后恒写 `true`；当前 active KB 7,880 条全为 `true`。详见下方“历史遗留字段说明”。 |

**字段语义要点**：

- 没有 `title` 字段；要展示标题用 `issue_title`。没有 `id` 字段；主键是 `record_id`。
- `summary` / `detail` / `confidence_reason` 为英文；`issue_title` 与对应 `issues_index_*.json` 的 `title` 照抄原文。
- `status` 回答“这条记录的结论现在是什么状态”，不是“这个 issue 修好没有”；同一 issue 的不同记录可以有不同的 `status`。
- `type` 与 `status` 是独立维度，不能互相推导；例如 `answer` 记录可以是 `resolved`、`by_design` 或 `known_limitation`。
- 当前 JSON **没有**原设计稿里的 `applies_to`、`versions_affected`、`versions_fixed`、`is_superseded`、`superseded_by`、`superseded_reason`、`source_comment_id`、`source_location`、`citation`、`citation_url`、`citation_note`、`extracted_by`、`extracted_at`、`extraction_model`、`review_status`、`reviewed_by`、`reviewed_at`、`embedding_status`。程序不得读取或写入这些字段；完整清单见 3.9。

**历史遗留字段说明（2026-12-24）**：

- 该字段来自 2026-11-28 初版（`d4795d2`）的 HTML 抓取方案。初版 `scripts/fetch_issues.py` 以 `len(comments) >= issue.totalCommentsCount` 计算它；同提交的 `data/fetch_report.md` 说明：HTML 详情页只内嵌 `timelineItems` / `backTimelineItems` 两个评论窗口，合并后仍可能缺中间评论，该字段标记的是**评论是否抓全**，不是 REST `/issues/{n}/timeline` 的事件是否完整。`scripts/build_mvp.py` 中 `timeline_fully_covered === false` 时的提示“该 issue 中间评论未完全抓取”也延续了这个原义。
- HTML 抓取退役后，`scripts/fetch_api.py` 用 `/issues/{n}/comments` 分页取全部评论，这个窗口缺失问题不再存在，字段遂固定写 `true`，并被抽取原样复制进 KB。它不用于判断修复 PR 是否合入：PR 证据来自 `status` / `sources` / `confidence_reason`、timeline 的 `closed` / `labeled` 事件、GraphQL `ClosedEvent.closer`（`scripts/fetch_closer.py`）和 PR 搜索（`scripts/fetch_pr_refs.py`）；它也不参与 BM25/向量/评估。
- 现状：active KB 7,880 条全为 `true`，实际是常量。2026-12-23 fact-check 曾把它当作 REST timeline events 完整性来读，属于语义误读，切勿按此使用。清理方向：移除该字段，或改名/重定义为只表示评论覆盖；若需要 REST timeline events 完整性，应另设经独立验证的字段。见 `docs/PROGRESS.md` 的低优先级待办。

**示例（截断）**：

```json
{
 "record_id": "PS-9284-1",
 "issue_number": 9284,
 "issue_title": "ConvertTo-Csv / Export-Csv do not create valid CSV with new-lines and double-quotes",
 "issue_url": "https://github.com/PowerShell/PowerShell/issues/9284",
 "type": "workaround",
 "summary": "Read the file with Get-Content -Raw (without -Raw, newlines are stripped before ConvertFrom-Csv) and use ConvertTo-Csv -UseQuotes AsNeeded; the CSV round-trip then works.",
 "detail": "...",
 "status": "resolved",
 "confidence": "high",
 "confidence_reason": "Contributor lselden demonstrated the correct read pattern; reporter jsnape explicitly confirms 'this works just fine' and closes the issue.",
 "sources": [
  {"author": "lselden", "author_association": "CONTRIBUTOR", "is_maintainer": false,
   "url": "https://github.com/PowerShell/PowerShell/issues/9284#issuecomment-861629289"},
  {"author": "jsnape", "author_association": "NONE", "is_maintainer": false,
   "url": "https://github.com/PowerShell/PowerShell/issues/9284#issuecomment-2118752245"}
 ],
 "labels": ["Issue-Enhancement", "WG-Cmdlets", "Resolution-Answered"],
 "closed_at": "2024-05-20T00:19:06Z",
 "timeline_fully_covered": true
}
```

### 3.4 类型、状态与置信度（实际枚举）

**`type` 枚举**（6 值，当前计数见 3.1）：

| 类型 | 定义 | 何时抽取 | 不抽取的情况 |
|---|---|---|---|
| `answer` | 对提问的直接、被确认的答案 | maintainer / 受信任 contributor / 提问者确认“这解决了我的问题”；或答案被后续评论引用为结论 | 只有猜测、无人确认的回答 |
| `workaround` | 未修复问题时的绕过方法 | 明确给出可操作步骤，且有人反馈有效或 maintainer 认可 | 只说“可以试试 X”但无人验证的随口建议 |
| `design_decision` | “为什么这样设计 / 为什么不改”的决策与理由 | maintainer 明确表态 by design / won't fix 并给出理由，或 WG 结论 | 社区用户猜测的设计意图 |
| `root_cause` | 问题的根本原因分析 | 有人（最好是 maintainer 或 PR 描述）讲清根因 | 只描述现象、未讲根因 |
| `known_limitation` | 已知限制：当前版本做不到、且短期不打算修 | maintainer 承认限制，或多个 issue 反复出现同一限制 | 一次性的、未被确认的抱怨 |
| `troubleshooting` | 可复用的排查 / 诊断步骤 | 给出排查路径（看什么日志、试哪个参数、如何缩小范围） | 只针对提问者个人环境的个案排查 |

**`status` 枚举**（5 值；当前数据中**没有** `unresolved`）：

| 状态 | 含义 |
|---|---|
| `resolved` | 问题已修复/已解决，或设计决策已定论 |
| `workaround_available` | 问题本身未修复，但有可用的绕过方法 |
| `by_design` | 设计如此，不打算改 |
| `known_limitation` | 已知限制，当前版本做不到 |
| `not_planned` | 明确不计划处理（含 not planned 关闭） |

**`confidence` 判定**（满足其一取最高项）：

| 置信度 | 条件 |
|---|---|
| `high` | maintainer（`OWNER` / `MEMBER` / `COLLABORATOR`）或按附录 C 受信任的 contributor 明确确认；或结论由关闭 issue 的已合入 PR 印证；或提问者明确确认他人给出的答案解决了问题；或结论由官方 Microsoft Learn 产品文档直接支持（见 3.5.1，仍须保留本 issue 的历史 source） |
| `medium` | 多名非 maintainer 用户一致反馈有效但无 maintainer 背书；或结论来自单一 maintainer 但表述简略；或 contributor 提出但串内未验证的 workaround |
| `low` | 只有单人、单次、未经验证的说法；或评论本身用“可能 / 试试 / 我猜”等不确定表述；或来源是机器人/模板评论 |

低置信度记录不删除，但检索时默认降权，问答时不作为唯一依据。`confidence_reason` 必须写明依据；当前 active KB 7,880 条均非空。

### 3.5 `sources`（出处数组）

`sources` 是记录里唯一的引用结构；没有单独的 `citation` / `citation_url` 字段。

| 键 | 类型 | 说明 |
|---|---|---|
| `author` | string | 评论/正文作者 GitHub 登录名；官方文档 source 固定为 `Microsoft Learn` |
| `author_association` | string | GitHub 原始关联：`OWNER` / `MEMBER` / `COLLABORATOR` / `CONTRIBUTOR` / `NONE` |
| `is_maintainer` | boolean | 展示用布尔标志；抽取时按 `author_association` 与 `author_weights.json` 的规则判定并写入，运行时不再重算 |
| `url` | string | 出处链接；可能是评论级（`#issuecomment-...`）、issue 级、修复 PR（`/pull/<n>`），或官方 Microsoft Learn 产品文档（见 3.5.1） |

当前全库共 3,583 条 source：评论级 3,365 条、issue 级 213 条、修复 PR 4 条、官方文档 1 条；每条记录 1–6 条（1 条 813、2 条 939、3 条 225、4 条 40、5 条 9、6 条 2）。`author_association` 分布：`CONTRIBUTOR` 1,195、`NONE` 1,020、`COLLABORATOR` 893、`MEMBER` 475。

**重要提醒**：`is_maintainer` **不是** `author_association` 的纯函数。当前有少量人工调整：受信任的非 maintainer（如 sdwheeler、lzybkr）标 `true`，部分 `COLLABORATOR`（如 theJasonHelmick、kilasuit、jborean93）标 `false`。需要权威身份判定时，以 `author_association` + `data/author_weights.json` + 附录 C 为准，不要把 `is_maintainer` 当唯一依据。

引用规则：任何对外输出（问答答案、候选理由）必须原样携带至少一个 `sources[].url`；不允许只写 issue 号不给链接，也不允许编造 issue 号或评论 URL。机器人（`[bot]`）不作为 source；合并脚本会拒绝 bot 来源。

#### 3.5.1 官方产品文档来源（2026-12-05 用户确认）

允许把 **Microsoft Learn 上的官方 PowerShell 产品文档**作为 source，用于记录当前安装方式、版本支持状态、支持生命周期等可由官方文档直接确认的事实。它不是 issue 讨论的替代品，而是“当前状态”的补充来源。

适用范围仅限：

- `learn.microsoft.com` 上的 PowerShell 文档、PowerShell release notes、PowerShell Support Lifecycle；
- 页面必须直接支持记录中的具体陈述，且记录要写明适用版本/日期；
- 不接受博客、论坛、第三方站点或未注明维护者的文档。

来源对象格式：

```json
{
  "author": "Microsoft Learn",
  "author_association": "NONE",
  "is_maintainer": false,
  "url": "https://learn.microsoft.com/..."
}
```

约束：

- 每条记录仍须至少保留一条本 issue/评论/修复 PR 的 source；官方文档不能单独替代历史上下文，只能补充当前状态。
- `confidence_reason` 必须写明“官方文档 + 哪一句/哪一节”，并保留版本/日期；不能只写“docs says so”。
- 文档来源计入 1–6 条 source 上限。
- 官方文档可以支持 `high`，但只用于文档直接陈述的当前事实；不能用它推断 issue 历史上未确认的根因或设计意图。

### 3.6 `record_id`、排序与合并

- 格式固定为 `PS-<issue_number>-<seq>`：`PS-` 是前缀，`issue_number` 是十进制 issue 号，`seq` 从 1 开始、不补零。例：`PS-9284-1`、`PS-10002-2`。
- `record_id` 全库唯一；不同时间窗的记录因 issue 号不同而天然不冲突。
- 一个 issue 可以有 0–5 条记录；0 条时没有单独的“抽取日志”文件，原因记录在核查报告或 git 历史里（例如正文为空、纯 bot 关闭、无结论）。
- 合并用 `scripts/merge_batches.py`：以现有 `knowledge_base.json` 为基底，新批次按 `record_id` upsert；内容冲突默认保留 KB 版，必须用 `--update <record_id>`（或 `--update-from <文件>`）显式覆盖。脚本会校验唯一性、14 字段、无空来源、无 bot 来源。
- **不要手工改 `knowledge_base.json`**；修正必须通过脚本并留下 git 历史。`knowledge_base.json` 是金标准，原始语料只是抽取的输入与核查证据（见 3.7）。

### 3.7 原始语料与派生链

```text
data/issues_index_2023-2026.json
  → fetch_api.py / fetch_timeline.py / fetch_reactions.py（需只读 PAT）
  → data/issues_raw_api.json、data/issues_timeline_api.json、data/comment_reactions*.json（本地，不进 git）
  → split_api.py → data/api_slices/*.json
  → LLM 抽取 → data/knowledge_batch_*.json
  → merge_batches.py → data/knowledge_base.json（金标准）
  → bm25.py / eval_bm25.py / embed_bge_m3.py / build_mvp.py
```

- 原始语料是**脚本中间产物**，不是知识库的一部分；当前本机已删除，需要时用脚本重抓（需 PAT）或从 Release 快照包 `raw-data-2026-11-26` 恢复。
- 评论只存在于原始语料中；`knowledge_base.json` 没有 `comments` 表。记录通过 `sources[].url` 回链到具体评论、issue 或修复 PR。
- 没有 `links` 表：issue 之间的 duplicate / related 关系没有结构化存储。索引里的 `state_reason` 只标出 57 个 duplicate 关闭事件，**不包含**它重复指向哪个 issue；评估集的 duplicate 期望 issue 是人工选定的。
- 没有单独的抽取日志、审核记录或 embedding 状态表；这些信息只在报告、脚本输出与 git 历史中。

### 3.8 向量 sidecar（实验阶段）

向量不是 `knowledge_base.json` 的字段，而是独立的 `.npz` 文件：

| 键 | 类型 | 说明 |
|---|---|---|
| `vectors` | float32 `(N, 1024)` | 每条记录一个向量，已 L2 归一化（点积即余弦） |
| `record_ids` | string `(N,)` | 与 `vectors` 行一一对应；顺序按生成时的 KB 顺序 |
| `model` | string | 模型名，如 `BAAI/bge-m3` |

- 由 `scripts/embed_bge_m3.py` 生成；当前是**一条记录一个向量**，文本为 `issue_title + "\n" + summary + "\n" + detail`，不切 chunk（见 5.1）。
- 不进 git（`.gitignore` 排除 `data/generated/*`，只保留 `data/generated/README.md`）；约 8.5 MB，可随时重算。
- `eval_vector.py` 加载时会按 `record_id` 把向量行对齐到 KB 顺序；KB 里有记录缺失就报错退出，避免用旧向量错配记录。
- 当前没有向量库（FAISS / Chroma / Qdrant），检索先沿用内存暴力余弦方案；7,880 条
  合并后的性能与内存基线需要重新实测（D2）。

### 3.9 原设计稿中未落地的字段与表

以下内容只存在于早期设计稿或后续规划，**当前 JSON 没有**；程序不得依赖：

- 表：`issues`、`comments`、`knowledge_records`、`links`、`embeddings`（当前是 3.1 的 JSON 文件）。
- issue 级字段：`body_markdown`、`body_empty`、`author_type`、`milestone`、`closed_by_login`、`reaction_plus1`、`linked_pr_numbers`、`duplicate_of`、`source`、`raw_snapshot_path`、`ingested_at`、`last_synced_at`。
- 记录级字段：`record_type`、`title`、`applies_to`、`versions_affected`、`versions_fixed`、`is_superseded`、`superseded_by`、`superseded_reason`、`source_comment_id`、`source_location`、`citation`、`citation_url`、`citation_note`、`extracted_by`、`extracted_at`、`extraction_model`、`review_status`、`reviewed_by`、`reviewed_at`、`embedding_status`。
- 评论级字段与 `comments` 表整体未落地；评论只出现在原始语料里。
- `links` 关系（`duplicate_of` / `closes` 等）未落地；只有索引的 `state_reason` 与记录正文中的文字线索。

这些字段若要重新引入，必须先改 JSON schema、`merge_batches.py` 的校验、所有读取方（BM25、评估、MVP、向量脚本）和本文档，不能只改一处。

### 3.10 不变式与校验

当前数据满足以下条件（写入/合并时应继续保证）：

1. 每条记录恰好 14 个键，键名与 3.3 完全一致；没有 `null` 的 `summary` / `detail` / `confidence_reason`。
2. `record_id` 全库唯一，且每个 issue 的序号从 1 开始连续。
3. 每个 `issue_number` 都能在对应 `issues_index_*.json` 找到；`issue_url` 与 `number` 对应。
4. `sources` 非空；每条 source 有 `author` 与 `url`；没有 bot 来源；`url` 指向本仓库的 issue、评论或 PR（当前有 4 条 source 指向修复 PR）。
5. `labels` 是所属 issue labels 的子集；`closed_at` 与索引一致；`issue_title` 与索引一致（当前 3 条 #12784 仅尾随空格差异）。
6. 文件按 `record_id` 字典序排列。
7. `timeline_fully_covered` 是历史遗留的评论覆盖字段（原 HTML `timelineItems` 窗口），当前 active KB 7,880 条均为 `true`；它不表示 REST timeline events 完整性，不参与决策，也不得作为修复 PR 已合入证据。清理见 §3.3。

已知道的轻微不一致（不是 schema 违约，但使用时要留意）：#12784 的 3 条标题尾随空格；`comment_count_raw` 有 46 个 `null`；`is_maintainer` 有少量人工调整；索引评论总数 11,597 与早期 raw 报告的 11,588 差 9 条（原始语料已删，无法回溯）。

---

## 4. 抽取流程

### 4.1 总流程

```
原始 issue + 全部评论
  → 清洗（4.2）
  → 线索分类：哪些评论是“定性”的，哪些是“猜测”（4.3）
  → LLM 抽取 knowledge_record（4.4）
  → 规则校验：字段完整性、引用存在性、去重（4.5）
  → 人工抽检（4.6）→ `merge_batches.py` → `knowledge_base.json`
```

向量不是入库步骤：`embed_bge_m3.py` 在实验阶段从 `knowledge_base.json` 生成 `vectors_bge_m3.npz`（见 3.8、5.1），不改变 14 字段 schema。

抽取是“每 issue 一次”的批处理，不是查询时实时抽取。查询只读已抽取好的记录。

### 4.2 清洗与去噪（规则层，LLM 之前）

按顺序执行，清洗结果要可复现（同一快照、同一规则，输出一致）：

1. **规范化正文**：使用 REST API 返回的 Markdown `body`；保留代码块、链接、引用块，统一空白与标题层级；去掉模板残片。
2. **去模板样板**：去掉 issue 模板中的引导语（如“请填写以下信息”类占位文本）；只去掉模板原文，不去掉用户填写的内容。
3. **去机器人噪声**：标记 bot 评论（如 stale bot、label bot）；机器人评论不作为知识来源，但保留在原始语料 `issues_raw_api.json` 中备查（原始语料不进 KB，见 3.7）。
4. **去重复**：同一用户短时间内重复发送的相同内容只保留一条；引用他人全文的“+1”式评论只保留其“赞同”信号，不作为独立知识。
5. **语言与长度**：记录主要语言（中/英）；正文过短（只有标题、无正文、无评论）时在抽取日志/核查记录中标注，不强行抽取；当前 KB 没有 `body_empty` 字段。
6. **时间线还原**：按 `created_at` 排序评论；标注“关闭前最后一条 maintainer 评论”，这是判断结论是否被后续推翻的关键位置。

### 4.3 区分 maintainer 定性回答与社区猜测

这是本项目抽取质量的核心，规则如下：

- **身份判定**：以评论的 GitHub `author_association` 为准：`OWNER` / `MEMBER` 为 maintainer；`COLLABORATOR` / `CONTRIBUTOR` 按附录 C 的规则加权；`NONE` 为普通用户。抽取结果写进 `sources[].author_association` 与 `sources[].is_maintainer`；后者是展示用标志，存在少量人工调整（见 3.5），不能替代身份判定。
- **定性信号**（出现即高权重）：
  - maintainer 说“by design”“won't fix”“expected behavior”“this is fixed in …”；
  - maintainer 贴出 PR 链接并说明“fixed by #…”；
  - 提问者回复“works / solved / thanks, that fixed it”。
- **猜测信号**（出现即降权）：
  - “maybe”“try”“I guess”“可能是”“试试”等不确定表述；
  - 只有一个人提过、无人回应、无人验证的方案；
  - 与 maintainer 后续表态矛盾的早期猜测。
- **处理原则**：猜测不直接丢弃，而是抽成 `low` 置信度记录或不抽取；绝不把猜测写成 `high` 置信度的 `answer`。

### 4.4 LLM 抽取 Prompt 设计要点

Prompt 不直接贴完整文本（模型与版本待实测后定），但必须包含以下要点，缺一不可：

1. **角色与任务**：你是 PowerShell issue 知识抽取器；输入是一个 issue 的标题、正文与全部评论（按时间排序，带作者身份标注）；输出是 0 到多条 14 字段记录的 JSON 数组。
2. **只许用来源**：所有字段内容必须来自输入文本；不许补全版本、不许推断根因、不许把猜测写成结论；来源没提的信息不填、不猜，不许编造。唯一例外是 3.5.1 的官方文档：可以用它补充/修正“当前安装方式、支持状态、生命周期”等当前事实，但必须保留本 issue source 并在 `confidence_reason` 说明。
3. **类型先行**：先判断每条结论属于 3.4 中的哪种 `type`，再写 `summary`；类型错了整条记录就错了。
4. **出处强制**：每条记录必须填 `sources`，其中至少一条是本 issue/评论/修复 PR URL；官方 Microsoft Learn 文档只能作为追加的当前状态 source（见 3.5.1）。没有明确出处的结论不输出。
5. **冲突与时效**：若讨论串中有“后来被推翻”“新版本已改”的表态，把当前有效结论单独成条，旧结论不要重复输出；在 `confidence_reason` 中写明依据。当前 schema 没有 `is_superseded` 字段，不要输出它。
6. **输出格式**：严格 JSON 数组；字段名与 3.3 一致，多余字段不输出；无法抽取时输出 `[]`，不要输出解释性文字。
7. **去重**：同一 issue 内重复出现的同一结论只输出一次，取表述最完整、出处最权威的那一条。

**抽取输入的组装方式**：

- 按时间顺序拼接：标题、正文、各条评论（带 `author`、`author_association`、`created_at`）。
- 机器人评论只给一句话摘要（“stale bot 于某日标记为 stale”），不给全文，避免污染。
- 超长讨论串的处理方式待实测：先按“标题+正文+ maintainer 评论 + 提问者确认评论”做摘要输入，若效果不足再考虑分段抽取后合并。

### 4.5 规则校验（LLM 之后，入库之前）

每条 LLM 输出的记录必须通过以下校验，否则退回重抽或丢弃并记日志：

- 字段完整性：14 个键齐全；`record_id`、`issue_number`、`issue_title`、`issue_url`、`type`、`summary`、`detail`、`status`、`confidence`、`confidence_reason`、`sources`、`labels`、`closed_at`、`timeline_fully_covered` 均存在；`type` / `status` / `confidence` 在 3.4 的枚举内。
- 引用存在性：`sources` 非空；每个 `sources[].url` 必须指向本 issue（issue URL 或本 issue 的评论锚点）、修复本 issue 的 PR，或 `learn.microsoft.com` 的官方 PowerShell 产品文档（见 3.5.1）；每条记录至少有一条本 issue/PR source；跨 issue 的讨论只能出现在 `detail` 的“另见”中，不能作为主出处；不允许 bot 来源。
- 去重：同一 issue 内 `summary` 高度相似的记录只保留一条（相似度阈值待实测）。
- 冲突检测：同一 issue 内两条 `high` 记录结论矛盾时，标记为待人工复核，不自动入库。

### 4.6 人工抽检流程

- 每批抽取完成后，按类型分层随机抽检（抽检比例待实测后定，建议首批不低于 10%）。
- 抽检检查项：类型是否正确、摘要是否忠实于来源、版本是否被编造、引用是否指向正确评论、是否漏掉了 discussion 中更重要的结论。
- 抽检发现的系统性错误（如某类 prompt 误判）要回流到 prompt 或规则层修正，并重跑受影响的 issue，而不是只改单条记录。
- 抽检结果记录在核查报告、脚本输出与 git 历史中；当前 14 字段 schema 没有 `review_status` / `reviewed_by` / `reviewed_at` 字段（见 3.9）。

### 4.7 版本与时效标注

- 当前 schema 没有 `versions_affected` / `versions_fixed` 字段；来源明确提到版本时，写进 `summary` / `detail` / `confidence_reason` 的正文，不单列字段、不按 issue 创建时间推断。
- 记录的“有效性”以 `closed_at` 与讨论串最后一条 maintainer 评论的时间为准；不要用“当前最新 PowerShell 版本”去反推旧 issue 的结论是否仍有效，除非有来源说明。
- 增量更新时，若一个已入库的 issue 被 reopen 或新增了推翻性评论，要重新抽取，用 `merge_batches.py --update <record_id>` 覆盖或新增记录；当前没有 `is_superseded` 字段，旧结论的去留由人工裁决，并在 `confidence_reason` 写明时效，不能把旧结论继续标成 `high` 当当前结论输出。
- 若官方文档明确说明旧安装方式已被新版本取代（例如 macOS PKG 自 2026-05 起 notarized/signed），可以把该记录改写为 `resolved` 的当前答案；保留本 issue 的历史 source，并新增官方文档 source（见 3.5.1）。不要保留已明确不推荐的旧绕过步骤。

---

## 5. 检索设计

### 5.1 检索单元与分块

**当前实现（2026-11-29）：一条记录 = 一个检索单元，不切 chunk。**

- BM25：标题字段 = `issue_title`；正文字段 = `summary + " " + detail`（见 `scripts/bm25.py`）。
- 向量实验：一条记录一个向量，文本 = `issue_title + "\n" + summary + "\n" + detail`（见 `scripts/embed_bge_m3.py`）。当前最长记录约 443 token，远低于 BGE-M3 的 8,192 上下文，不需要切分。
- 不直接对 issue 原文做固定长度切块（会把问题、猜测、结论切混）；代码片段保留在 `detail`。

原设计的 1–3 chunk 方案**尚未实现**，只作为后续优化：

| chunk 类型 | 内容 | 用途 |
|---|---|---|
| `title_summary` | `issue_title` + `summary` | 默认检索单元；duplicate 检测与问答都先查它 |
| `detail` | `detail` 全文 | 需要细节时召回；如 workaround 的具体步骤 |
| `qa_pair` | 用 `issue_title` 改写成问句 + `summary` 作答 | 提升问答场景的召回（问题与答案的表述更接近） |

如果记录级向量在扩展评估集上不够，再按上表切分。每个检索单元实际可携带的元数据只有 14 字段里的：`record_id`、`type`、`status`、`confidence`、`issue_number`、`labels`、`closed_at`；没有 `is_superseded`、`versions_affected` 等字段（见 3.9）。

### 5.2 混合检索

- **两路并行**：
  - BM25 路：对记录文本做关键词检索；擅长 cmdlet 名、报错文本、参数名、错误代码等精确词。
  - 向量路：对记录文本的 embedding 做语义检索；擅长“换个说法问同一个问题”。
- **为什么必须混合**：纯向量检索在精确术语上容易漏，纯关键词检索在换说法时容易漏；PowerShell issue 两类查询都很多。
- **元数据过滤先行**：检索前先按过滤条件缩小候选集（见 5.4），再做排序，不要先排后滤。
- 当前生产检索只有 BM25；向量与混合是实验模式（`eval_vector.py`），不是线上路径。

### 5.3 RRF 融合与排序

- 两路各取 Top-N（实验默认 50），用 Reciprocal Rank Fusion（RRF）合并成一个候选集。
- RRF 公式为标准形式：`score(d) = Σ 1 / (k + rank(d))`，其中 `k` 为常数（实验默认 60）；未出现在某一路的记录在该路得分为 0。
- 向量实验在 RRF 后直接取 Top-5，**没有 reranker**。
- 全局 rerank（2026-12-01）：RRF Top-20 → `BAAI/bge-reranker-v2-m3` → Top-5，
  正式集 58/60（MRR 0.923 → 0.980），但扩展集可回答题 35/35 → 33/35；
  **不接入**。
- issue-locked rerank（2026-12-01）：RRF 锁定前 5 个 issue，CE 只在同 issue 内
  选记录；扩展集可回答题保持 35/35，记录级 35/35，记录级 MRR 0.700 → 0.829，
  CPU 延迟约 1.0 秒。`#23197` 的过期 7.4 workaround 已清理，root_cause 保留。
  作为下一轮候选，暂不生产。
- 后续可选优化：type/confidence 过滤、比较轻量 reranker、按分数边界触发；
  是否上线仍以合并/审计后的评估集数据为准。

### 5.4 元数据过滤

检索时支持以下过滤（均为可选，组合使用；字段以 3.3 的实际 schema 为准）：

- `type`：如只查 `design_decision` 或只查 `workaround`。
- `status`：如只查 `resolved` / `workaround_available`；当前数据没有 `unresolved` 状态。
- `confidence`：问答默认只用 `high` / `medium`；`low` 仅在无其他结果时作为补充，并明确标注低置信度。
- `labels`：按 issue 的 label 过滤，如 `Issue-Bug`、`Issue-Enhancement`。
- `closed_at`：按时间窗过滤；默认不限，但允许用户指定“只看近 2 年的结论”。
- `issue_number`：按 issue 号精确取该 issue 的全部记录（后端/CLI 可用；当前 MVP 页没有该过滤 UI）。

当前**没有** `is_superseded`、`versions_affected` 过滤；这两项是原设计稿的内容，若要支持必须先扩展 schema（见 3.9）。

### 5.5 引用强制规则（服务层）

- **问答**：答案中的每个事实断言后必须跟 `sources[].url`（或 `issue_url`）；没有引用的断言不输出；若检索结果为空或置信度不足，回答“知识库中未找到相关结论”，并给出最接近的候选（标注为“可能相关，未确认”）。
- **Duplicate triage**：每个候选必须给出理由（“标题相似 / 报错相同 / 根因相同”三选一或多选）与出处链接；不许只给一个 issue 号不给理由。
- **禁止行为**：模型不许凭空编造 issue 号；不许把 `low` 置信度记录说成已确认结论；当前没有 `is_superseded` 字段，旧结论是否仍有效必须在 `confidence_reason` 或人工复核中说明，不能把已过时的记录当当前结论输出。
- **输出格式**：问答输出固定结构：结论（1 句）→ 依据（2–5 句，带引用）→ 适用条件/版本 → 另见（相关 issue 链接）。

---

## 6. 评估方法

### 6.1 测试集

当前有一个统一评估文件，按 `split` 分层，**不要混用分数**：

| 文件 / split | 规模 | 用途 | 是否验收门 |
|---|---:|---|---|
| `data/eval.json` / `combined` | 159 条 | 当前完整评测视图；同时输出三个 split 分项 | **是**；7,880 条 BM25 baseline 为 131/159，Dockerfile / `eval_bm25.py` 以此为 smoke check |
| `data/eval.json` / `extended` | 49 条 | 诊断集：paraphrase_qa 17、exact_term 8、paraphrase_decision 10、abstain_far 8、abstain_near 6 | 否；只用于判断向量 / reranker 是否值得继续 |

统一 case 字段：`id`、`split`、`kind`（`duplicate` / `qa` / `decision` / `abstain`）、
`category`、`query`、`expected`（期望 issue 号；abstain 为 `null`）、
`expected_record_id`（记录级诊断，formal 为 `null`）、`note`。
formal 的 `category` 当前等于 `kind`；formal 没有记录级标签，不凭空补。
- 通过规则（两套一致）：`expected` 出现在 Top-5 记录所属 issue 中即通过；abstain 的旧规则是“无命中或 Top-1 的 `confidence` 为 `low`”，但它不是可靠的拒答指标，真正的判据见 6.2 的余弦分布。

建设方法：

- **Duplicate**：取已关闭的 duplicate issue，用标题+正文改写查询；期望 issue 是人工选定的主 issue。当前没有 `links` 表，不能靠 `duplicate_of` 自动生成。
- **问答 / 设计决策**：从 KB 记录反向出题；扩展集刻意让 paraphrase 题避开记录原词，exact_term 题保留 cmdlet/参数/报错原文作为对照。
- **Abstain**：只表示“KB 里没有答案”，不表示“现实中不支持”。扩展集的 14 条是基于旧 2,028 条窗口逐条核对的；合并后的 7,880 条 active KB 必须重新评估这些 abstain case。
- 测试集与抽取/检索开发隔离：出题时不要用测试 query 去调 prompt 或参数；正式集一旦冻结，不得为了通过而改题。

### 6.2 指标定义

**检索（当前脚本能直接算的）**：

- `passed`：期望 issue 出现在 Top-5 的 case 数。
- `Recall@5`：可回答 case 中命中的比例。
- `MRR`：期望 issue 在 Top-5 中的平均倒数排名（未命中记 0）。
- 记录级（仅扩展集有 `expected_record_id`）：期望**记录**是否在 Top-5，以及记录级 Recall@5 / MRR；用于区分“命中同一 issue 的兄弟记录”和“命中正确结论”。
- 分类指标：按 `kind` 与 `category` 分别统计；扩展集的重点是 paraphrase 与 exact_term 的对比，以及 BM25 漏掉但向量/混合找回的 case。

**拒答信号**：

- 对每条 abstain case 取 Top-1 向量余弦，与可回答 case 的 Top-1 余弦分布比较。
- `separation = 可回答 Top-1 最小值 − abstain Top-1 最大值`；`> 0` 表示存在完美阈值，`≤ 0` 表示有重叠。
- 同时报告按 `abstain_far` / `abstain_near` 分组的分数，以及扫描阈值得到的 `best_threshold`（最大化 balanced accuracy，并报告 accuracy、可回答通过率、abstain 通过率）。
- 仅当拒答分数明显低于可回答分数、且阈值在正式集与扩展集上都稳定时，才认为拒答可做。

**答案质量（人工抽检，不由脚本算）**：

- `Faithfulness`（引用支撑率）：答案中的事实断言有多少能被所附 `sources[].url` 支撑；逐句判定“支撑 / 部分支撑 / 不支撑”。
- `引用准确率`：所附引用是否指向正确的 issue/评论/PR（错指即为 0）。
- `过时答案占比`：当前没有 `is_superseded` 字段，无法自动统计；靠人工看 `confidence_reason` / 讨论串时效，发现旧结论冒充当前结论即记为缺陷。
- `拒答率`：库中无答案时是否正确说“未找到”，而不是编造答案。

**Duplicate 检测**：

- 当前正式集的 25 条 duplicate 只按“期望主 issue 是否进 Top-5”计分；`Precision@k` 与困难负例误报率尚未由脚本统计，需要人工抽检 Top-5 候选的理由。
- 没有 `links` 表，duplicate 链（A→B→C）无法自动解析；评估时以人工指定的主 issue 为准。

所有指标都要同时报告“基线”与“当前”：基线是 BM25（必要时加 GitHub 关键词搜索），当前候选是 vector / hybrid / global hybrid rerank（未接入生产）；没有基线对比的提升数字不作为验收依据。

### 6.3 评估流程

1. **冻结 `eval.json` 的版本**；combined 是主评测，split 只用于诊断；变更 case 需保留旧结果。
2. **跑 BM25 基线**：7,880 条 active KB 下，`scripts/eval_bm25.py`
   默认评估 combined 159（当前 131/159）并报告三个 split；
   `scripts/eval_vector.py --mode bm25` 必须复现总分与分项。
3. **跑向量 / 混合**：先编码（`embed_bge_m3.py`），再跑两套集：
   - 正式集：`--split formal --out data/generated/eval_vector_result.json`；
   - 扩展集：`--split extended --out data/generated/eval_vector_ext_result.json`。
4. **判定**：看 combined 159 的 issue/record 指标与三个 split 分项，
   重点关注是否提升整体检索、是否造成旧 split 回退、拒答信号是否稳定。
   不再以 formal 单集分数单独决定方案。
5. **错误分析**：把失败分类为“检索没召回 / 召回但排序错 / 抽取结论就错 / 引用指错 / 拒答阈值不可分”，按类别定下一轮优化；不要用调测试集的方式掩盖问题。
6. **回归**：每次改模型、改文本拼装、改 chunk、改 RRF 参数后，都重跑正式集 + 扩展集；正式集下降即回滚。

向量首轮结果（2026-11-30）见 `docs/VECTOR_RESULT_OLD_2026-11-30.md`：正式集向量 57/60、混合 58/60，
扩展集混合可回答题 35/35，`#9284` 已找回，精确术语 8/8 未退化；但扩展集
拒答 separation −0.132，硬拒答不成立。

Reranker 结果（2026-12-01）见 `docs/RERANK_RESULT_OLD_2026-12-17.md`：全局 rerank 正式集
58/60、MRR 0.923 → 0.980，但扩展集可回答题 35/35 → 33/35，不接入；
issue-locked rerank 保持 35/35、记录级 35/35、记录级 MRR 0.700 → 0.829，作为下一轮候选。
2026-12-25 对 7,880 条重新验证后，global hybrid rerank 在 formal 58/60、
extended 37/49、historical 50/50，优于 issue-locked；仍未接入生产，见
`docs/RERANK_RESULT_2026-12-25.md`。
生产仍保持 BM25，混合检索作为下一轮候选，不接入“Top-1 余弦低就拒答”。

### 6.4 人工抽检流程（与 4.6 衔接）

- 抽检人：至少 1 名熟悉 PowerShell 的复核人；能看到原始 issue 链接，可随时点回原文核对。
- 抽检记录：当前 14 字段 schema 没有 `review_status` 字段（见 3.9）；抽检结论记在核查报告、脚本输出与 git 历史中，不写进 KB。
- 抽检发现的系统性错误要形成“错误模式清单”，回流到第 4 章的 prompt 或规则层。

---

## 7. MVP 范围、全量扩展路线图与成本估算

### 7.1 MVP 范围与现状

| 项 | MVP 现状 |
|---|---|
| Issue 范围 | 2023-11-27 至 2026-11-26 已关闭的 **1,627 个** issue（不含 PR；索引 `data/issues_index_2023-2026.json`） |
| 采集方式 | Search API 建索引 + REST API 抓正文/评论/timeline（需只读 PAT；见 2.2） |
| 抽取 | 2023–2026 窗口：1,627 个 issue 已跑 LLM 抽取，原产出 2,028 条；2016–2023 窗口另产出 7,802 条；清理、去重、合并后的 active KB 为 7,880 条 / 6,174 issue |
| 索引 | 当前生产是 BM25（`scripts/bm25.py` + MVP 页内 JS）；向量与 RRF 混合是实验模式；issue-locked reranker 是候选、未上线 |
| 服务 | 静态 MVP 页已上线；FastAPI 后端 / MCP Server 待定（PROGRESS 待办 2） |
| 评估 | 当前 combined 159 条：BM25 131/159、vector 139/159、hybrid 139/159、global rerank 145/159；formal BM25 54/60 |
| 不做 | GraphRAG、Agentic triage、自动关闭/回复、源码检索、微调 |

MVP 的交付物：本设计文档 + 可运行的采集/抽取/索引/查询流水线 + 评估报告 + 一份“已知问题清单”。

### 7.2 全量扩展路线图

| 阶段 | 范围 | 触发条件 |
|---|---|---|
| MVP | 3 年窗 1627 个已关闭 issue | 本次实施 |
| 扩展 1：时间扩展 | 再往前扩 2–3 年（具体数量待实测：先查该窗口的已关闭 issue 数再定） | MVP 评估达标，且抽取成本可接受 |
| 扩展 2：开放 issue | 纳入当前开放的约 1696 个 issue，但标记为“未定论”，只做 duplicate 候选，不做问答的知识来源 | 有明确的“未定论”隔离机制后 |
| 扩展 3：关联仓库 | PowerShell-RFC（设计文档）、PowerShell-Docs（文档）作为补充来源 | 设计决策查询的测试集显示 RFC 覆盖不足时 |
| 扩展 4：增量同步 | 每日/每周增量同步新关闭的 issue；被 reopen 的 issue 触发重抽 | MVP 流水线稳定运行后 |
| 扩展 5：能力扩展 | GraphRAG、Agentic triage（见第 8 章） | 有明确的多跳/多步需求且 MVP 指标已稳定 |

扩展时不推翻 MVP 的数据模型；新增来源若需要新字段，必须先扩展 14 字段 schema，并同步改 `merge_batches.py`、BM25、评估、MVP 与向量脚本（见 3.9），不能只改一处。

### 7.3 成本估算（方法，不编造数字）

1627 个 issue 的量级很小，成本结构是：**embedding 便宜，LLM 抽取是主要成本**。具体估算必须先跑样本再外推，方法如下：

1. **先跑 100 个样本**：随机抽 100 个 issue，跑完整抽取，记录：平均输入 token/issue、平均输出 token/issue、平均耗时/issue、抽取失败率。
2. **外推公式**：`全量成本 ≈ 样本平均成本 × 1627 / 100`；同时给出上下界（用样本的 P50 与 P90 各算一遍）。
3. **分项列出**：
   - Embedding 成本：当前一条记录一个向量（见 5.1），按记录数 × 单价；若未来切 chunk，再乘每记录 chunk 数。
   - LLM 抽取成本：按输入 + 输出 token × 单价；是主要成本项。
   - Reranker / 查询成本：按查询量估；MVP 查询量小，可忽略或按实测记录。
   - 存储与运维成本：JSON 文件 + 本地 `.npz`，MVP 阶段可视为接近 0（本地磁盘 + git）。
4. **在样本跑完前，不给出全量总价**：任何“全量约 $X”的数字在样本实测前都是编造，一律标注「待实测」。
5. **成本控制手段**：抽取输入先做摘要（见 4.4）；超长讨论串分段抽取；低价值 issue（如纯机器人关闭、无正文）跳过 LLM，只记日志。

### 7.4 风险与缓解

| 风险 | 影响 | 缓解 |
|---|---|---|
| **噪音**：讨论串中有大量猜测、过时说法、无关闲聊 | 抽取出错误知识，问答误导人 | 4.3 的身份区分 + 置信度 + 人工抽检；`low` 记录默认降权 |
| **过时**：旧结论在新版本中已被推翻 | 返回过时答案 | 当前没有 `is_superseded` 字段；靠人工复核 + `confidence_reason` + 增量重抽，评估时人工统计过时答案 |
| **幻觉 issue 号**：模型编造不存在的 issue 号或错指引用 | 引用不可信，整个库失去信任 | 引用强制规则（5.5）+ 规则校验（4.5）+ 引用准确率指标（6.2） |
| **GitHub 抓取脆弱性**：API 限流、字段/权限变化 | 采集中断或数据缺失 | 只读 PAT（5,000 次/小时）；断点续跑与跳过记录；原始快照可重抓（3.7）；失败进重试队列，不静默跳过 |
| **抽取质量不稳定**：LLM 对同一 issue 多次抽取结果不一致 | 记录质量波动 | Prompt 固定 + 温度设低（待实测）；规则校验拦截格式错误；抽检回流修正 |
| **范围蔓延**：做到一半想加源码检索、自动回复、全历史 | MVP 做不完 | 第 1.3 节非目标为硬边界；新增需求进第 8 章或扩展路线图，不进 MVP |
| **Duplicate 误判**：症状相似但根因不同，被判成重复 | triage 给出错误建议，浪费 maintainer 时间 | 困难负例测试集（6.1）+ 理由强制输出（5.5）；机器人只给建议，不自动关闭 |

---

## 8. 后续可选演进（MVP 不做）

以下演进方向只做记录与触发条件说明，MVP 阶段不实施、不预留过度设计。

### 8.1 GraphRAG（多跳决策追溯）

- **解决的问题**：向量相似只能找到“文本相似”的 chunk，回答不了“这个决策影响了哪些功能”“这个结论后来被哪个 issue 推翻了”“A 功能的限制与 B 功能的决策有什么关系”这类多跳问题。
- **做法**：在 `knowledge_base.json` 的 14 字段记录之上建实体-关系图（实体：cmdlet、模块、版本、决策、限制；关系：影响、推翻、依赖、替代）；当前没有 `links` 表，关系需要先从正文/引用中抽取。检索时沿图遍历后再生成答案。
- **成本与代价**：建图成本高（索引成本可达普通 RAG 的数倍至数十倍，待实测）；调试面大；需要额外的图存储与查询层。
- **触发条件**：设计决策测试集（6.1）中出现一批“单条记录答不出、必须跨多条记录推理”的问题，且 MVP 的混合检索在这些题上系统性失败时，再考虑。

### 8.2 Agentic triage（多步 triage 智能体）

- **解决的问题**：triage 不是一次检索，而是一个多步过程：读新 issue → 找候选重复 → 对比复现步骤 → 判断是否同一根因 → 决定建议的 label → 生成评论草稿。
- **做法**：用 agent 编排上述步骤，每步可调用检索工具（`find_duplicates` / `ask_kb`），最后输出带理由的建议，仍由人确认后才评论。
- **成本与代价**：延迟与成本高于单次检索；调试面大；错误会在多步之间放大。
- **触发条件**：MVP 的 duplicate 检测指标稳定后，且有真实 triage 场景需要“多步判断”而非“一次召回”时，再考虑。即使做了，也只输出建议，不自动关闭、不自动评论。

### 8.3 其他可选演进

- **MCP 深度集成**：把 `search_kb` / `ask_kb` / `find_duplicates` 做成标准 MCP 工具，供更多 AI 助手调用。
- **GitHub triage 机器人**：新 issue 创建时自动触发 `find_duplicates`，在 issue 下评论候选重复列表（仅建议，需人工确认）。
- **反馈闭环**：记录用户对每条回答的“有用 / 无用 / 引用错误”反馈，回流到抽取与排序优化。
- **多仓库**：PowerShell-RFC、PowerShell-Docs 的纳入（见 7.2 扩展 3）。

以上演进均不进入 MVP；任何演进立项前，都要先有测试集数据证明 MVP 方案在该类问题上不足。

---

## 附录 A：术语表

| 术语 | 含义 |
|---|---|
| `knowledge_record` | 一条 14 字段的知识记录，见 3.3 |
| `chunk` | 原设计的检索单元；当前一条记录一个检索单元，见 5.1 |
| `RRF` | Reciprocal Rank Fusion，多路检索结果融合方法，见 5.3 |
| `reranker` | 对候选结果重排的 cross-encoder 模型，见 5.3；global hybrid rerank 为 2026-12-25 当前候选，未接入生产 |
| `maintainer` | 按附录 C 判定的高权重作者（association + 受信任名单），见 4.3 |
| `superseded` | 原设计中的“结论已被推翻”标志；当前 JSON 无此字段，靠人工复核，见 3.9 |
| `PAT` | Personal Access Token（只读），见 2.2 |

## 附录 B：待实测清单（实施时逐项填数）

> 2026-11-30 已填：正式集 BM25 **57/60**（Recall@5 0.98、MRR 0.88）；
> BGE-M3 首轮正式集向量 57/60、混合 **58/60**，扩展集混合可回答题 **35/35**，
> 但硬拒答阈值不成立。其余项仍待实测；详见 `docs/VECTOR_RESULT_OLD_2026-11-30.md`。

- [ ] 100 个样本的平均输入/输出 token、耗时、失败率（4.4、7.3）
- [ ] Embedding 模型选型（BGE-M3 vs 其他）在正式集 + 扩展集上的 Recall@5 / MRR（2.3、5.2、6.2）
- [ ] RRF 参数 `k` 与 Top-N 的取值，以及 reranker 是否接入（5.3；issue-locked 结论见 `docs/RERANK_RESULT_OLD_2026-12-17.md`）
- [ ] 超长讨论串的输入组装方式（4.4）
- [ ] 人工抽检比例（4.6）
- [ ] 查询延迟 P50/P95（1.5）
- [ ] 全量 LLM 抽取成本外推（7.3）
- [ ] 是否需要向量库（active KB 7,880 条；重跑性能与内存基线后再决定）（2.3）
- [ ] 基线（BM25 only / GitHub 关键词搜索）的 Precision@k / Recall@k（6.2、6.3）；当前 7,880 条 formal BM25 54/60；combined BM25 131/159
- [ ] 扩展评估集是否足够（当前 49 条；abstain 仅 14 条，阈值结论需更多样本复核）（6.1）
- [ ] 14 字段 schema 是否需要扩展 `is_superseded` / 版本字段（3.9）

## 附录 C：抽取权重规则（2026-11-27，用户补充要求）

机器可读版本：`data/author_weights.json`。以下规则自全量抽取起执行，样本知识库（346 条）抽取时未使用。

### C.1 谁的留言权重高

- **Maintainer 留言高权重**。判定：评论的 `author_association` 为 MEMBER / COLLABORATOR / OWNER，或作者在 maintainer 名单中。名单来源：PowerShell/PowerShell 仓库的 `docs/community/governance.md` 中的 PowerShell Committee（BrucePay、lzybkr、SteveL-MSFT、HemantMahawar、joeyaiello）、2019 年文档记载的 Repository Maintainers（daxian-dbw、TravisEz13、adityapatwardhan、iSazonov、anmenaga）。实证：已抓的 1,250 个 issue 中，25 个账号的留言带 MEMBER/COLLABORATOR association，共 2,045 / 9,061 条评论（22.6%），其中 iSazonov 582、SteveL-MSFT 317、kilasuit 195、daxian-dbw 148、TravisEz13 40。**2026-12-24 用户补充**：`rjmholt` 与 `joeyaiello` 都曾是 maintainer；无论旧评论的 `author_association` 显示为 CONTRIBUTOR 还是其他历史状态，他们的评论均按 maintainer 高权重处理。置信度规则不变：`design_decision` / `root_cause` / `answer` 只有 maintainer 确认才给 `high`。
- **Working group 总结性留言高权重，不论作者身份**。判定：留言表述 WG 结论（如 "working group"、"WG decided/agreed/reviewed"、"the Engine WG …"），或 issue 带有 WG-Reviewed / WG-Engine / WG-Cmdlets 标签且留言者为 WG 参与者。实证：1,250 个 issue 中 345 条评论提到 working group / WG-，最频繁的 WG 声音是 SeeminglyScience（55）、theJasonHelmick（37）、SteveL-MSFT（30）、kilasuit（22）、iSazonov（21）。注意 SeeminglyScience 在本仓库的留言 association 不是 MEMBER/COLLABORATOR，但他是头号 WG 声音，按行为加权、不按头衔。
- **有威望的社区用户高权重（作为 corroboration）**。用户指定两人，已核实 GitHub 用户名：Michael Clement → **mklement0**（1,250 个 issue 中 1,040 条评论，是最活跃的真人留言者）、Jordan → **jborean93**（Jordan Borean，199 条评论，且本身就是 COLLABORATOR）。2026-11-27 之前他们的留言是强佐证，但单独不能把记录推到 `high`，仍需 maintainer 确认；见下条新规则，该限制已被覆盖（两人均为 CONTRIBUTOR 身份）。
- **所有非 bot 的 contributor 均为高权重，等同 maintainer 确认**。用户 2026-11-27 决定：PowerShell 仓库里所有 contributor（GitHub `author_association` 为 CONTRIBUTOR，即向仓库贡献过代码/文档的人）的回复都是高权重，其确认可把记录推到 `high`。不包括：bot（`microsoft-github-policy-service[bot]` 虽然也是 CONTRIBUTOR 身份，但仍为零权重、永不作为来源）；也不包括 association 为 NONE 的留言者（如 rhubarb-geek-nz、237dmitry、jhoneill，仍为普通权重，除非用户另行确认）。升级的前提是该 contributor 的留言确实确认了记录的结论，只是参与讨论、提问或持反对意见的不升级。2026-11-27 起对 batch_01–10 做逐条复核，并要求后续抽取 wave 直接执行此规则。
- **带 `Resolution-Answered` 标签的 issue 是问答知识的富矿，抽取时重点检查**。用户 2026-11-27 指出：这类 issue 里包含"提问被解答"的知识。全库 1,627 个 issue 中 239 个带此标签。核查（slices 01–11）：37 个此类 issue 中 35 个已有记录，其中 20 个有 `answer` 类型记录；其余记录为 workaround / design_decision / root_cause——类型跟内容走，答案本身就是绕过方法或设计解释时不必硬写成 `answer`。2 个零记录均属合理：#20870（只有一个未经验证的"可以试试"建议）、#21211（bot 以 answered 关闭，但线程里实际没有答案）。注意：标签只是"去检查"的信号，不是答案存在的证明——bot 的 housekeeping 也会把 issue 标为 answered；零记录前必须确认线程里确实没有可引用的答案。用户 2026-11-27 再次确认：这个标签不代表一定有答案，它只是关闭状态的一种（a closure status），不是答案存在的证明。
- **评论的 👍（+1 reactions）是信号，不是分数，须由 AI 判断内容后再加权**。用户 2026-11-27 指出：有些高赞评论确实解决了问题、回答了问题，值得额外权重；另一些高赞只是代表用户情绪（"+1"、"me too"、玩笑、抱怨、站队），应被忽略甚至丢弃。规则：(a) 高赞且内容扎实的评论——给出可操作的解法/答案、有复现或验证、被提问者确认有效——可获额外权重，其确认可支撑 `high`；(b) 只有情绪、附和、玩笑、抱怨而无实质内容的评论，无论多少赞都不作为来源、不提升置信度。**数据缺口（2026-11-27 已核实）：当前全量语料 `data/issues_raw_api.json` 里完全没有 reactions 数据**——抓取脚本只存了每条评论的 author / association / body / created_at / url，11,588 条评论中 0 条带 reactions 字段。2026-11-27 用户再次提供临时只读 PAT，reactions 全量抓取已启动（`scripts/fetch_reactions.py`，逐评论调 reactions API，断点续跑，结果存 `data/comment_reactions.json`）；拿到数据后须另做一轮 reactions 复核才能执行本规则。在拿到数据之前，抽取时不得编造点赞数；只按评论内容本身判断实质还是情绪。**2026-11-27 12:06 续跑完成：11,585/11,588 条评论拿到 reactions 数据（3 条顽固跳过），复核已执行（报告已于 2026-11-29 删除，仅存于 git 历史）：升级标准为单一来源评论 +1 ≥ 5 且内容实质+有确认，9 条 medium 升 high（high 1,609→1,618），28 条候选全部逐条核对；PS-10983-3（+17）因用户此前明确决定保持 medium 而未动，待用户重新定夺。**
- **sdwheeler（Sean Wheeler，PowerShell 官方文档作者/维护者）高权重，等同 maintainer 确认**。用户 2026-11-27 确认：Sean 是值得信任的人，他的回复应是高权重。他在仓库里的 association 只是 CONTRIBUTOR（主要贡献在文档，如亲手修了 #16696 的 aka.ms 跳转），但他的确认可以把记录推到 `high`。已应用：PS-16696-1 由 medium 恢复为 high；PS-19301-3、PS-19645-1、PS-20435-1（三条由他转述的 WG 结论）由 medium 升为 high。未升级的例外：PS-15409-1（他与 maintainer iSazonov 对"流能否回绕"有实质分歧，分歧未解决，仍为 medium）；PS-16941-2（记录同时包含他验证过的 workaround 和一条未经确认的 SeeminglyScience workaround，整体仍为 medium）；PS-10983-3（workaround 仅获 maintainer 口头称赞、未经独立验证，仍为 medium）。
- **意见冲突时 maintainer 说了算**；maintainer 推翻了早期的社区结论时，记录 maintainer 的版本为当前结论，并在记录里注明被推翻的旧结论。
- **Bot 留言零权重**，永不作为 source：`microsoft-github-policy-service[bot]`（stale-issue 关闭通知）、`similar-issues-ai[bot]` 等自动化留言。
- **不按留言数量自动提拔专家**。高产但未经核实的留言者（如 rhubarb-geek-nz 361、237dmitry 326、jhoneill 208、MartinGC94 120、iRon7 97）保持普通权重，直到 maintainer 或用户确认其地位。

### C.2 Enhancement 标签的 issue 怎么处理

- 标签实名是 `Issue-Enhancement`（不是 `enhancement`），1,627 个 issue 中占 **362 个（22%）**，已抓的 1,250 个中占 302 个。
- **不直接跳过，改为最后抽取、且只抽三类记录**：`design_decision` / `known_limitation` / `workaround`；纯功能需求讨论（无结论）跳过。
- 原因（实测数据与用户预期不同）：样本知识库 346 条记录中有 **89 条（26%）来自 Issue-Enhancement 的 issue**，包括 Export-Csv 毫秒精度（#19536）、Get-ItemProperty 转换（#9552）、Get-Process -Current（#26950）这些高价值记录；其中 28 条 design_decision、23 条 workaround、20 条 answer。它们的价值主要是"为什么不做 / 拿什么代替"的知识，不是功能规格。直接跳过会丢掉样本库约四分之一，因此规则是降优先级、限记录类型，而不是排除。另有 204 个 issue 同时带 enhancement 与 WG-* 标签，这批正是 WG 决策最集中的地方。

### C.3 2026-11-27 口径澄清（用户确认）

- **提问者"确认"的界定**。§3.5 的"提问者明确回复'解决了'"只适用于提问者确认**他人**给出的答案；提问者自写自证（自己找到办法、自己说解决了，无人佐证）不能单独支撑 `high`，上限 `medium`。区分：提问者正文里直接实测的事实陈述（如精确的版本对比行为）是原始证据，可以支撑 `high`；自证"解决了"不行。先例：PS-23993-2（提问者 kborowinski 正文精确描述 7.4.3 vs 7.5.0-preview.3 的 `using namespace` 行为差异）保持 `high`；PS-27343-1/2/3、PS-27344-1/2（提问者 jshigetomi 仅在正文内分析、无讨论）保持 `medium`。同类核查先例：PS-24744-2（提问者自写自证 → medium）、PS-25114-1（"Ok, thank you" 后继续追问 ≠ 确认解决 → medium）、PS-27634-1（提问者自报 COMSPEC 原因、无独立确认 → medium）。
- **resolved 分档线**。status `resolved` 须有以下任一证据：已合入的 PR、报告者确认已修复、`Resolution-Fixed` 标签、maintainer 点名已审的 PR；只有修复方向、"请提 PR"、PR 已开但无合入确认、无标签 → `known_limitation`。区分：maintainer 本人第一人称的修复承诺（daxian-dbw 在 #26277："I will submit a fix soon"）或 maintainer 亲手实施修复并获报告者确认（daxian-dbw 在 #26713 手动更新 LTS build info 至 7.4.13，报告者确认数据已正确）与"请提 PR"、"PR 已开"不同，前者维持 `resolved`；后者即使 issue 以 completed 关闭也不算 `resolved`。已应用：PS-21083-1、PS-21021-1、PS-21095-1 由 `resolved` 改为 `known_limitation`（2026-11-27）；PS-25419-1、PS-25482-1 同口径改回（21–25 组核查）。例外（2026-11-27 PR 状态横扫）：承诺先例不适用于具名修复 PR 已核实未合入的情形——#26277 唯一提到的修复 PR #26286（Copilot 提交，正文写明 Fixes #26277）经 API 核对为 closed、未合入，串内无替代已合入 PR、无 `Resolution-Fixed` 标签、无报告者确认，故 PS-26277-1 改回 `known_limitation`；承诺本身不等于修复已落地。更正（2026-11-27 同日）：全仓库 PR 搜索发现 #26291（正文写明 'Fix #26277'）已于 2025-10-23 合入（另有 backport #26487 于 2025-12-05 合入），故 PS-26277-1 恢复 resolved。教训：串内提到的 PR 不是全部证据——修复 PR 可能只出现在 issue 时间线或跨引用里，核查应用全仓库搜索（q=issue 号 + type:pr）兜底，而不能只看串内提到的 PR。
- **Enhancement 已实现例外**。C.2 的"只抽 `design_decision` / `known_limitation` / `workaround`"限制本意是拦纯功能请求讨论；Enhancement issue 若已实现并以 `Resolution-Fixed` 关闭，允许抽 `answer` 类记录。先例：PS-24081-1（BuildDownloader 已发布，`Resolution-Fixed`；记录类型由 `workaround` 改为 `answer`）。
- **Contributor 未验证的 workaround**。contributor 自己提出、串内无人验证的 workaround 不能推 `high`，上限 `medium`——提议不等于确认；用户定的 contributor 规则说的是 contributor"确认"可推 `high`，确认的对象须是他人的结论或其实测验证。已应用：PS-25735-2、PS-25769-3、PS-25836-2 由 `high` 降为 `medium`（2026-11-27）；PS-12544-2（SeeminglyScience 提出、无 maintainer 确认）保持 `medium`。
- **引用到的 issue / PR 可作为状态核查的额外上下文，但结论只能来自本串**。抽取与核查只读本 issue 的正文与评论；但当记录的 status 取决于一个被引用的 PR（如"will be fixed by PR #xxx"），应当顺着引用去核对该 PR 的实际状态（merged / open / closed 未合入），而不是只看串内有没有合入证据——串内没有不等于没修掉。查到的只限事实性状态（是否合入、何时合入），不得把另一串里的讨论、结论、说法搬进本条记录（教训：PS-26204-1 把相邻 issue #26238 的 maintainer 表态写进 #26204）。先例：PS-26458-1——串内只有提问者一句话展望，曾按"串内无证据"被改回 `known_limitation`；用户 2026-11-27 指出 PR #26457 确实修掉了它，核对 PR 确认 merged（2025-11-17，merge commit 77f1d99568），恢复 `resolved`。
- **裸 `#N` 须按引用实际所属的仓库核对，禁止一律按 PowerShell/PowerShell 查（2026-11-27 PR 状态横扫教训）**。记录正文里的 `#N` 可能属于别的仓库：#829 实为 PowerShell-Docker PR、#11184 实为 MicrosoftDocs/PowerShell-Docs PR、#103551 实为 dotnet/runtime#103551、#186064/#231998/#232947 实为 microsoft/winget-pkgs、#251326 实为 Homebrew/homebrew-cask、#113/#115 实为 PowerShell-Native 的 issue；按本仓库查到的 404/未合入状态是误查，不代表修复 PR 未合入。裁决一律以记录原文与串原文写明的仓库为准。
- **候选提取会漏掉只在 confidence_reason / detail / 评论里出现的引用（2026-11-27 PR 状态横扫教训）**。PS-25362-1 的真正修复 PR #25438 只出现在 detail 与串内评论中，未进 121 个核对引用；只看核对表会误判。核查须把 confidence_reason、detail 与评论里的引用都纳入候选。
- **串内未提修复 PR 时，不得把"未提及"写成结论（2026-11-27 timeline/PR 复核教训）**。6 条记录都写着"实现/修复 PR 编号未在串内提及"，搜索 API 逐一找到了正文写明 Fix #N 的已合入 PR——这是抽取的系统性盲点，不是"无修复"的证据。措辞上只写"串内未提及"，不写"无已合入修复 PR"之类的否定结论；是否 resolved 仍按分档线与核查触发规则判定。
- **status 核查：timeline 与修复 PR 发现渠道互补，缺一不可（2026-11-27 用户决定；2026-11-27 19:24 更正；2026-11-28 再更正）**。判断一条记录的 status 是否为 `resolved`，证据来自三个渠道，互相补位、不可互相替代：(a) 串内证据（正文与评论：报告者确认、maintainer 表述、引用的 PR 号）；(b) timeline 证据（`closed` 事件的关闭者与时间、标签历史、是否被 stale-bot 关闭、是否重复关闭）；(c) 修复 PR 的发现渠道：**搜索 API**（按 issue 号搜 `type:pr`，找正文写明 "Fix #N" 的已合入 PR；关键词搜索只作候选线索，需人工确认关联后才能采用）。**注意：REST timeline 给不出 (c)**——REST `closed` 事件只有关闭者与时间，`commit_id`/`commit_url` 全为空（2026-11-28 核实：全库 1,814 个 closed 事件，0 个带 commit 信息；#26277 的 closed 事件只有 daxian-dbw + 2025-10-23T23:19:56Z），`cross-referenced` 事件也全量 0 条。但 **GraphQL `ClosedEvent.closer` 是更直接的渠道（2026-11-28 用户给临时 PAT 实测通过）**：按 schema，`closer` 即触发关闭的对象（`Commit | PullRequest`），正是网页上"daxian-dbw closed in #26291"的来源；2026-11-27 只查了 `CrossReferencedEvent`、从未查过 `closer` 字段，"GraphQL 也没有"的结论下得太窄，特此更正。实测三例均与搜索 API 此前的结论一致：#26277→#26291（MERGED，合入比关闭早 1 秒）、#27969→#28141（MERGED，早 1 秒）、#14054→#25497（MERGED；该 issue 有两次关闭，首次为 stale-bot、closer 为 null，以最后一次关闭为准）。故 (c) 优先走 `closer`（一次 GraphQL 可批量多个 issue，批量脚本 `scripts/fetch_closer.py`，2026-11-28 写成并实测通过：#26277/#27969/#14054 三例复现，#14054 两次关闭中首次 closer 为 null、末次为准；验证脚本 `scripts/test_closer.py`），搜索 API 退为兜底（无显式关联的情形仍需它）。**批量截断教训（2026-11-28 晚）**：`fetch_closer.py` 初版用 20 条一批查询时，GitHub 悄悄丢 timeline 节点——51 条里 5 条的 closer 是错的（#10002、#16874 丢了后来的带修复 PR 关闭，#19742、#20222、#20648 丢了唯一的关闭事件；单条重查均正常）。已修复：默认 batch 改为 5，并以 `timelineItems.totalCount` 校验返回完整性，不全的单独重抓、仍不全的标 `timeline_complete: false` 并告警；修复后重跑 51 条全部 complete。
- **核查触发：按证据缺口按需验证，不批量抓取（2026-11-27 用户决定；同日晚修订，取代上一条"只做 Resolution-Fixed"口径）**。timeline/PR 核查成本高（搜索 API 30 次/分钟 + 逐条人工裁决），不再按标签或按全库批量做，改为两条触发规则：(a) 带 `Resolution-Fixed` 标签的 issue：先看串内评论能否确认 fix 已合入（合入 PR、报告者确认修复落地、maintainer 确认）；能确认则不验证，不能确认才验证。(b) 其他 issue：仅当串内评论提到已修复但不明确时（点了 PR 号未确认合入、说了"会修"/"已修"但无合入证据），才按需验证；串内完全没提修复的不验证（按 C.3 分档线，本身就不构成 resolved）。"验证"指两条渠道：timeline 事件（closed 事件的关闭者与时间、标签历史）+ 修复 PR 发现（优先 GraphQL `ClosedEvent.closer`，2026-11-28 已验证；搜索 API 反查 `q=<issue 号> type:pr` 退为兜底，见上条）。本规则覆盖触发本轮工作的情形：#26277（串内只提到未合入的 #26286、承诺未兑现 → 触发，搜索找到 #26291）与 #27969（带标签、串内无修复 PR → 触发，搜索找到 #28141）；漏掉的是串内完全不提修复、却另有已合入修复 PR 的情形（如 #14054），属已知取舍。全库反向核查不再批量做。timeline 全量抓取仍为标准采集项（已完成，成本主要在核查不在抓取）。
- **核查确认的修复须写进 confidence_reason（2026-11-28 用户决定）**。凡一条记录的 `resolved` 状态靠已验证的合入修复 PR 定下，其 `confidence_reason` 必须明确写出验证，标准句式为 `Fix confirmed by PR #<N> (merged <YYYY-MM-DD>).`，接在原有理由之后；已用其他措辞写明验证的（如 PS-27969-1、PS-26458-1、PS-26277-1 的长句式），不必改写。本次执行：4 条补写（PS-14054-1、PS-14054-3、PS-8106-1、PS-9552-2），脚本 `scripts/apply_fix_wording.py`（一次性脚本，已于 2026-11-28 按用户决定从仓库删除；执行记录见本条与备份文件），改前备份已于 2026-11-29 删除（仅存于 git 历史）；正式评估重测仍 55/60（当时快照；当前正式评估为 57/60）。注意边界：另有 36 条 resolved 记录在理由里提到 PR 号但未写合入日期，其中有的是修复 PR、有的是回归来源 PR、有的是跨仓库 PR（如 #115 PowerShell-Native、#13646 Warp），须逐条核对 PR 是否合入且是否修复本 issue 后才能统一措辞，本次未做。置信度不因此改动（PS-9552-2 维持 medium，按 timeline 横扫的裁决）。
- **status 按记录类型判定（2026-11-27 timeline/PR 复核，主审裁决）**。status 回答的是"这条记录的结论现在是什么状态"，不是"这个 issue 修好没有"，不同类型判定标准不同：(a) `workaround` 记录：结论是"有绕法"，bug 修掉后结论在受影响版本上仍为真，维持 `workaround_available`，修复由同 issue 的 resolved 兄弟记录承载，不得翻为 `resolved`（2026-11-27 复核：A 组 7 条翻转被撤销，C 组 7 条候选维持）；例外是绕法本身就是答案、无 bug 可修的情形（如 PS-21385-1、PS-9284-1），那时 resolved 才成立。(b) `known_limitation` 记录：结论是"该限制存在"，已合入的修复 PR 使其不再成立 → `resolved`。(c) `root_cause` 记录：结论是诊断本身，status 跟踪所诊断的问题是否已修复。(d) `answer` / `troubleshooting` 记录：见下条窄口径。(e) `design_decision` 记录：WG 达成一致本身就是定论 → `resolved`（PS-21367-1 先例）。
- **troubleshooting / answer 类记录的 resolved 窄口径（2026-11-27 timeline/PR 复核，主审确认）**：此类记录的 resolved 可成立，当且仅当 (a) 内容是来自高权重 contributor 或 maintainer 的可验证事实性纠正/解答，(b) 串内无人反驳，(c) issue 已关闭。此口径不触及 bug 修复类记录——那里的 PR 分档线继续执行。先例：PS-25615-2（mklement0 指出 `W=($bounds.Width)` 应写 `W=$($bounds.Width)`，可验证的语法事实，无人反驳，issue 以 Resolution-External 关闭，维持 resolved）。
