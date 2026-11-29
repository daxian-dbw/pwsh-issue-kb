# PowerShell GitHub Issue 知识库：设计文档

- **项目**：PowerShell Issue 知识库（PowerShell Knowledge Base，简称 PS-KB）
- **目标仓库**：`PowerShell/PowerShell`
- **版本**：v0.1（设计稿，供评审与 MVP 实施用）
- **日期**：2026-11-26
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

成功标准分两档：**必须达到**与**争取达到**。具体数值在第 6 章评估跑完第一轮基线后才能定，当前先定方向与测量方法，数值标注「待实测」。

- **覆盖**：1627 个目标 issue 全部完成采集与抽取；无法抽取的 issue 要有明确原因记录（如正文为空、纯机器人关闭），而不是静默丢弃。
- **可引用**：100% 的 `knowledge_record` 都有可回链的出处（issue 号 + 评论定位）；抽检中引用指向错误 issue / 错误评论的比例应趋近于 0。
- **Duplicate triage**：在 50–100 条测试集上，Precision@5 与 Recall@5 均优于“只用 GitHub 关键词搜索”的基线（基线数值待实测后填入）。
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
│  - 混合检索：BM25（关键词） + 向量（语义），RRF 融合              │
│  - 元数据过滤：label / 状态 / 版本 / 时间 / 记录类型               │
│  - Reranker：cross-encoder 对 Top-N 重排                          │
│  - 向量库：待选型（见 2.3）；BM25：与向量库同库或独立索引均可       │
└──────────────────────────────┬──────────────────────────────────┘
                               │ knowledge_record + chunk + embedding
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│  清洗与知识抽取层（Cleaning & Extraction Layer）                   │
│  - 清洗：去 HTML、去模板样板、去机器人噪声、去重、语言识别          │
│  - 结构化抽取：LLM 按第 4 章规则抽取 knowledge_record             │
│  - 去噪：区分 maintainer 定性 vs 社区猜测；识别过时 / 被推翻结论    │
│  - 人工抽检：抽样复核抽取质量，错误回流修正                        │
└──────────────────────────────┬──────────────────────────────────┘
                               │ 清洗后 issue + 评论 + 抽取记录
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│  原始存储层（Raw Store）                                          │
│  - issues / comments / links：关系型存储（见第 3 章）              │
│  - 原始快照：每次采集的原始 payload 原样保存，可追溯、可重跑        │
│  - embeddings：向量与 chunk 的对应关系存关系库，向量存向量库        │
└──────────────────────────────┬──────────────────────────────────┘
                               │ 采集请求
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│  采集层（Ingestion Layer）                                        │
│  - 首选：GitHub REST / GraphQL（需只读 PAT，5000 次/小时）         │
│  - 现状 fallback：github.com HTML 抓取（见 2.2）                  │
│  - 增量同步：按 updated_at / closed_at 增量拉取，幂等写入           │
└─────────────────────────────────────────────────────────────────┘
```

数据只向一个方向流动：采集 → 原始存储 → 抽取 → 索引 → 服务。任何一层重跑都不应破坏上游原始数据；抽取与索引都可以从原始快照重建。

### 2.2 采集层：现状约束与策略

**已验证的约束（直接采用，不重新猜测）：**

- 本机未登录 GitHub；匿名 REST API 在共享出口 IP 上已被限流，返回 403 `rate limit exceeded`。
- `github.com` 的 HTML 页面可正常抓取（已验证：issue 列表页和单个 issue 页 HTTP 200；页面内嵌有 `application/json` 的 React payload，含 issue 正文 `bodyHTML` 与 timeline 评论）。
- 如用户后续提供只读 PAT，可改走 REST / GraphQL（5000 次/小时）。

**据此定采集策略（分两阶段）：**

- **MVP 阶段（无 PAT）**：用 HTML 抓取做采集。
  - 抓取对象：目标时间窗内 1627 个已关闭 issue 的列表页与详情页。
  - 解析方式：优先解析页面内嵌的 `application/json` React payload（结构化程度高于直接解析 HTML DOM）；DOM 解析只作 fallback。
  - 必须保存原始 HTML / JSON 快照（见 3.6），因为 HTML 结构随时可能变化；解析失败时能重跑，不用重新抓取。
  - 抓取礼仪：限速、重试 with backoff、遵守 robots 约定；抓取失败的 issue 进入重试队列并记录，不静默跳过。
  - 风险：HTML 抓取是脆弱的（见 7.4）；一旦结构变化，采集层要能快速定位到“哪一类字段解析失败”，而不是整体崩掉。
- **有 PAT 之后**：切换到 GraphQL 为主、REST 为辅。
  - GraphQL 一次可取 issue + 评论 + timeline + labels + linked PR，往返次数少，适合 1627 的量级。
  - HTML 抓取代码保留为 fallback，但不再是主路径。
  - 切换时要做一致性校验：同一 issue 用两种方式抓到的标题、正文、评论数应当一致；不一致的要人工看一次。

**采集范围界定：**

- 只采 issue，不采 PR 本体（PR 只作为 `links` 表中的关联对象出现）。
- 时间窗以 `closed_at` 落在 2023-11-27 至 2026-11-26 为准；`created_at` 可以早于窗口。
- 状态只取 `closed`；`open` 的 issue 不进入 MVP 知识库（避免把未定论的问题当成知识）。
- **timeline events 是标准采集内容（2026-11-27 用户决定）**：每个 issue 除正文、评论外，必须抓取 timeline（`GET /repos/{owner}/{repo}/issues/{n}/timeline`，脚本 `scripts/fetch_timeline.py`，结果存 `data/issues_timeline_api.json`）。timeline 给出：`closed` 事件（谁关的、何时关的、关过几次——812 个 issue 至少被 stale-bot 关过一次，161 个 issue 被 reopen 过）、`labeled`/`unlabeled` 历史（Resolution-Fixed 何时加上）、`marked_as_duplicate`（31 个）、`referenced` 事件（221 条，均为 commit 引用，带 commit_url）。
  - **重要更正（2026-11-27 19:24、19:28 两次核实）**：REST timeline **不返回 `cross-referenced` 事件**——全量 31,909 条 events 里 0 条；GraphQL `timelineItems` 同样不返回 `CrossReferencedEvent`（#26277 不加过滤的 17 个节点里 0 条）。网页时间线里看到的"daxian-dbw referenced this issue in #26291"在两个公开 timeline 接口里都不存在。引用关系只存在于 PR 侧（`PR #26291.closingIssuesReferences` 证实指向 #26277）。因此 PR 交叉引用须走**搜索 API**（`q=<issue 号> type:pr`，脚本 `scripts/fetch_pr_refs.py`，结果存 `data/issues_pr_refs_api.json`；限额 30 次/分钟，390 个 issue 约 15 分钟；搜索按词匹配，可能返回仅提及而非修复的 PR，须对照 body 与 merged_at 判定）。#26277 的修复 PR #26291 就是搜索 API 找到的。新时间窗复用抓取时，timeline 与正文/评论/reactions 同为必抓项；核查修复 PR 时再补搜索 API 的引用 PR 清单。

### 2.3 技术选型（MVP 推荐，允许替换）

选型原则：1627 个 issue 是小规模语料，优先选“本地能跑、能重跑、成本低”的方案，不上重型分布式组件。

| 层 | MVP 推荐 | 备注 |
|---|---|---|
| 关系存储 | SQLite（单机）或 Postgres（已有则用） | 先 SQLite 足够；数据量小，备份就是复制文件 |
| 向量库 | Chroma / Qdrant（本地单机） | 待实测后二选一；关键是支持元数据过滤与批量写入 |
| BM25 | 向量库自带 BM25（如 Qdrant）或独立 `tantivy` / `sqlite-fts5` | 与向量检索结果做 RRF 融合（见 5.3） |
| Embedding 模型 | 待实测后选型 | 候选：BGE-M3、OpenAI `text-embedding-3` 系列；选型标准是 duplicate 测试集上的 Recall@k，不是通用榜单分 |
| Reranker | cross-encoder（如 BGE reranker 系列） | 待实测；若效果提升不明显，MVP 可先不上 |
| LLM 抽取 | 待实测后选型 | 选型标准是抽取准确率与成本；prompt 见第 4 章 |
| 服务 | Python（FastAPI）+ 简单 Web 界面 | MCP Server 与 FastAPI 共用同一检索核心 |

以上凡写“待实测”的，均指“在 100 个样本上跑完再定”，不先拍板。

---

## 3. 数据模型

### 3.1 总体说明

共五张表：`issues`、`comments`、`knowledge_records`、`links`、`embeddings`。另加一个原始快照约定（3.6），不单独建表也可以用文件存储，但必须与 `issues` 通过 `issue_number` 关联。

通用约定：

- 时间字段一律存 UTC ISO 8601；另存一份原始字符串以备核查。
- 文本字段存清洗后的 Markdown/纯文本；原始 HTML 只存快照，不进主表。
- 所有外键均为逻辑外键（SQLite 下不强制），由写入程序保证一致性。
- 删除策略：不物理删除；用 `status` / `is_superseded` 等标志位做逻辑删除，便于追溯。

### 3.2 `issues`（issue 主表）

每行对应 `PowerShell/PowerShell` 的一个 issue（不含 PR）。

| 字段 | 类型 | 说明 |
|---|---|---|
| `issue_number` | INTEGER，**主键** | GitHub issue 号，如 `12345`；URL 为 `https://github.com/PowerShell/PowerShell/issues/<issue_number>` |
| `title` | TEXT，NOT NULL | issue 标题（清洗后） |
| `body_markdown` | TEXT | issue 正文（Markdown/纯文本，清洗后）；为空时记 `NULL` 并在 `body_empty` 标记 |
| `body_empty` | BOOLEAN | 正文是否为空/只有模板占位 |
| `state` | TEXT | MVP 只存 `closed`；预留 `open` 供扩展 |
| `state_reason` | TEXT | 关闭原因：`completed` / `not_planned` / `duplicate` / `NULL`（以 GitHub 返回为准；HTML 抓取拿不到时记 `NULL`，标注来源） |
| `author_login` | TEXT | 提问者 GitHub 登录名 |
| `author_type` | TEXT | `maintainer` / `member` / `contributor` / `user` / `bot`（按作者身份判定，见 4.3；无法判定时记 `user` 并标注不确定） |
| `labels` | JSON 数组 | label 名数组，如 `["Issue-Bug", "WG-Engine"]`；原样保存，不做归一化之外的改写 |
| `milestone` | TEXT | milestone 名，可空 |
| `created_at` | TEXT（UTC） | 创建时间 |
| `updated_at` | TEXT（UTC） | 最后更新时间（增量同步的游标） |
| `closed_at` | TEXT（UTC） | 关闭时间；MVP 范围的判定字段 |
| `closed_by_login` | TEXT | 关闭者，可空 |
| `comment_count` | INTEGER | 评论数（以采集到的为准；与 GitHub 显示不一致时以快照为准并记录差异） |
| `reaction_plus1` | INTEGER | 👍 数，可空（HTML 抓取可能拿不到，记 `NULL`） |
| `linked_pr_numbers` | JSON 数组 | 关联 PR 号数组（从正文、评论、timeline 中提取） |
| `duplicate_of` | INTEGER，可空 | 若被标记为重复，指向被重复的 issue 号；否则 `NULL` |
| `source` | TEXT | 采集来源：`html` / `graphql` / `rest` |
| `raw_snapshot_path` | TEXT | 原始快照文件路径（见 3.6） |
| `ingested_at` | TEXT（UTC） | 入库时间 |
| `last_synced_at` | TEXT（UTC） | 最后同步时间 |

**索引**：

- `idx_issues_closed_at` on (`closed_at`) —— 时间窗查询与增量同步。
- `idx_issues_state_closed` on (`state`, `closed_at`)。
- `idx_issues_updated_at` on (`updated_at`) —— 增量同步游标。
- `idx_issues_duplicate_of` on (`duplicate_of`) —— 找重复链。

### 3.3 `comments`（评论表）

每行对应一个 issue 下的一条评论（含 issue 本体之外的所有 timeline 评论；机器人评论也入库，但打标）。

| 字段 | 类型 | 说明 |
|---|---|---|
| `comment_id` | TEXT，**主键** | 来源 ID：GraphQL/REST 返回的 `id`；HTML 抓取时用页面 payload 中的评论 ID，若无则用 `issue_number + 序号` 生成稳定 ID 并在 `id_source` 标注 |
| `id_source` | TEXT | `github` / `synthetic` |
| `issue_number` | INTEGER，NOT NULL | 外键 → `issues.issue_number` |
| `author_login` | TEXT | 评论者登录名 |
| `author_type` | TEXT | 同 `issues.author_type` 的判定规则（见 4.3） |
| `author_association` | TEXT | GitHub 原始 `author_association`：`OWNER` / `MEMBER` / `COLLABORATOR` / `CONTRIBUTOR` / `NONE` 等；拿不到时记 `NULL` |
| `body_markdown` | TEXT | 评论正文（清洗后） |
| `body_empty` | BOOLEAN | 是否为空 |
| `is_bot` | BOOLEAN | 是否机器人评论（按登录名后缀 `[bot]` 与已知机器人列表判定） |
| `created_at` | TEXT（UTC） | 评论时间 |
| `updated_at` | TEXT（UTC） | 编辑时间；编辑过的评论以最新版为准，但原始快照保留旧版 |
| `reaction_plus1` | INTEGER，可空 | 👍 数 |
| `is_accepted_answer` | BOOLEAN | 是否被标记为 accepted answer（GitHub Discussions 式标记在 issue 中一般无，缺省 `FALSE`；不要推断） |
| `source` | TEXT | `html` / `graphql` / `rest` |
| `raw_snapshot_path` | TEXT | 原始快照路径 |

**索引**：

- `idx_comments_issue` on (`issue_number`, `created_at`) —— 按 issue 取全部评论（时间序）。
- `idx_comments_author_type` on (`issue_number`, `author_type`) —— 快速找 maintainer 评论。

### 3.4 `knowledge_records`（知识记录表，核心表）

每行是一条抽取出的知识，粒度是“一个可独立引用的结论”，不是“一个 issue”。一个 issue 可以产出 0 到多条记录；0 条时要在 `issues` 的抽取日志中记原因。

| 字段 | 类型 | 说明 |
|---|---|---|
| `record_id` | TEXT，**主键** | 稳定 ID，格式 `KB-<issue_number>-<序号>`，如 `KB-12345-01`；序号按 issue 内抽取顺序编 |
| `issue_number` | INTEGER，NOT NULL | 外键 → `issues.issue_number` |
| `record_type` | TEXT，NOT NULL | 类型枚举（见 3.5） |
| `title` | TEXT，NOT NULL | 一句话标题，20 字以内为宜；须能独立表达这条知识，不依赖上下文 |
| `summary` | TEXT，NOT NULL | 结构化摘要 2–5 句：讲清“什么问题 / 什么结论 / 适用条件” |
| `detail` | TEXT | 补充细节：复现要点、关键代码/命令、参数、版本差异；可空 |
| `applies_to` | JSON | 适用范围，如 `{"cmdlets": ["Get-ChildItem"], "areas": ["Engine"], "versions": ["7.4", "7.5"]}`；抽不到时记 `{}`，不猜 |
| `versions_affected` | JSON 数组 | 受影响版本，如 `["7.4.0"]`；无明确版本信息时记 `[]` |
| `versions_fixed` | JSON 数组 | 修复版本（如有），否则 `[]` |
| `status` | TEXT，NOT NULL | `resolved`（已解决）/ `workaround`（有 workaround 但未修复）/ `by_design`（设计如此）/ `known_limitation`（已知限制）/ `unresolved`（未解决、无 workaround） |
| `is_superseded` | BOOLEAN | 是否已被后续结论推翻/替代；`TRUE` 时 `superseded_by` 必须填 |
| `superseded_by` | TEXT，可空 | 替代记录的 `record_id` 或 issue 号，如 `KB-23456-01` / `#23456` |
| `superseded_reason` | TEXT，可空 | 被推翻的原因一句话 |
| `confidence` | TEXT，NOT NULL | `high` / `medium` / `low`（判定规则见 3.5） |
| `confidence_reason` | TEXT | 置信度理由一句话，如“maintainer 明确确认并由 PR 关闭” |
| `source_comment_id` | TEXT | 主要出处评论的 `comment_id`；若结论来自 issue 正文，记 `NULL` 并在 `source_location` 注明 |
| `source_location` | TEXT，NOT NULL | 出处定位，如 `issue_body` / `comment:<comment_id>` / `timeline:closed_by_pr` |
| `citation` | TEXT，NOT NULL | 引用格式（见 3.5），如 `PowerShell/PowerShell#12345` |
| `citation_url` | TEXT，NOT NULL | 引用链接，如 `https://github.com/PowerShell/PowerShell/issues/12345#issuecomment-12345678`；评论级链接拿不到时退化为 issue 链接，并在 `citation_note` 说明 |
| `citation_note` | TEXT，可空 | 引用说明，如“评论链接为 issue 级，评论内定位见 source_location” |
| `extracted_by` | TEXT | 抽取方式：`llm:<模型名>` / `human` / `rule` |
| `extracted_at` | TEXT（UTC） | 抽取时间 |
| `extraction_model` | TEXT | 抽取模型名与版本，可空 |
| `review_status` | TEXT | `unreviewed` / `reviewed` / `corrected` / `rejected` |
| `reviewed_by` | TEXT，可空 | 复核人 |
| `reviewed_at` | TEXT（UTC），可空 | 复核时间 |
| `embedding_status` | TEXT | `pending` / `indexed` / `failed` |

**索引**：

- `idx_kb_issue` on (`issue_number`) —— 按 issue 查全部记录。
- `idx_kb_type_status` on (`record_type`, `status`) —— 按类型/结论过滤。
- `idx_kb_superseded` on (`is_superseded`) —— 检索时默认排除已推翻记录。
- `idx_kb_confidence` on (`confidence`) —— 低置信度记录的复核队列。

### 3.5 `knowledge_record` 类型枚举、抽取规则与置信度

**类型枚举**（`record_type`）：

| 类型 | 定义 | 何时抽取 | 不抽取的情况 |
|---|---|---|---|
| `answer` | 对提问的直接、被确认的答案 | maintainer 或提问者确认“这解决了我的问题”；或答案被后续评论引用为结论 | 只有人猜测、无人确认的回答 |
| `workaround` | 未修复问题时的绕过方法 | 明确给出可操作的绕过步骤，且有人反馈有效或 maintainer 认可 | 只说“可以试试 X”但无人验证的随口建议 |
| `design_decision` | “为什么这样设计 / 为什么不改”的决策与理由 | maintainer 明确表态“by design”“won't fix 因为…”并给出理由 | 社区用户猜测的设计意图 |
| `root_cause` | 问题的根本原因分析 | 有人（最好是 maintainer 或 PR 描述）讲清根因 | 只描述现象、未讲根因的 |
| `known_limitation` | 已知限制：当前版本做不到、且短期内不打算修 | maintainer 承认为限制，或多个 issue 反复出现同一限制 | 一次性的、未被确认的抱怨 |
| `troubleshooting` | 排查/诊断步骤 | 给出可复用的排查路径（看什么日志、试哪个参数、如何缩小范围） | 只针对提问者个人环境的个案排查 |

一个 issue 可以同时产出多种类型；同一结论不要拆成多条重复记录。

**各字段抽取规则**：

- `title`：用陈述句，不用疑问句；包含关键实体（cmdlet 名、报错关键词、行为名）；不写“关于 X 的讨论”这种空标题。
- `summary`：只写来源中明确出现的信息；不补全、不推断版本、不把“可能”写成“就是”。
- `detail`：保留关键命令、参数、代码片段原文；代码块原样保留，不改写。
- `applies_to` / `versions_*`：只填来源中明确提到的；来源没提版本就留空，不按 issue 创建时间推断版本。
- `status`：按 3.4 的五值判定；`workaround` 与 `resolved` 的区别是“问题本身是否已修复”，不是“有没有人给出办法”。
- `is_superseded`：当且仅当同一 issue 内或关联 issue 中有明确推翻该结论的表态时才置 `TRUE`；“后来版本变了”不等于“结论被推翻”，除非有来源说明。

**置信度（`confidence`）判定规则**：

| 置信度 | 条件（满足其一即可，取最高满足项） |
|---|---|
| `high` | maintainer（`OWNER`/`MEMBER`）明确确认结论；或结论由关闭该 issue 的 PR 描述/提交说明印证；或提问者明确回复“解决了” |
| `medium` | 多名非 maintainer 用户一致反馈有效，但无 maintainer 背书；或结论来自单一 maintainer 评论但表述较简略 |
| `low` | 只有单人、单次、未经验证的说法；或评论本身用了“可能”“试试”“我猜”等不确定表述；或来源是机器人/模板评论 |

低置信度记录不删除，但检索时默认降权，问答时不作为唯一依据。

**出处引用格式（强制）**：

- Issue 级：`PowerShell/PowerShell#<issue_number>`，链接 `https://github.com/PowerShell/PowerShell/issues/<issue_number>`。
- 评论级：`PowerShell/PowerShell#<issue_number> (comment by @<login>, <YYYY-MM-DD>)`，链接 `https://github.com/PowerShell/PowerShell/issues/<issue_number>#issuecomment-<comment_id>`；若评论 ID 拿不到，链接退化为 issue 链接，并在 `citation_note` 中注明“评论级锚点不可用”。
- 每条 `knowledge_record` 必须有且仅有一个主出处（`source_comment_id` / `source_location`）；如需补充出处，写进 `detail` 末尾的“另见”行，不另建字段。
- 任何对外输出（问答答案、triage 候选理由）都必须原样携带 `citation` 与 `citation_url`，不允许只写 issue 号不给链接，也不允许模型自由编造 issue 号。

### 3.6 `links`（关联表）

记录 issue 之间、issue 与 PR 之间的关系。关系是“声明”不是“推断”：只有来源中明确出现的关系才入库。

| 字段 | 类型 | 说明 |
|---|---|---|
| `link_id` | INTEGER，**主键**，自增 |  |
| `from_issue` | INTEGER，NOT NULL | 起点 issue 号 |
| `to_issue` | INTEGER，可空 | 终点 issue 号（issue–issue 关系时填） |
| `to_pr` | INTEGER，可空 | 终点 PR 号（issue–PR 关系时填）；`to_issue` 与 `to_pr` 二选一 |
| `relation` | TEXT，NOT NULL | `duplicate_of` / `duplicates` / `closes` / `closed_by` / `related_to` / `supersedes` / `superseded_by` / `blocks` / `blocked_by` |
| `source` | TEXT | 关系来源：`label` / `comment` / `timeline` / `body` / `human` |
| `source_comment_id` | TEXT，可空 | 关系出处的评论 ID |
| `created_at` | TEXT（UTC） | 记录时间 |

**索引**：`idx_links_from` on (`from_issue`, `relation`)；`idx_links_to` on (`to_issue`, `relation`)。

`duplicate_of` 关系的特殊处理：若 A 被标记为 B 的重复，则 `links` 中记一条 `A duplicate_of B`，同时把 `issues.duplicate_of` 置为 B。Duplicate 链可能多跳（A→B→C），检索时要沿链找到最终的“主 issue”，不要只停在直接指向的那一个。

### 3.7 `embeddings`（向量表）

| 字段 | 类型 | 说明 |
|---|---|---|
| `embedding_id` | INTEGER，**主键**，自增 |  |
| `record_id` | TEXT，NOT NULL | 外键 → `knowledge_records.record_id` |
| `chunk_id` | TEXT，NOT NULL | chunk 稳定 ID，格式 `<record_id>#c<序号>` |
| `chunk_text` | TEXT，NOT NULL | chunk 文本（见 5.1 的切块规则） |
| `chunk_type` | TEXT | `title_summary` / `detail` / `qa_pair`（见 5.1） |
| `embedding_model` | TEXT | 模型名与版本 |
| `embedding_dim` | INTEGER | 向量维度 |
| `vector_id` | TEXT | 向量库中的向量 ID（与向量库内 ID 一一对应） |
| `created_at` | TEXT（UTC） | 生成时间 |

**索引**：`idx_emb_record` on (`record_id`)；`idx_emb_chunk` on (`chunk_id`)（唯一）。

向量本身存在向量库中；本表只存“哪个 chunk 对应哪个向量”，保证关系库与向量库能互相定位、重建、删除。

### 3.8 原始快照约定

- 每次采集的原始 payload（HTML 或 GraphQL/REST JSON）原样保存为文件，路径记入 `issues.raw_snapshot_path` / `comments.raw_snapshot_path`。
- 推荐布局（待实施时确认）：`data/raw/<YYYY-MM-DD>/issues/<issue_number>.html` 或 `.json`。
- 快照是“事实来源”：抽取结果有争议时以快照为准；HTML 结构变化时用快照重跑解析，不重新抓取。
- 快照不进 git（量大且含 HTML）；只保留本地与备份。

---

## 4. 抽取流程

### 4.1 总流程

```
原始 issue + 全部评论
  → 清洗（4.2）
  → 线索分类：哪些评论是“定性”的，哪些是“猜测”（4.3）
  → LLM 抽取 knowledge_record（4.4）
  → 规则校验：字段完整性、引用存在性、去重（4.5）
  → 人工抽检（4.6）→ 入库 → 生成 chunk 与 embedding
```

抽取是“每 issue 一次”的批处理，不是查询时实时抽取。查询只读已抽取好的记录。

### 4.2 清洗与去噪（规则层，LLM 之前）

按顺序执行，清洗结果要可复现（同一快照、同一规则，输出一致）：

1. **去 HTML**：把 `bodyHTML` 转为 Markdown/纯文本；保留代码块、链接、引用块；去掉样式与脚本。
2. **去模板样板**：去掉 issue 模板中的引导语（如“请填写以下信息”类占位文本）；只去掉模板原文，不去掉用户填写的内容。
3. **去机器人噪声**：标记 `is_bot = TRUE` 的评论（如 stale bot、label bot）；机器人评论不作为知识来源，但保留在 `comments` 表中备查。
4. **去重复**：同一用户短时间内重复发送的相同内容只保留一条；引用他人全文的“+1”式评论只保留其“赞同”信号，不作为独立知识。
5. **语言与长度**：记录主要语言（中/英）；正文过短（只有标题、无正文、无评论）时标记 `body_empty`，抽取时只产出“无足够信息”的日志，不强行抽取。
6. **时间线还原**：按 `created_at` 排序评论；标注“关闭前最后一条 maintainer 评论”，这是判断结论是否被后续推翻的关键位置。

### 4.3 区分 maintainer 定性回答与社区猜测

这是本项目抽取质量的核心，规则如下：

- **身份判定**：以 GitHub `author_association` 为准：`OWNER` / `MEMBER` 为 maintainer；`COLLABORATOR` / `CONTRIBUTOR` 为核心贡献者；`NONE` 为普通用户。HTML 抓取拿不到该字段时，用“作者是否为 PowerShell org 成员”的公开信息辅助判定，无法判定时记 `user` 并标注不确定，不冒充 maintainer。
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

1. **角色与任务**：你是 PowerShell issue 知识抽取器；输入是一个 issue 的标题、正文与全部评论（按时间排序，带作者身份标注）；输出是 0 到多条 `knowledge_record` 的 JSON 数组。
2. **只许用来源**：所有字段内容必须来自输入文本；不许补全版本、不许推断根因、不许把猜测写成结论；不确定的字段留空（`[]` / `{}` / `null`），不许编造。
3. **类型先行**：先判断每条结论属于 3.5 中的哪种 `record_type`，再写标题与摘要；类型错了整条记录就错了。
4. **出处强制**：每条记录必须填 `source_location` 与 `citation`；没有明确出处的结论不输出。
5. **时效判断**：若讨论串中有“后来被推翻”“新版本已改”的表态，必须把旧记录标 `is_superseded = TRUE` 并填 `superseded_by` 与 `superseded_reason`；不要同时保留两条互相矛盾的 `high` 记录。
6. **输出格式**：严格 JSON 数组；字段名与 3.4 一致；多余字段不输出；无法抽取时输出 `[]`，不要输出解释性文字。
7. **去重**：同一 issue 内重复出现的同一结论只输出一次，取表述最完整、出处最权威的那一条。

**抽取输入的组装方式**：

- 按时间顺序拼接：标题、正文、各条评论（带 `author_login`、`author_type`、`created_at`）。
- 机器人评论只给一句话摘要（“stale bot 于某日标记为 stale”），不给全文，避免污染。
- 超长讨论串的处理方式待实测：先按“标题+正文+ maintainer 评论 + 提问者确认评论”做摘要输入，若效果不足再考虑分段抽取后合并。

### 4.5 规则校验（LLM 之后，入库之前）

每条 LLM 输出的记录必须通过以下校验，否则退回重抽或丢弃并记日志：

- 字段完整性：`record_type`、`title`、`summary`、`citation`、`citation_url`、`confidence`、`status` 非空；枚举值在允许范围内。
- 引用存在性：`citation` 中的 issue 号必须等于本 issue 号（跨 issue 引用时只能出现在 `detail` 的“另见”中，不能作为主出处）；`source_comment_id` 必须在 `comments` 表中存在。
- 去重：同一 issue 内 `title` 高度相似的记录只保留一条（相似度阈值待实测）。
- 冲突检测：同一 issue 内两条 `high` 记录结论矛盾时，标记为待人工复核，不自动入库。

### 4.6 人工抽检流程

- 每批抽取完成后，按类型分层随机抽检（抽检比例待实测后定，建议首批不低于 10%）。
- 抽检检查项：类型是否正确、摘要是否忠实于来源、版本是否被编造、引用是否指向正确评论、是否漏掉了 discussion 中更重要的结论。
- 抽检发现的系统性错误（如某类 prompt 误判）要回流到 prompt 或规则层修正，并重跑受影响的 issue，而不是只改单条记录。
- 抽检结果记入 `review_status` / `reviewed_by` / `reviewed_at`。

### 4.7 版本与时效标注

- 每条记录都要有 `versions_affected` / `versions_fixed`（无信息时留空，不推断）。
- 记录的“有效性”以 `closed_at` 与讨论串最后一条 maintainer 评论的时间为准；不要用“当前最新 PowerShell 版本”去反推旧 issue 的结论是否仍有效，除非有来源说明。
- 增量更新时，若一个已入库的 issue 被 reopen 或新增了推翻性评论，要把相关记录重新抽取并标记 `is_superseded`，而不是直接覆盖旧记录（保留历史，便于追溯“曾经的结论是什么”）。

---

## 5. 检索设计

### 5.1 分块策略（Chunking）

**原则：按语义切块，不按固定字数。** 一个 `knowledge_record` 产出 1–3 个 chunk：

| chunk 类型 | 内容 | 用途 |
|---|---|---|
| `title_summary` | `title` + `summary` | 默认检索单元；duplicate 检测与问答都先查它 |
| `detail` | `detail` 全文 | 需要细节时召回；如 workaround 的具体步骤 |
| `qa_pair` | 用 `title` 改写成问句 + `summary` 作答 | 提升问答场景的召回（问题与答案的表述更接近） |

- 不直接对 issue 原文做固定长度切块（会把问题、猜测、结论切混）。
- 代码片段保留在 `detail` chunk 中，不单独切。
- 每个 chunk 都携带元数据：`record_id`、`record_type`、`status`、`confidence`、`is_superseded`、`issue_number`、`labels`、`closed_at`、`versions_affected`。

### 5.2 混合检索

- **两路并行**：
  - BM25 路：对 `chunk_text` 做关键词检索；擅长 cmdlet 名、报错文本、参数名、错误代码等精确词。
  - 向量路：对 `chunk_text` 的 embedding 做语义检索；擅长“换个说法问同一个问题”。
- **为什么必须混合**：纯向量检索在精确术语上容易漏，纯关键词检索在换说法时容易漏；PowerShell issue 两类查询都很多。
- **元数据过滤先行**：检索前先按过滤条件缩小候选集（见 5.4），再做排序，不要先排后滤。

### 5.3 RRF 融合与排序

- 两路各取 Top-N（N 待实测，建议首批取 50），用 Reciprocal Rank Fusion（RRF）合并成一个候选集。
- RRF 公式为标准形式：`score(d) = Σ 1 / (k + rank(d))`，其中 `k` 为常数（常用 60，待实测后可调）；未出现在某一路的文档在该路得分为 0。
- 合并后取 Top-M（M 待实测，建议首批取 20）送入 reranker。
- Reranker 用 cross-encoder 对“查询 + chunk”逐对打分，重排后取 Top-K（K 按用例定：duplicate 取 5，问答取 5）作为最终结果。
- 若 reranker 效果提升不明显（在测试集上与不加 reranker 相比无显著提升），MVP 可先不上 reranker，留作后续优化项；是否上以测试集数据为准，不凭感觉决定。

### 5.4 元数据过滤

检索时支持以下过滤（均为可选，组合使用）：

- `record_type`：如只查 `design_decision` 或只查 `workaround`。
- `status`：如只查 `resolved` / `workaround`；默认排除 `unresolved`（除非用户明确要查未解决的）。
- `is_superseded = FALSE`：默认排除已被推翻的记录；查历史决策时才放开。
- `confidence`：问答默认只用 `high` / `medium`；`low` 仅在无其他结果时作为补充，并明确标注低置信度。
- `labels`：按 issue 的 label 过滤，如 `Issue-Bug`、`Issue-Feature`。
- `versions_affected`：按用户给出的 PowerShell 版本过滤。
- `closed_at`：按时间窗过滤；默认不限，但允许用户指定“只看近 2 年的结论”。

### 5.5 引用强制规则（服务层）

- **问答**：答案中的每个事实断言后必须跟引用（`citation` + `citation_url`）；没有引用的断言不输出；若检索结果为空或置信度不足，回答“知识库中未找到相关结论”，并给出最接近的候选（标注为“可能相关，未确认”）。
- **Duplicate triage**：每个候选必须给出理由（“标题相似 / 报错相同 / 根因相同”三选一或多选）与出处链接；不许只给一个 issue 号不给理由。
- **禁止行为**：模型不许凭空编造 issue 号；不许把 `low` 置信度记录说成已确认结论；不许把已被 `is_superseded` 的记录当作当前结论输出。
- **输出格式**：问答输出固定结构：结论（1 句）→ 依据（2–5 句，带引用）→ 适用条件/版本 → 另见（相关 issue 链接）。

---

## 6. 评估方法

### 6.1 测试集建设（50–100 条）

测试集分三类，分别对应三个用例；建设方式如下：

| 类别 | 数量建议 | 建设方法 |
|---|---|---|
| Duplicate 测试 | 30–40 条 | 取 MVP 范围内被标记为 `duplicate` 的 issue（以 `links.duplicate_of` 为准），用其标题+正文作查询，正确答案是它指向的主 issue；再补充 10 条“症状相似但不是重复”的困难负例（由人工挑选） |
| 问答测试 | 30–40 条 | 从已抽取的 `knowledge_record` 中反向出题：每题写一个自然语言问题，标准答案是该记录的 `summary` + 引用；覆盖 `answer` / `workaround` / `known_limitation` 各类型 |
| 设计决策测试 | 20 条 | 选 20 条 `design_decision` 记录出题，标准答案须包含决策理由与出处；其中至少 5 条涉及“曾被推翻又改回”或“有争议”的决策 |

- 测试集要与抽取、检索的开发过程隔离：出题人不用同一批 issue 调 prompt，避免“按测试集过拟合”。
- 测试集本身也要入库（单独的表或文件），字段：`question`、`query_text`、`expected_record_ids`、`expected_issue_numbers`、`category`、`difficulty`、`created_by`。
- 测试集规模 50–100 条是 MVP 的起点；后续扩展到 200 条以上时再重测。

### 6.2 指标定义

**Duplicate 检测**：

- `Precision@k`：返回的 Top-k 候选中，真正重复的占比。`Precision@k = （Top-k 中命中期望主 issue 的数量）/ k`。
- `Recall@k`：在所有应被找出的重复中，Top-k 找出了多少。单查询场景下 `Recall@k` 为 0 或 1（找到主 issue 即为 1）；多查询取平均。
- 同时记录 `MRR`（平均倒数排名）：主 issue 排第几，越靠前越好。
- 困难负例单独统计误报率：把“不是重复”判成重复的比例。

**问答**：

- `Faithfulness`（引用支撑率）：答案中的事实断言有多少能被所附引用支撑。计算方式：人工抽检时逐句判定“支撑 / 部分支撑 / 不支撑”；`Faithfulness = 支撑句数 / 总断言句数`。
- `引用准确率`：所附引用是否指向正确的 issue/评论（错指即为 0）。
- `过时答案占比`：返回的答案中有多少引用了 `is_superseded = TRUE` 的记录（应为 0；一旦出现即为严重缺陷）。
- `拒答率`：库中无答案时模型是否正确拒答（说“未找到”），而不是编造答案。

**设计决策查询**：

- 除上述问答指标外，单独统计“决策理由是否被正确还原”（人工判定：理由完整 / 理由缺失 / 理由错误）与“是否区分了 maintainer 定性与社区猜测”（抽检项）。

所有指标都要同时报告“基线”与“当前”两个数：基线是“只用 GitHub 关键词搜索”或“只用 BM25”的成绩，当前是混合检索 + reranker 的成绩；没有基线对比的提升数字不作为验收依据。

### 6.3 评估流程

1. **建测试集**（6.1）→ 冻结测试集，不再改题。
2. **跑基线**：BM25 only、向量 only 各跑一遍，记录 Precision@k / Recall@k / Faithfulness。
3. **跑当前方案**：混合检索 + RRF + reranker 跑一遍，记录同一批指标。
4. **人工抽检**：问答与设计决策类全部人工看一遍（50–100 条量级可全检）；duplicate 类抽检 Top-5 候选的理由是否成立。
5. **错误分析**：把失败案例分类：检索没召回 / 召回了但 reranker 排错 / 抽取时结论就错了 / 引用指错；按类别定下一轮优化方向。
6. **回归**：每次改 prompt、改切块、改模型后，都重跑同一套测试集；指标下降即回滚。

### 6.4 人工抽检流程（与 4.6 衔接）

- 抽检人：至少 1 名熟悉 PowerShell 的复核人；抽检时能看到原始 issue 链接，可随时点回原文核对。
- 抽检记录：每条抽检记 `review_status`（`reviewed` / `corrected` / `rejected`）、问题类别、修正后的记录 ID。
- 抽检发现的系统性错误要形成“错误模式清单”，回流到第 4 章的 prompt 或规则层。

---

## 7. MVP 范围、全量扩展路线图与成本估算

### 7.1 MVP 范围（本次实施）

| 项 | MVP 范围 |
|---|---|
| Issue 范围 | 2023-11-27 至 2026-11-26 已关闭的 **1627 个** issue（不含 PR） |
| 采集方式 | HTML 抓取（无 PAT 时）；有 PAT 后切 GraphQL（见 2.2） |
| 抽取 | 全部 1627 个 issue 跑 LLM 抽取；产出 `knowledge_record`（0 到多条/issue） |
| 索引 | 混合检索（BM25 + 向量）+ RRF；reranker 待实测后决定是否上 |
| 服务 | 本地查询 API + 简单 Web/CLI 问答；MCP Server 做最小可用版 |
| 评估 | 建 50–100 条测试集，跑基线与当前方案对比，输出评估报告 |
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

扩展时不推翻 MVP 的数据模型；新增来源只增加 `source` 取值与 `record_type` 的补充，不改主键与引用格式。

### 7.3 成本估算（方法，不编造数字）

1627 个 issue 的量级很小，成本结构是：**embedding 便宜，LLM 抽取是主要成本**。具体估算必须先跑样本再外推，方法如下：

1. **先跑 100 个样本**：随机抽 100 个 issue，跑完整抽取，记录：平均输入 token/issue、平均输出 token/issue、平均耗时/issue、抽取失败率。
2. **外推公式**：`全量成本 ≈ 样本平均成本 × 1627 / 100`；同时给出上下界（用样本的 P50 与 P90 各算一遍）。
3. **分项列出**：
   - Embedding 成本：按 chunk 总数 × 单价；chunk 数 = 记录数 × 每记录 chunk 数（见 5.1），记录数待样本实测后才能估。
   - LLM 抽取成本：按输入 + 输出 token × 单价；是主要成本项。
   - Reranker / 查询成本：按查询量估；MVP 查询量小，可忽略或按实测记录。
   - 存储与运维成本：SQLite + 本地向量库，MVP 阶段可视为接近 0（本地磁盘）。
4. **在样本跑完前，不给出全量总价**：任何“全量约 $X”的数字在样本实测前都是编造，一律标注「待实测」。
5. **成本控制手段**：抽取输入先做摘要（见 4.4）；超长讨论串分段抽取；低价值 issue（如纯机器人关闭、无正文）跳过 LLM，只记日志。

### 7.4 风险与缓解

| 风险 | 影响 | 缓解 |
|---|---|---|
| **噪音**：讨论串中有大量猜测、过时说法、无关闲聊 | 抽取出错误知识，问答误导人 | 4.3 的身份区分 + 置信度 + 人工抽检；`low` 记录默认降权 |
| **过时**：旧结论在新版本中已被推翻 | 返回过时答案 | `is_superseded` 机制 + 增量重抽；评估时单独统计过时答案占比 |
| **幻觉 issue 号**：模型编造不存在的 issue 号或错指引用 | 引用不可信，整个库失去信任 | 引用强制规则（5.5）+ 规则校验（4.5）+ 引用准确率指标（6.2） |
| **GitHub 抓取脆弱性**：HTML 结构变化导致解析失败；匿名 API 已限流 | 采集中断或数据缺失 | 保存原始快照（3.8）可重跑；解析按字段级失败定位；有 PAT 后切 GraphQL 为主路径；采集失败进重试队列，不静默跳过 |
| **抽取质量不稳定**：LLM 对同一 issue 多次抽取结果不一致 | 记录质量波动 | Prompt 固定 + 温度设低（待实测）；规则校验拦截格式错误；抽检回流修正 |
| **范围蔓延**：做到一半想加源码检索、自动回复、全历史 | MVP 做不完 | 第 1.3 节非目标为硬边界；新增需求进第 8 章或扩展路线图，不进 MVP |
| **Duplicate 误判**：症状相似但根因不同，被判成重复 | triage 给出错误建议，浪费 maintainer 时间 | 困难负例测试集（6.1）+ 理由强制输出（5.5）；机器人只给建议，不自动关闭 |

---

## 8. 后续可选演进（MVP 不做）

以下演进方向只做记录与触发条件说明，MVP 阶段不实施、不预留过度设计。

### 8.1 GraphRAG（多跳决策追溯）

- **解决的问题**：向量相似只能找到“文本相似”的 chunk，回答不了“这个决策影响了哪些功能”“这个结论后来被哪个 issue 推翻了”“A 功能的限制与 B 功能的决策有什么关系”这类多跳问题。
- **做法**：在 `knowledge_records` 与 `links` 之上建实体-关系图（实体：cmdlet、模块、版本、决策、限制；关系：影响、推翻、依赖、替代），检索时沿图遍历后再生成答案。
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
| `knowledge_record` | 一条抽取出的知识，见 3.4 |
| `chunk` | 检索单元，见 5.1 |
| `RRF` | Reciprocal Rank Fusion，多路检索结果融合方法，见 5.3 |
| `reranker` | 对候选结果重排的 cross-encoder 模型，见 5.3 |
| `maintainer` | PowerShell org 成员（`OWNER` / `MEMBER`），见 4.3 |
| `superseded` | 结论已被后续结论推翻/替代，见 3.4 |
| `PAT` | Personal Access Token（只读），见 2.2 |

## 附录 B：待实测清单（实施时逐项填数）

- [ ] 100 个样本的平均输入/输出 token、耗时、失败率（4.4、7.3）
- [ ] Embedding 模型选型（BGE-M3 vs 其他）在 duplicate 测试集上的 Recall@k（2.3、5.2）
- [ ] RRF 参数 `k` 与 Top-N / Top-M 的取值（5.3）
- [ ] Reranker 是否上线（以测试集提升为准）（5.3）
- [ ] 超长讨论串的输入组装方式（4.4）
- [ ] 人工抽检比例（4.6）
- [ ] 查询延迟 P50/P95（1.5）
- [ ] 全量 LLM 抽取成本外推（7.3）
- [ ] 向量库选型（Chroma vs Qdrant）（2.3）
- [ ] 基线（BM25 only / GitHub 关键词搜索）的 Precision@k / Recall@k（6.2、6.3）

## 附录 C：抽取权重规则（2026-11-27，用户补充要求）

机器可读版本：`data/author_weights.json`。以下规则自全量抽取起执行，样本知识库（346 条）抽取时未使用。

### C.1 谁的留言权重高

- **Maintainer 留言高权重**。判定：评论的 `author_association` 为 MEMBER / COLLABORATOR / OWNER，或作者在 maintainer 名单中。名单来源：`docs/community/governance.md` 的 PowerShell Committee（BrucePay、lzybkr、SteveL-MSFT、HemantMahawar、joeyaiello）、2019 年文档记载的 Repository Maintainers（daxian-dbw、TravisEz13、adityapatwardhan、iSazonov、anmenaga）。实证：已抓的 1,250 个 issue 中，25 个账号的留言带 MEMBER/COLLABORATOR association，共 2,045 / 9,061 条评论（22.6%），其中 iSazonov 582、SteveL-MSFT 317、kilasuit 195、daxian-dbw 148、TravisEz13 40。置信度规则不变：`design_decision` / `root_cause` / `answer` 只有 maintainer 确认才给 `high`。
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
- **核查确认的修复须写进 confidence_reason（2026-11-28 用户决定）**。凡一条记录的 `resolved` 状态靠已验证的合入修复 PR 定下，其 `confidence_reason` 必须明确写出验证，标准句式为 `Fix confirmed by PR #<N> (merged <YYYY-MM-DD>).`，接在原有理由之后；已用其他措辞写明验证的（如 PS-27969-1、PS-26458-1、PS-26277-1 的长句式），不必改写。本次执行：4 条补写（PS-14054-1、PS-14054-3、PS-8106-1、PS-9552-2），脚本 `scripts/apply_fix_wording.py`（一次性脚本，已于 2026-11-28 按用户决定从仓库删除；执行记录见本条与备份文件），改前备份已于 2026-11-29 删除（仅存于 git 历史）；正式评估重测仍 55/60。注意边界：另有 36 条 resolved 记录在理由里提到 PR 号但未写合入日期，其中有的是修复 PR、有的是回归来源 PR、有的是跨仓库 PR（如 #115 PowerShell-Native、#13646 Warp），须逐条核对 PR 是否合入且是否修复本 issue 后才能统一措辞，本次未做。置信度不因此改动（PS-9552-2 维持 medium，按 timeline 横扫的裁决）。
- **status 按记录类型判定（2026-11-27 timeline/PR 复核，主审裁决）**。status 回答的是"这条记录的结论现在是什么状态"，不是"这个 issue 修好没有"，不同类型判定标准不同：(a) `workaround` 记录：结论是"有绕法"，bug 修掉后结论在受影响版本上仍为真，维持 `workaround_available`，修复由同 issue 的 resolved 兄弟记录承载，不得翻为 `resolved`（2026-11-27 复核：A 组 7 条翻转被撤销，C 组 7 条候选维持）；例外是绕法本身就是答案、无 bug 可修的情形（如 PS-21385-1、PS-9284-1），那时 resolved 才成立。(b) `known_limitation` 记录：结论是"该限制存在"，已合入的修复 PR 使其不再成立 → `resolved`。(c) `root_cause` 记录：结论是诊断本身，status 跟踪所诊断的问题是否已修复。(d) `answer` / `troubleshooting` 记录：见下条窄口径。(e) `design_decision` 记录：WG 达成一致本身就是定论 → `resolved`（PS-21367-1 先例）。
- **troubleshooting / answer 类记录的 resolved 窄口径（2026-11-27 timeline/PR 复核，主审确认）**：此类记录的 resolved 可成立，当且仅当 (a) 内容是来自高权重 contributor 或 maintainer 的可验证事实性纠正/解答，(b) 串内无人反驳，(c) issue 已关闭。此口径不触及 bug 修复类记录——那里的 PR 分档线继续执行。先例：PS-25615-2（mklement0 指出 `W=($bounds.Width)` 应写 `W=$($bounds.Width)`，可验证的语法事实，无人反驳，issue 以 Resolution-External 关闭，维持 resolved）。
