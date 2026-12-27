# 进度与待办

最后更新：2026-12-26。

时效性审核标准见 `docs/APPLICABILITY_REVIEW_STANDARD.md`（2026-12-24）；
当前进展归档见 `docs/APPLICABILITY_REVIEW_AUDIT_2026-12-24.md`
（QA12 已达停止条件，人工复核完成，删除已执行）。
下一阶段的三项主要 gap 与实施顺序已记录在 `ROADMAP.md`：补齐 closed/open
issue、实现自动增量更新、再根据真实 workload 选择并验证云部署。

> **交接重点**：2016–2023 历史窗口已完成时效性清理和用户人工复核：
> 7,802 → 5,859 条；随后与 2023–2026 窗口完成语义去重并合并到 active
> `data/knowledge_base.json`。最终 active KB 为 **7,880 条 / 6,174 个 issue**。
> `knowledge_base_2016-2023.json` 保留为清理后分区归档。旧试合并 formal BM25
> 57→54 的回归仍是下一阶段的检索风险，需要重建索引并重新评估。

## 当前状态

### Active KB（已合并，待重建索引/评估）

- Active KB：`data/knowledge_base.json` — **7,880 条**，覆盖 **6,174 个 issue**，
  closed_at 2016-01-22 至 2026-11-25。
- Active KB 由清理后的 2016–2023 分区 5,859 条和 2023–2026 分区 2,021 条组成；
  两个来源的 record_id 无交集，合并后按 record_id 排序。
- 现有索引：`data/issues_index_2023-2026.json` — 1,627 个 closed issue，closed_at 2023-11-27 至 2026-11-26。
- 评估集：`data/eval.json` — formal 60 + extended 49 + historical 50。
  当前 combined BM25 **131/159**；formal BM25 **54/60**、MRR 0.81。
- 生产检索仍以 BM25 为 baseline；当前实现候选是 BM25 + vector → RRF →
  global rerank，combined rerank **145/159**；尚未接入生产。

### 2016–2023 历史窗口（已清理、已合并、保留分区归档）

- 索引：`data/issues_index_2016-2023.json` — **10,759** 个 closed issue，
  closed_at 2016-01-20 至 2023-11-26；与现有索引 **0 重叠**。
- 历史 KB：`data/knowledge_base_2016-2023.json` — **5,859 条记录**，
  覆盖 **4,865 个 issue**；这是最终 active KB 中该时间窗口的分区归档。
- 历史窗口分析范围由 `data/issues_index_2016-2023.json` 的 10,759 个 issue
  唯一表示；不再维护冗余的 `analyzed_issues_2016-2023.json`。
  - 12 轮 QA 后，最终人工复核结果为 CURRENT 5,867 / HISTORICAL_ONLY 1,935 /
    UNCERTAIN 0；用户批准后删除 1,935 条，历史 KB 变为 5,867 条。
  - 语义去重第一、二批又删除旧分区重复记录，并将 `PS-18310-1`
    / `PS-20742-1` 的 canonical 内容更新，历史分区最终为 5,859 条。
  - 2023–2026 分区从 2,028 条经历史既有清理和本轮语义去重后为 2,021 条。
  - 最终合并结果：**7,880 条记录 / 6,174 个 issue**；record_id overlap = 0。

## 2016–2023 历史补齐：已执行

所有中间数据在 `data/generated/`（除 README 外都被 gitignore）。

| 产物 | 数量 | 文件 |
|---|---:|---|
| raw issue/评论 | 10,759 issues / 67,273 comments | `data/generated/issues_raw_api_2016-2023.json` |
| timeline | 10,759 issues / 183,266 events | `data/generated/issues_timeline_api_2016-2023.json` |
| reactions | 67,273 comment ids | `data/generated/comment_reactions_2016-2023.json` |
| slices | 216 × 50 issues | `data/generated/api_slices_2016-2023/slice_01..216.json` |
| extraction batches | 216 batches / 7,802 records | `data/generated/historical_knowledge_batches/batch_001..216.json` |
| old combined trial KB | 9,830 records / 7,791 issues | `data/generated/knowledge_base_combined_2016-2026_trial.json`（清理前历史产物） |
| final active KB | 7,880 records / 6,174 issues | `data/knowledge_base.json` |

### 抓取方式（重要：不全是原脚本）

- **索引**：`scripts/fetch_index_search.py`，Python urllib，Search API，26 个
  Search 日期段；每段 <1000。曾修复“第 10 页后仍请求第 11 页导致 422”的问题
  （当前脚本有改动，未 commit）。
- **raw issue/评论**：`scripts/fetch_api.py`（urllib）抓到约 **9,750** 个 issue；
  之后因连接反复 hang/timeout，用临时 curl HTTP/2 脚本补齐到 10,759。
  URL、输出 schema、checkpoint 一致。
- **timeline**：前 1,700 个用 `scripts/fetch_timeline.py`（urllib），其余用
  临时 curl HTTP/2 脚本；之后发现 curl 分支 `Link` 大小写导致 **78 个长 issue
  只取到 timeline 第一页**，已用 `gh api --paginate` 重抓补齐。当前
  10,759 个 issue 全部有 timeline、0 skipped。
- **reactions**：`scripts/fetch_reactions.py`（urllib）先抓 6,775 条；其余使用
  issue-comments 列表响应自带的 `reactions` summary（临时 Python 脚本）批量补；
  最后 16 条用单条 comment API 补。**67,273/67,273 均覆盖**。
- **抽取**：216 个 50-issue slice，通过 LLM workflow（每批独立 subagent）写 batch；
  不是确定性脚本。
- 全部访问均为 GitHub Search/REST/GraphQL API，没有 HTML 抓取。
- 临时 PAT 曾存于 `/tmp/pskb_github_pat`，用后已删除；PAT 曾出现在对话里，建议撤销/轮换。

### DBNull 定向修正

从 workflow 抽查发现跨批次冲突：早期记录称 7.0 preview 把 DBNull 当 `$null`，
而 #11604 表示该修改在 7.0 GA 前因回归被 revert。用
`scripts/apply_record_changes.py` 修正 3 条，备份在
`data/generated/knowledge_base_2016-2023_pre_review.json`，清单在
`data/generated/historical_review_edits_dedup_dbnl.json`：

- `PS-9561-1`：answer→design_decision；resolved→known_limitation；
  summary/detail 补充 preview.2 生效、后 revert（#11604/#10980/#11648）。
- `PS-10980-2`：summary/detail 改为“7.0 preview.5 临时行为；#11648 已 revert，
  当前 DBNull 与 $null 不同”。
- `PS-11084-1`：design_decision/by_design/high → known_limitation/known_limitation/medium；
  说明 2019 年 by-design 理由早于 revert，且 issue 后以 No Activity 关闭。

## 已做的校验（截至 2026-12-23）

- `data/generated/validate_historical_batches.py`：对 216 个 batch 校验
  14 字段、type/status/confidence 枚举、record_id 格式/唯一/seq 连续、
  issue 存在、issue_title/url/labels/closed_at/timeline_fully_covered 与 raw 一致、
  sources 1–6/结构/非 bot/URL 可在 raw 中回链/作者匹配。**216/216，0 error**。
- `scripts/merge_batches.py` 将 216 个 batch 合并为 7,802 条、6,478 个 issue；
  唯一 record_id、非空 sources、无 bot source，按 record_id 排序。
- 新 KB 与现有 KB：record_id overlap = 0，issue_number overlap = 0；
  当时现有 index/KB/eval 未改；旧 formal 60 子集重跑仍为 57/60。
- `PS-11295` 的 title mismatch 是 raw title 有尾随空格、按既有 KB 规则 rstrip；
  已把校验器改为允许尾随空格差异（不是数据修改）。
- 评论计数差异已解释：116 个 issue 的 `comments_extracted` 比 index 少，
  1 个多（#2633，2 vs 1）。从 116 个偏少的 issue 抽 30 个 + 此前 10 个
  核对当前 GitHub API：**REST comments 数 = GraphQL `comments.totalCount` =
  本地 raw 评论数**；只有 issue 对象 `comments` 标量等于旧 index。
  结论：index 计数是含 deleted/hidden 评论的旧标量（GitHub 元数据噪声），
  不是我们漏抓；被删评论内容无法通过公开 API 恢复。证据：
  `data/generated/comment_count_sample30_results.json`。

### 合并前 fact-check：已完成的主要部分

- 2016–2023 时效性审核已完成：QA1–QA12，24 条 UNCERTAIN 全部由用户人工裁决；
  用户批准删除 1,935 条 HISTORICAL_ONLY。
- 语义去重、canonical 修正和 2016–2026 active KB 合并均已执行并归档。
- 合并从 2016–2023 分区与 pre-merge 2023–2026 备份逐对象重建，7,880 个
  record_id 唯一、14 字段 schema 和保留内容逐字段一致。

### 当前仍未做（检索发布前必须继续）

1. **Timeline 内容抽查**：目前只验证了 issue 覆盖、事件数量，并补了 78 个
   长 thread 的第一页；**没有对 10,759 个 issue 逐条比对当前 API 的 timeline
   内容完全一致**。需要用 `gh api --paginate` / REST 抽样或全量核对事件序列/数量，
   特别检查依赖 timeline 事件的结论；不要用历史遗留的 `timeline_fully_covered` 字段作为筛选或证据。
2. **Reactions 独立回查**：67,273 条虽然全覆盖，但只有 **6,775 条**做了
   `fetch_reactions.py`（逐评论 /reactions）与 comments-list summary 的
   交叉比对（0 mismatch）；其余 **约 60,482 条**来自 comments-list `reactions`
   summary，16 条来自单条 comment API。**没有全部独立逐条回查**。需要抽检/全量
   对比 /reactions endpoint（尤其 +1 计数是否会影响置信度复核）。
3. **记录语义审查**：自动校验不验证 summary 是否忠实、type/confidence 是否正确、
   PR 是否真修复、Microsoft Learn 是否真支持陈述；还没有全量人工复核。
4. 以下来源需抽查：
   - `ghost` source：354 条 source 条目，涉及 309 条记录、292 个 issue
     （其中 6 条记录只有 ghost 来源；现有 KB 也有 13 条 ghost source 先例）。
     ghost 是已删除用户占位名，不是 `[bot]`；既有普通讨论也有 release notice。
   - Microsoft Learn source：5 条 / 5 条记录（全部 high）。
   - PR source：34 条 / 33 条记录（全部 high）。
5. **Issue-Enhancement type 规则**：按 DESIGN C.2 的严格文字，带
   `Issue-Enhancement` 的 issue 只应抽 design_decision / known_limitation / workaround；
   当前有 **276 条**违反（answer 229、root_cause 43、troubleshooting 4；
   184 条带 Resolution-Fixed，92 条不带）。DBNull 修正前是 277 条。
   需要决定：改类型、删记录，还是修订文档规则。
6. 评论计数已解释；不需要继续追查为漏抓。当前数据是 GitHub 当前状态，
   不是 issue 关闭时刻快照（用户 2026-12-23 已明确接受）。

## 合并回归（历史风险，已合并但必须重新评估）

清理前，曾把 7,802 条历史 KB 与当时 2,028 条 KB 合并为
`data/generated/knowledge_base_combined_2016-2026_trial.json`（9,830 条）后，
用 `data/eval.json` formal split、BM25 Top-5 口径：

- 当前 KB：57/60，MRR 0.8784
- 合并后：**54/60**，MRR 0.7966
- 新增失败：F-031、F-039、F-049
  - F-031（expected #20892，合并前 rank 2）：Top-5 = #26137(现) / #17858(旧) /
    #14779(旧) / #13613(旧) / #7204(旧)
  - F-039（expected #20400，合并前 rank 4）：Top-5 = #5421 / #5421 / #1543 /
    #21149 / #1543
  - F-049（expected #5699，合并前 rank 5）：Top-5 = #9014 / #16477 / #9461 /
    #9014 / #20129
- 只合并旧窗口中 `confidence=high` 的记录也仅 **55/60**。

原因表现：旧窗口高相关 issue 及同一 issue 的多条记录占满 Top-5，挤掉原 expected issue。
该试合并是未清理数据上的旧结果；active KB 已在用户确认后合并为 7,880 条。
最终数据已重跑 BM25 / hybrid / vector / rerank；159-case 结果已用于选择
global hybrid rerank 候选，详见 `RERANK_RESULT_2026-12-25.md`。

## 后续建议顺序

1. 固化 closed/open issue 覆盖标准，补齐当前 closed backlog。
2. 用代表性 open issue 试验当前知识模型和抽取规则，再全量分类。
3. 实现 `updated_at` watermark 增量同步、候选变更、审核与幂等发布。
4. 用真实 KB 和更新 workload 做云服务/向量搜索架构 spike。
5. 增加 CI/smoke check，并保留 combined 159 与 split 诊断。
6. 处理原 Enhancement type 规则冲突与 ghost/docs/PR source 抽查。

完整目标、验收标准和里程碑见 `docs/ROADMAP.md`。

## 统一检索入口实现（2026-12-26）

- 新增 `scripts/retrieval.py`：`RetrievalEngine` 长生命周期入口，支持
  `bm25` / `vector` / `hybrid` / `global_rerank`。
- 新增 `scripts/search_kb.py`：CLI 与 JSON 输出，可供 shell/API/MCP smoke。
- `eval_vector.py` 已复用核心模块的 RRF 与 cosine 实现，避免评测与产品
  逻辑漂移。
- BM25 mode 不加载 numpy 或模型；其他模式惰性加载一次 query model、
  reranker 和向量矩阵。
- 进程内 bounded query cache 默认 256；向量/KB ID 不一致时显式失败。
- 单元测试 5/5；#9284 在 `global_rerank` CLI 中进入 Top-5。

## 最终合并后的首轮 BM25 基线（2026-12-25）

- Active KB：**7,880 条 / 6,174 issue**。
- Formal BM25：**54/60**，Recall@5 **0.93**，MRR **0.81**。
  - duplicate 25/25、qa 19/22、decision 10/11、abstain 0/2。
- Extended BM25：**26/49**，issue-level Recall@5 **0.71**、MRR **0.56**；
  record-level **20/35**、Recall@5 **0.57**、MRR **0.47**。
- Formal 的四个 answerable 失败仍是 #20892、#9284、#20400、#5699；两条
  abstain（Haiku、z/OS）继续被弱相关平台记录命中。
- 初步诊断：同 issue 多条记录占用 Top-5 可解释 #20400 的部分退化，
  但 #20892/#9284/#5699 仍需要更强的语义排序；abstain 不能用 BM25 解决。
- 归档：`data/generated/eval_merged_formal_bm25_2026-12-25.json`、
  `data/generated/eval_merged_extended_bm25_2026-12-25.json`。
- `historical` diagnostic split 已加入 `data/eval.json`：50 个 case、
  50 个唯一 expected record，覆盖 6 类 record/type 与 2016–2023。首轮 BM25
  **48/50**、Recall@5 **0.96**、MRR **0.90**；record-level **46/50**。
  两个失败分别是 #10512（stderr 重定向后 `$?`）与 #14745（相对
  `FileInfo` 路径与 provider 路径差异），作为下一轮语义检索诊断。
  归档：`data/generated/eval_merged_historical_bm25_2026-12-25.json`。

## 7,880 条向量 / rerank 基线（2026-12-25）

- BGE-M3 向量已重建：`(7,880, 1024)`，float32，L2 normalized。
- 向量文件与 KB provenance：
  - KB SHA：`6c46343f7a3e7b13ec7bf5c86754e5b0a92e38e936dc4fe89a5a692d84dbef8e`
  - 向量 SHA：`5c82be9fe2c145fe0ddb8f22a791775faf2cedc27aa6cddb5af4b878518622f9`
  - `.npz` 不进 git；完整重建/校验方法见 `data/generated/README.md`。
- Vector/hybrid 结果：
  - formal：BM25 54/60、vector 56/60、hybrid 57/60；
  - extended：BM25 28/49、vector 33/49、hybrid 33/49；
  - historical：BM25 48/50、vector 50/50、hybrid 48/50。
- Rerank：
  - formal：global hybrid rerank **58/60**，issue-locked rerank 57/60；
  - extended：global hybrid rerank **37/49**、记录级 34/38，
    issue-locked rerank 33/49、记录级 32/38；
  - historical：global hybrid rerank **50/50**、记录级 49/50，
    issue-locked rerank 48/50。
- 当前候选方案变更为 **BM25 + vector 召回 → RRF → global rerank**。
  `hybrid_issue_locked_rerank` 仍可作为低延迟的同 issue 记录选择器，
  但不能替代 global rerank 的 issue 召回修复。
- global rerank CPU p50 约 3.5–3.8 秒；issue-locked p50 约 0.94–1.21 秒。
- abstain 仍无可靠硬阈值，不能上线固定 score cutoff。
- 详细结果：`docs/RERANK_RESULT_2026-12-25.md`。
- Candidate depth sweep：20 最佳（extended 37/49、p50 3.48s）；30 为
  36/49/5.07s，50 为 36/49/8.19s，故保持 `candidate_top=20`。
- 159 条主评测：BM25 131/159、vector 139/159、hybrid 139/159、
  global hybrid rerank **145/159**。
- `eval_vector.py` 与 `eval_rerank.py` 默认改为 **combined 159**，输出总分
  并同时显示 formal / extended / historical 分项；也可显式选择单个 split。

## 低优先级待办

- **清理历史遗留字段 `timeline_fully_covered`**（2026-12-24 复盘）：它**不是** REST timeline events 完整性，也**不是**修复 PR 是否合入的证据。它来自 2026-11-28 初版 HTML 抓取方案：`scripts/fetch_issues.py` 用 `len(comments) >= issue.totalCommentsCount` 标记 `timelineItems` / `backTimelineItems` 前后窗口合并后评论是否抓全；`scripts/build_mvp.py` 的 false 提示“该 issue 中间评论未完全抓取”即此原义。改用 REST `/issues/{n}/comments` 全量抓取后，`scripts/fetch_api.py` 固定写 `true`，字段成为常量，且不被检索/评估使用；当前 active KB 的 7,880 条均为 `true`。待办：决定移除该字段，或改成明确的评论覆盖字段（如 `comments_fully_covered`）；若要跟踪 REST timeline 事件完整性，另设新字段并独立验证。迁移前不要把现有 `true` 当作任何验证证据。详见 `docs/DESIGN.md` §3.3。

## 关键设计决策（仍有效）

### D1 存储：JSON 文件 + 内存索引

KB 是 JSON 文件（14 字段/record，`record_id` 为 `PS-<issue>-<seq>`）；
当前 active KB 为合并后的 **7,880 条**记录，并保留
`data/knowledge_base_2016-2023.json` 作为 5,859 条的分区归档。
BM25/向量索引在内存中现建；目前没有数据库。active KB 覆盖 6,174 个 issue。

**2026-12-26 存储决策**：7,880 条 / 约 15 MB 继续以
`data/knowledge_base.json` 为唯一 canonical source。未来后端若需要事务、
过滤、分页或并发读取，可由 JSON 派生可重建 SQLite；SQLite 只能是运行时
索引，不能反向成为第二套编辑源。

### D2 内存索引

BM25 索引由 `scripts/bm25.py`（Python 侧）与 MVP 页内 JS 在加载时从 KB 现建；
向量索引即加载进内存的 `.npz` 矩阵，暴力余弦；不落盘。

### D3 检索与评估

BM25 是当前生产路径；hybrid（BM25 + BGE-M3 向量，RRF）是候选；全局 reranker
不接入；issue-locked + CE 是记录选择候选，未上线（详见 `docs/VECTOR_RESULT_OLD_2026-11-30.md`、
`docs/RERANK_RESULT_OLD_2026-12-17.md`）。`data/eval.json` 统一 formal 60 + extended 49；
formal 是 gate，extended 是诊断集，不能用总数混合 gate。

### D4–D6 之前的关键决定

- **事实来源**：源必须可回链；官方 Microsoft Learn 仅按 DESIGN §3.5.1 作为
  补充 source；bot source 不允许；`ghost` 是已删除用户占位名，规则上非 bot，
  但需单独审计。
- **原始数据**：`data/generated/` 的 raw/timeline/reactions/slices/batches
  都是本地中间产物，不进 git；重抓需只读 GitHub 凭据。
- **窗口**：2023-11-27 起 + 2016-01-20..2023-11-26，两个窗口 0 overlap；
  open issues 不在本阶段范围。
- **当前数据时点**：是 GitHub 当前状态，不是 issue 关闭时刻冻结快照
  （用户 2026-12-23 明确接受）。
