# 知识库构建流水线（PIPELINE）

> 2026-11-28 写入。记录构建 PowerShell Issue 知识库的标准流程：初建、重建、
> 扩展到新时间窗（例如三年前至今的全部已关闭 issue）都走同一套流程。
> （初版曾命名为“重建复现说明”，2026-11-28 按用户意见改名：它不只是重建
> 用的，重建只是其中一种应用。）

## 复现性说明

- **内容上一字不差地复刻：做不到。** 抽取是 LLM 做的，同一串讨论重跑一次，
  分几条记录、每条怎么写、边界怎么判都会变；很多关键修正是逐条拍板的个案，
  不在流程里，只在核查报告和记忆里。
- **同等质量、同一套结论的库：可以重建。** 抓取、切分、合并、核查脚本全是
  确定性的，规则文档是冻结的 spec，正式评估是验收门。重建的目标不是逐字
  相同，而是结论等价、评估分数不变。

## 基线

- 语料：两个窗口合计 12,386 个已关闭 issue；2016–2023 为 10,759 个，
  2023–2026 为 1,627 个。
- Active 知识库（2026-12-25）：**7,880 条记录 / 6,174 个 issue**；其中
  2016–2023 分区 5,859 条，2023–2026 分区 2,021 条。
- 检索基线：7,880 条 active KB 上 combined BM25 **131/159、Recall@5 0.88、
  MRR 0.77**；
  formal 54/60、extended 29/49、historical 48/50 仅作诊断分项。

## 冻结的规范（各轮必须用同一版）

- `docs/DESIGN.md`：§2.2 采集策略、§3 数据模型与置信度标准（§3.5）、§4 抽取
  流程、§5 检索设计、§6 评估方法。
- `docs/DESIGN.md` 附录 C：作者权重规则；附录 C.3 全部口径澄清，包括：
  提问者确认的边界、resolved 分档线、Enhancement + Resolution-Fixed 可出
  answer、contributor 未验证 workaround 上限 medium、引用到的 PR 只核对事实性
  状态、三通道互补规则、按记录类型判定 status、troubleshooting/answer 窄口径、
  按证据缺口按需触发核查、GraphQL `ClosedEvent.closer` 优先、fix 验证标准句式。
- `data/author_weights.json`：maintainer / trusted 非 maintainer / contributor
  权重表（含 sdwheeler 与全员非 bot contributor 高权重）。
- `data/eval.json`：统一评估集；`split=formal` 60 条验收门、`split=extended`
  49 条诊断集、`split=historical` 50 条历史窗口诊断集。

## AI worker 交接约定

Backfill 不是完全自动化的确定性 pipeline。抽取和语义核查依赖 AI 阅读
discussion thread、判断证据与当前结论，并在关键冲突处由人裁决。本节只定义
worker 之间可重复使用的输入、输出和审核边界；它不把语义判断承诺为“一次运行
即可自动完成”。

### 1. 冻结本轮输入

- 抽取开始前固定 `docs/DESIGN.md`、`data/author_weights.json` 和本轮 scope 的
  提取 brief；worker 不得自行更换规则版本。
- 输入是已经通过抓取和切片脚本生成的 slice，不让 worker 临时重新定义 issue
  集合。2023–2026 使用 33 个 slice；2016–2023 使用 216 个 slice，每个默认
  包含约 50 个 issue。
- 若本轮使用 timeline、reactions 或 PR evidence，必须在任务输入中明确文件位置
  和用途。worker 没有这些输入时不得把“未找到证据”表述为“没有证据”。

### 2. 向抽取 worker 传递任务

每个抽取 worker 接收：

1. 一份 slice，包含它必须逐条阅读的完整 issue 正文、评论和元数据。
2. 固定规则文档：`DESIGN.md` §3–§4、附录 C 和 `author_weights.json`。
3. 允许使用的补充证据及其 scope，例如 timeline、reactions 或已核实的 PR 状态。
4. 输出文件名和明确的 issue 范围。

worker 必须对 slice 内每个 issue 做读取和分类。没有可复用知识时，该 issue
在 batch 中不产生记录；不得为了凑数量输出弱结论。当前 14 字段记录 schema
不保存 `no-knowledge` 状态，零记录 issue 的覆盖由 slice 与 batch 的差集复核。
真正的处理失败不得伪装成“无知识”，必须在运行报告或 checkpoint 中明确记录。

### 3. 抽取 worker 的输出 contract

- 输出必须是单个 JSON 数组；除非审核任务另有要求，不附 prose、Markdown 或
  额外总结字段。
- 每条记录必须符合 `knowledge_base.json` 的 14 字段 schema，`record_id` 使用
  `PS-<issue>-<seq>`，`summary` / `detail` 使用英文。
- 只能使用输入讨论串或明确允许的官方/PR 证据；不得编造命令、引用、版本、
  issue 号或评论 URL。
- 每条记录至少有一条有效 source；bot 不得作为 source。
- 同一 issue 内的重复结论只保留证据最完整、来源最权威的一条。
- `sources` 里的 URL 和作者必须能回链到输入语料或明确允许的补充证据。
- 无法确定的内容不得提升为 confirmed/high；当讨论只有线索时，应保守降级
  或不输出。

### 4. 机器校验是进入下一轮的门槛

- batch 先经过适用于本轮的 schema/record 验证：字段、枚举、`record_id`、
  issue 对应关系、source 结构、非 bot、URL 回链和批内/跨批冲突。
- 校验通过不代表语义正确，只代表 batch 可以被合并或继续交给语义核查。
- 校验失败时 worker 必须针对具体错误重跑或修正；不能由合并脚本静默丢弃记录，
  也不能由其他 worker 猜测缺失内容。
- 通过验证的 batch 才能作为合并输入。`merge_batches.py` 是 batch 抽取结果进入
  canonical KB 的合并入口；KB 修正仍分别使用 `prune_records.py` 和
  `apply_record_changes.py`，不手工改写 `knowledge_base.json`。

### 5. 独立语义核查的交接

- 语义核查 worker 读取原 slice、candidate batch 和冻结规则，判断是否漏记、
  编造、颠倒结论、把 hedging 当确认、status/confidence 使用错误或 PR/Timestamp
  证据不准确。
- 核查 worker 不直接改写 canonical KB。它输出明确的 reviewed edits 或
  verdict manifest，并保留 `record_id`、问题、依据和建议操作。
- 抽取 worker 与核查 worker 的判断冲突时，不能按“后一轮覆盖前一轮”处理。
  有新证据时记录新证据；仍无法裁决时进入第三方裁决或人工审核。
- QA/核查的输入和统计要说明样本选择方式。抽样结论用于校准流程，不替代
  被审记录的具体证据。

### 6. 人工审核和 canonical 更新

- 删除、状态变化、maintainer 结论冲突、来源失效、reopen/时效性裁决等高影响
  变化必须由人工批准，或先形成明确的人工 review manifest。
- 人工批准后只通过现有入口应用：
  - `prune_records.py` 删除整条记录。
  - `apply_record_changes.py` 修改允许字段或追加 source。
  - `merge_batches.py --update` 或 `--update-from` 用完整 batch 覆盖候选记录。
- 更新必须保留理由、输入范围和备份；一次性 manifest 不作为 canonical 数据源。
- 合并后重跑 schema/source/eval 门槛，并更新 KB/向量 provenance。

### 7. 运行材料的保存边界

- **长期规范**：稳定规则放 `docs/DESIGN.md` 和 `data/author_weights.json`。
- **可重复流程**：worker 输入输出、校验、审核和发布约定放本文件。
- **实际执行结果**：覆盖率、失败、数量、决议和最终结论放
  `docs/PROGRESS.md`、audit 文档或 `docs/CLEANUP_LOG.md`。
- **一次性任务材料**：本轮 brief、slice、batch、临时 manifest、checkpoint 和
  QA 明细可放 `data/generated/` 或 review/release artifact；不自动承诺提交。
- Agent 的完整对话原文不是工程资产，不作为复现依据；复现依据应是
  frozen rules、实际输入文件、输出 batch、验证结果和审核 manifest。

2016–2023 的抽取 brief 是本次 backfill 的一次性材料，位于
`data/generated/historical_backfill_extraction_brief.md`；它受 `.gitignore`
约束，不是长期规范。长期规则仍以 `DESIGN.md` 为准。

## 五轮流程（2026-11-27 实际走过的）

### 第 0 轮：抓取（确定性）

- 索引：`scripts/fetch_index_search.py`（Search API，需只读 PAT；2026-11-29
  起唯一建索引路线，HTML 路线 `scripts/fetch_issues.py` 已删除），按关闭日期分
  5 段抓（GitHub 搜索上限 1000 条，必须分段；超 1000 条时拒绝执行；第 10 页
  写完后停止请求，避免 901–1000 条时第 11 页返回 422），结果
  `data/issues_index_2023-2026.json`。
- 正文 + 全量评论：`scripts/fetch_api.py`（token 从 stdin 读，不落盘），REST
  分页，每 25 个 issue 存一次断点，可断点续抓。结果
  `data/issues_raw_api.json`（1,627 个 issue、11,588 条评论）。
- 切片：`scripts/split_api.py`，按 issue 号排序切成 33 片（每片 50 个），
  `data/api_slices/slice_01..33.json`。
- 点赞：`scripts/fetch_reactions.py`，结果 `data/comment_reactions.json`
  （11,585/11,588 条评论；3 条顽固拿不到）。
- Timeline：`scripts/fetch_timeline.py`，结果 `data/issues_timeline_api.json`
  （31,909 条事件）；`--out` 指到其他目录时，`timeline_skipped.json` 写到同一
  目录。REST timeline 给得出关闭者与时间、标签历史，给不出
  "closed in #PR"（全库 1,814 个 closed 事件 commit 字段全空）。

### 第 1 轮：抽取（非确定性——差异的主要来源）

- 33 个并行 worker，各按 DESIGN.md §3 的规则抽一片，写
  `data/knowledge_full_batch_01..33.json`。14 字段 schema，record_id
  `PS-<issue>-<seq>`，summary/detail 用英文，出处给精确评论链接，绝不编造
  issue 号。
- 合并：`scripts/merge_batches.py`，校验唯一性、14 字段、无空来源、无 bot
  来源，写 `data/knowledge_base.json`。首次合并：2,019 条、1,289 个 issue、
  338 个零记录 issue。**2026-11-29 起为增量合并**：以现有 KB 为基底，新批次
  按 record_id upsert；内容冲突时默认保留 KB 版，须用 `--update <record_id>`
  （或 `--update-from <文件>`）显式指定才覆盖。

### 第 2 轮：置信度复核（半确定性：规则定，逐条判断不定）

- 01–11 批复核：按 contributor / sdwheeler / 提问者确认规则升级，253 升、0 降。
- Reactions 复核：28 条候选逐条读原文，9 升；PS-10983-3 由用户决定升 high。
  规则：单一来源评论 +1 ≥ 5、内容实质、确实确认结论；票数不累加；玩笑、抱怨、
  情绪评论不算来源。
- batch_15 复核：34 条 medium，17 升。

### 第 3 轮：全量 AI 核查（非确定性）

- 7 组覆盖 33 批，逐条对照切片原文，338 个零记录 issue 全部复查；共改 364 条
  记录（降级 17、升级 5）。抓到的最重错误：编造引文/报错/命令、结论颠倒、
  hedging 当确认、双引号内意译当逐字引文。
- 用户随后拍板四条口径（见附录 C.3），并补录 8 条漏记（路由类）。

### 第 4 轮：PR / Timeline 核查（确定性脚本 + 人工裁决）

- PR 状态横扫：`scripts/verify_pr_status.py`，125 条候选、121 个引用逐个调
  API 核对。净改 2 条 status + 2 处归因修正（报告已删除，仅存于 git 历史）。
- Timeline / PR 复核：`scripts/fetch_pr_refs.py`（搜索 API，390 个 resolved
  相关 issue，184 个引用、144 已合入）+ `scripts/check_prs.py`（98 个被引用
  PR 的合入状态）+ `scripts/build_timeline_review.py`（176 个标记 issue）。
  176 个标记逐条裁决，改动 14 条记录（5 条 status、8 条措辞、1 条 detail 改写）。
  报告、改动清单与对照表已删除，仅存于 git 历史；主审复核修正的口径见附录 C.3，
  撤销逻辑见 `scripts/apply_timeline_changes.py` 的 `REVERT_STATUS`。
- 关键方法结论（已两次证伪、一次证实）：
  - REST timeline 与 GraphQL `timelineItems` 都不返回 `CrossReferencedEvent`。
  - 修复 PR 的发现此前走搜索 API（`q=<issue 号> type:pr`）。
  - **GraphQL `ClosedEvent.closer` 直接给得出"closed in #PR"**（2026-11-28
    用户给临时 PAT 实测：#26277→#26291、#27969→#28141、#14054→#25497，
    均为已合入；#14054 首次关闭为 stale-bot、closer 为 null，以最后一次
    关闭为准）。核查优先走 closer，搜索 API 退为兜底。批量脚本
    `scripts/fetch_closer.py`（2026-11-28 写成并实测通过，三例复现），
    验证脚本 `scripts/test_closer.py`。
- 核查触发规则（2026-11-27 晚用户决定）：按证据缺口按需触发，不批量抓取。
  带 Resolution-Fixed 标签且串内确认不了合入的才验证；其他 issue 仅当串内
  提到已修复但不明确时才按需验证。

### 第 5 轮：措辞统一与验收

- Fix 验证标准句式：`Fix confirmed by PR #<N> (merged <YYYY-MM-DD>).`，
  接在原有 confidence_reason 之后；已用其他措辞写明的，不必改写。
  2026-11-28 执行 4 条（PS-14054-1/-3、PS-8106-1、PS-9552-2），脚本
  `scripts/apply_fix_wording.py`（一次性脚本，已于 2026-11-28 按用户决定
  从仓库删除；执行记录见本轮与 DESIGN.md C.3），改前备份已于 2026-11-29
  删除（仅存于 git 历史）。
- 验收：`scripts/eval_bm25.py` 在 7,880 条 active KB 上须保持 combined 131/159；
  旧 2,028 条时代的 57/60 只作历史基线。

## 向量 / rerank 运行（可选阶段）

向量检索和 reranker 不是 BM25 smoke check；该 check 由
`scripts/eval_bm25.py` 默认评估 combined 159，当前 **131/159**。历史旧实验见
`docs/VECTOR_RESULT_OLD_2026-11-30.md` 与
`docs/RERANK_RESULT_OLD_2026-12-17.md`；这里只保留重跑所需的操作说明。

### 依赖与资源

- 先装 **CPU 版 torch**，再装 `requirements.txt`；顺序反了会让
  sentence-transformers 从 PyPI 拉 CUDA 版 torch。
- `/tmp` 很小（或 tmpfs）时，给 pip 指定构建目录：
  `TMPDIR=~/workspace/tmp pip install ...`。
- 编码峰值约 2.5–3 GB 内存，机器至少留 4 GB；磁盘预留约 5 GB
  （torch、模型缓存和向量文件）。
- 第一次运行会下载 `BAAI/bge-m3`（以及 reranker 模型）到
  `~/.cache/huggingface`，之后可离线复用。

### 编码（KB 变更后必须重跑）

KB 记录变化后，旧的 `.npz` 与 `record_ids` 就和 KB 不对齐了，必须重新编码：

```bash
# 冒烟：验证依赖、模型下载和内存
.venv/bin/python scripts/embed_bge_m3.py --limit 5

# 全量：当前 7,880 条记录；向量文件大小需重编码后实测
.venv/bin/python scripts/embed_bge_m3.py
```

期望输出包含 `records: 7880`、`encoded (7880, 1024)`；写盘是原子的，失败不会
留下半个 `.npz`。

### 评估

先跑 BM25 基线，确认评估脚本本身正常：

```bash
.venv/bin/python scripts/eval_vector.py --split formal --mode bm25
.venv/bin/python scripts/eval_vector.py --split extended --mode bm25 \
    --out /tmp/eval_vector_ext_bm25.json
.venv/bin/python scripts/eval_vector.py --split historical --mode bm25 \
    --out /tmp/eval_vector_historical_bm25.json
```

当前 7,880 条 active KB 的 BM25 基线为 combined **131/159**；
formal 54/60、extended 29/49、historical 48/50。

再跑三种检索和 reranker：

```bash
# 正式集：BM25 / 向量 / 混合
.venv/bin/python scripts/eval_vector.py

# 扩展集：BM25 / 向量 / 混合
.venv/bin/python scripts/eval_vector.py --split extended \
    --out data/generated/eval_vector_ext_result.json

# reranker：正式集与扩展集，一次跑四种模式
.venv/bin/python scripts/eval_rerank.py --split formal
.venv/bin/python scripts/eval_rerank.py --split extended \
    --out data/generated/eval_rerank_ext_result.json
```

输出都写到 `data/generated/`，文件清单和字段说明见
`data/generated/README.md`。当前结论：向量/混合值得作为检索候选；全局 reranker
不接入，**issue-locked + CE** 是 Q&A 记录选择器的下一轮候选（扩展集
answerable 35/35、记录级 35/35、记录级 MRR 0.829、CPU 约 1.0 秒/查询）。

### 排障

- **OOM / 进程被杀**：内存不足；换更大内存的机器，不要指望调小 batch 解决。
- **pip 装了 CUDA 版 torch**：先 `.venv/bin/python -m pip uninstall torch`，按 CPU 索引重装，再装
  `requirements.txt`。
- **模型下载失败**：确认能访问 huggingface.co；把 `~/.cache/huggingface`
  拷到新机器可离线复用。
- **`FileNotFoundError: ...vectors_bge_m3.npz`**：全量编码没跑或没跑完；
  先执行 `scripts/embed_bge_m3.py`。

## 扩展到新时间窗（主要应用）

以扩展到三年前至今的全部已关闭 issue 为例（即抓取 2023-11-27 之前已关闭的
issue），步骤与初建相同，只是输入换成新时间窗：

1. 冻结规则：用同一版 DESIGN.md、author_weights.json、eval.json（formal split）。
2. 抓取新时间窗：先由 `fetch_index_search.py --out` 写独立
   `data/issues_index_<窗口>.json`（每段少于 1000），再由
   `fetch_api.py --index` 抓详情，并继续抓 reactions、timeline；新切片、新批次编号顺延（record_id 含 issue 号，
   跨时间窗不会冲突）。
3. 抽取、复核、核查：同一 brief、同一规则、同一脚本（第 1–4 轮）。
4. **合并是增量的，不要直接替换旧库。** 新批次文件当参数显式传入
   `scripts/merge_batches.py`，合并进 `data/knowledge_base.json`（仓库里
   不保留 batch 文件）；已有的记录不动，只新增新时间窗的记录。（2026-11-29 起脚本本身
   已实现此语义：冲突默认保留 KB 版，`--update` 显式覆盖；此前脚本是全量
   重建，与本条意图不符，已修正。）
5. 跑 `scripts/eval_bm25.py` 当 BM25 smoke check：7,880 条 combined 基线 131/159；
   全检索候选另外用 combined 159 case 的 vector/hybrid/rerank 结果验收
   不变，视为质量等价；新时间窗的 case 可后续补进评估集。
6. 刷新 MVP：`scripts/build_mvp.py`（默认合并 `data/` 下全部 `issues_index*.json`，多窗口的索引页一次生成；`--index` 可指定文件）；网页版 Space 随之刷新。

## 产品检索入口与最小 API

职责边界：

- `scripts/eval_bm25.py` / `eval_vector.py` / `eval_rerank.py`：**只评测**，
  读取 `data/eval.json`，计算 pass、Recall、MRR、delta、latency。
- `scripts/retrieval.py`：**产品检索核心**，供 FastAPI、MCP、CLI 和 worker
  调用；唯一拥有模型生命周期、向量/KB 校验和 query cache。
- `scripts/search_kb.py`：**CLI smoke/调试入口**，不包含检索实现。
- `scripts/test_retrieval.py`：核心单元测试。

评测与产品共享 `RetrievalEngine` 的纯函数逻辑（RRF、cosine、vector
validator），但产品调用方不得直接导入 `eval_*.py`。

`scripts/retrieval.py` 的入口：

```python
from retrieval import RetrievalEngine

engine = RetrievalEngine()
results = engine.search(query, mode="global_rerank", top_k=5)
```

模式：`bm25`、`vector`、`hybrid`、`global_rerank`。`global_rerank` 是当前
生产候选，固定使用 BM25/vector 各 Top-50、RRF Top-20 和 cross-encoder Top-5。
`RetrievalEngine` 惰性加载模型、复用进程内 cache，并严格校验向量 record_id
与 KB 对齐。FastAPI/MCP/CLI 应构造一个长期存活的 engine，而不是每次请求重建。

最小 HTTP service 位于 `api/main.py`：

- `GET /`：薄前端 `mvp/index.html`
- `GET /health`：进程 health
- `GET /ready`：KB 数量、向量文件可用性、支持模式
- `GET /stats`：record/issue 数和模式
- `GET /search?q=...&mode=global_rerank&top_k=5`：统一检索

开发启动：

```bash
.venv/bin/python scripts/build_mvp.py
.venv/bin/python -m uvicorn api.main:app --reload
```

`mvp/index.html` 现在是仅约 4 KB 的薄静态客户端，已进 git；重新生成只用于
更新 UI 模板，不再把 KB/向量嵌入 HTML。

服务不在此阶段实现认证、SQLite、MCP 或固定硬超时；部署环境可由反向代理
或云平台补超时、限流与认证。

`vectors_bge_m3.npz` 是 gitignored 派生物，未部署它时 API 以
BM25-only degraded mode 启动。若要启用 vector/hybrid/global_rerank，需重建、
挂载或下载与当前 KB SHA 对应的向量文件，并设置 `PSKB_VECTORS_PATH`。
模型初始化与推理由引擎锁保护，避免并发冷启动构造多个大模型实例；这一约束
优先保证服务稳定性，吞吐扩展应通过进程/工作线程而不是并行共享同一模型。

## 重建（同一时间窗推倒重来）

与扩展走同一套流程，区别只在第 4 步：**不要直接替换旧库。** 以现有
`data/knowledge_base.json` 为金标准，逐条 diff 做 reconciliation：只合并不
一致的地方，逐条裁决，不盲目覆盖；再跑评估当验收门。

## 哪里会不一致（预期差异点）

- 记录措辞与拆分粒度：同一串讨论，重跑可能拆成不同条数、不同写法。
- 边界判断：workaround vs answer、known_limitation vs resolved 的临界 case。
- 置信度：medium/high 边界的个案判断。
- 以下个案决定重跑不会自动重现（只存在于核查报告、DESIGN.md C.3 与记忆里，
  须人工复核时对照）：PS-10983-3 升 high、PS-26277-1 两次反转、PS-26458-1
  恢复 resolved、8 条路由类补录、PS-27346-1 降级、A 组 7 条 workaround 翻转
  被主审撤销。
- 结论层面大体一致，尤其是 high 置信度、有 maintainer 确认或合入 PR 背书
  的核心记录。

## 已知缺口（重建时不要当成 bug 修掉，要带着走）

- 8 个 issue 各缺 1–2 条评论（评论被删，API 拿不到）：#11147、#12784、
  #21318、#23993、#25261、#25300、#25461、#25588。
- 3 条评论拿不到 reactions：ID 1841947014、1501096095、2719200109。
- 36 条 resolved 记录在 confidence_reason 里提到 PR 号但未写合入日期——2026-11-28 晚已完成核查与统一：重算为 35 条提到本仓库真实 PR（文档的 36 是约数，含 PS-20895-1 的“PR #19903”误称——#19903 实际是 issue，已改为“issue #19903”）；28 条追加标准措辞 `Fix confirmed by PR #N (merged YYYY-MM-DD).`，7 条不改（回归来源 PR、设计定论本身即决议、理由已写明合入日期、或所指 PR 与 resolved 依据无关）。知识库由 2,027 条增至 2,046 条时一并应用，评估重测仍 57/60（2026-12-01 清理后 2,043 条；2026-12-05 再清理后 2,028 条）。
- 约 22 条漏记候选——2026-11-28 晚已完成复核：审计点名的未定夺候选实际是 29 条（16 强 + 3 弱 + 10 边界，文档“约 22 条”是约数），补录 19 条、不补 10 条（#26366 截图文字不可读、#26635 纯重复指向、#26071 纯文档指路且 Enhancement 标签禁 answer 等）。知识库由 2,027 条增至 2,046 条（1,315 个 issue），评估重测仍 57/60（2026-12-01 清理后 2,043 条；2026-12-05 再清理后 2,028 条）。
- 正式评估三处旧账未定：Ctrl+Z、PWD 应拒答用例的期望值，#13129 的去留。
- 无显式 "Fix #N" 的修复 PR（如 #19742 的 #26120）对串内、timeline、搜索
  三个渠道均不可见。

## 清理与改写知识记录（人工修正 KB）

`knowledge_base.json` 是金标准，不能手工编辑；修正必须先形成审核结论，再用脚本
应用，并保留备份、日志和评估结果。

### 什么时候用哪个脚本

| 工具 | 适用场景 | 不适用 |
|---|---|---|
| `scripts/apply_record_changes.py` | 保留 record，改 `summary` / `detail` / `type` / `status` / `confidence` / `confidence_reason`，或追加 source | 删除 record；删除已有 source |
| `scripts/prune_records.py` | 按明确的 `record_id` 列表删除整条记录（例如过期/重复 workaround） | 改写内容 |
| `scripts/merge_batches.py --update` | 用完整新 batch 重新抽取/覆盖记录 | 小范围清理；默认冲突会保留 KB 版 |

常见流程：过期 workaround 需要删除时走 `prune_records.py`；一条记录仍然保留、但要
替换为当前知识（例如 `#26061` 的 macOS 安装知识）时走 `apply_record_changes.py`。
一次清理不要把一次性 manifest 放进 `data/`：manifest 是审核过程的临时产物，不是
持久源数据；需要保留时放 review/commit 附件，或完成后删除。

### `apply_record_changes.py` 的工作流

1. 审核要保留的记录，写一个临时 manifest，例如 `/tmp/reviewed-edits.json`：

   ```json
   [
    {
     "record_id": "PS-26061-1",
     "issue_number": 26061,
     "set": {
      "type": "answer",
      "status": "resolved",
      "confidence": "high",
      "summary": "English summary...",
      "detail": "English detail...",
      "confidence_reason": "Why this confidence..."
     },
     "sources_add": [
      {
       "author": "Microsoft Learn",
       "author_association": "NONE",
       "is_maintainer": false,
       "url": "https://learn.microsoft.com/..."
      }
     ]
    }
   ]
   ```

2. 先 dry-run 并检查输出：

   ```bash
   python3 scripts/apply_record_changes.py \
       --changes /tmp/reviewed-edits.json --dry-run
   ```

3. 再应用；备份默认写 `data/generated/knowledge_base_pre_edit.json`，建议用本轮
   专用文件名：

   ```bash
   python3 scripts/apply_record_changes.py \
       --changes /tmp/reviewed-edits.json \
       --backup data/generated/knowledge_base_pre_edit_round.json
   ```

4. 脚本会校验 14 字段、source 数量/非 bot、字段可改范围，原子替换 KB；
   `record_id` / `issue_number` / `issue_title` / `issue_url` / `labels` /
   `closed_at` / `timeline_fully_covered` 受保护。重复执行同一 manifest 是 no-op。
   当前 `sources_add` 只追加 source，不支持删除 source；删除 source 需要另行扩展
   工具，不能手工改 JSON。

5. 删除记录用另一个脚本，显式列出 ID 和理由：

   ```bash
   python3 scripts/prune_records.py \
       --remove PS-25865-4 PS-25865-5 \
       --reason "Remove obsolete workarounds" \
       --backup data/generated/knowledge_base_pre_prune_round.json
   ```

6. KB 变化后重新编码向量（`embed_bge_m3.py`），重跑正式集、向量/混合和 rerank
   评估；检查 eval set 中是否仍有指向已删除 record 的 `expected_record_id`，
   如有则同步删除/改标，并在 `docs/CLEANUP_LOG.md`、`docs/CLEANUP_AUDIT.md` 和
   相关计数文档中记录。

官方文档 source 的约束见 `docs/DESIGN.md` §3.5.1：只允许 Microsoft Learn 官方
PowerShell 文档，记录仍须保留至少一条本 issue/评论/PR source，`confidence_reason`
写明具体依据和版本。

## 数据文件清单

各文件的详细说明（作用、字段、产生者、使用者、注意事项）见
`data/README.md`。

抓取输出（脚本中间产物，不进 git；不要手改，可重抓，不必长期保留）：
`data/issues_index_2023-2026.json`（进 git）、`data/issues_raw_api.json`、
`data/issues_timeline_api.json`（两个原始语料文件均已于 2026-11-29 从
本机删除，需要时用 `fetch_api.py` / `fetch_timeline.py` 重抓或从 Release
快照包 `raw-data-2026-11-26` 恢复）。

衍生文件：`data/knowledge_base.json`（金标准）、
`data/eval.json`（统一评估集：formal 60 / extended 49）；
评估结果由脚本写到 `data/generated/`（本地，不进 git）。核查报告与改动清单（`data/timeline_pr_sweep.md`、
`data/pr_status_sweep.md`、`data/timeline_pr_changes.json`）与采集报告
`data/fetch_report.md` 已于 2026-11-29 删除，仅存于 git 历史；核查教训已移入
附录 C.3。

脚本：`scripts/` 下可复用的脚本全部保留（含 `fetch_api.py`、
`split_api.py`、`fetch_reactions.py`、`fetch_timeline.py`、`fetch_pr_refs.py`、
`fetch_crossrefs.py`、`check_prs.py`、`verify_pr_status.py`、
`fetch_closer.py`、`fetch_index_search.py`、
`build_timeline_review.py`、`apply_timeline_changes.py`、`merge_batches.py`、
`bm25.py`、`eval_bm25.py`、`build_mvp.py`、`test_closer.py`、
`embed_bge_m3.py`、`eval_vector.py`、`eval_rerank.py`、`eval_cases.py`、
`rerank.py`、`prune_records.py`、`apply_record_changes.py`）。
一次性脚本 `scripts/build_batch_25.py` 与 `scripts/apply_fix_wording.py` 已于
2026-11-28 按用户决定删除（减少维护成本；执行记录见 DESIGN.md C.3 与第 5 轮，
备份文件保留）。Token 只经 stdin 传给进程，绝不写入任何文件、日志与记忆。
