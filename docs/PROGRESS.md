# 进度与待办

最后更新：2026-12-23。

> **交接重点**：2016–2023 历史窗口已完成抓取、抽取和结构校验，产出了
> `data/knowledge_base_2016-2023.json`（7,802 条）和 `data/analyzed_issues_2016-2023.json`。
> **还没有合并进现有 `data/knowledge_base.json`**：试合并后的 formal BM25 从
> 57/60 掉到 54/60。下一步优先 fact-check，随后再处理合并/检索策略。
> 现有 `data/issues_index.json`、`data/knowledge_base.json`、`data/eval.json`
> 均未修改。

## 当前状态

### 现有 2026 窗口（保持不动）

- 现有 KB：`data/knowledge_base.json` — 2,028 条，覆盖 1,313 个 issue，314 个 issue 零记录。
- 现有索引：`data/issues_index.json` — 1,627 个 closed issue，closed_at 2023-11-27 至 2026-11-26。
- 评估集：`data/eval.json` — formal 60 + extended 49；formal BM25 **57/60**，MRR 0.8784。
- 生产检索仍是 BM25；hybrid 是候选，issue-locked + CE 是记录选择候选；全局 reranker 不接入。
- 当前 `git HEAD = 234dc83`；2016–2023 数据和新改动尚未 commit。

### 2016–2023 历史窗口（新增，待 fact-check / 待合并）

- 索引：`data/issues_index_2016-2023.json` — **10,759** 个 closed issue，
  closed_at 2016-01-20 至 2023-11-26；与现有索引 **0 重叠**。
- 历史 KB：`data/knowledge_base_2016-2023.json` — **7,802 条记录**，
  覆盖 **6,478 个 issue**；其余 **4,281 个**已分析 issue 无 record。
- 已分析清单：`data/analyzed_issues_2016-2023.json` — 10,759 个 issue 号，
  仅 int 列表；没有 `analyzed` 字段，也不记录零记录原因。
- 最终分布（经 DBNull 修正后）：
  - type：answer 2,211 / design_decision 1,501 / root_cause 1,481 /
    workaround 1,491 / known_limitation 954 / troubleshooting 164
  - confidence：high 5,873 / medium 1,781 / low 148
  - 与现有 KB 的 record_id overlap = 0、issue_number overlap = 0。
- 两个窗口合计：12,386 个 closed issue；如果合并候选 KB，则为 9,830 条记录、7,791 个 issue。

## 2016–2023 历史补齐：已执行

所有中间数据在 `data/generated/`（除 README 外都被 gitignore）。

| 产物 | 数量 | 文件 |
|---|---:|---|
| raw issue/评论 | 10,759 issues / 67,273 comments | `data/generated/issues_raw_api_2016-2023.json` |
| timeline | 10,759 issues / 183,266 events | `data/generated/issues_timeline_api_2016-2023.json` |
| reactions | 67,273 comment ids | `data/generated/comment_reactions_2016-2023.json` |
| slices | 216 × 50 issues | `data/generated/api_slices_2016-2023/slice_01..216.json` |
| extraction batches | 216 batches / 7,802 records | `data/generated/historical_knowledge_batches/batch_001..216.json` |
| combined trial KB | 9,830 records / 7,791 issues | `data/generated/knowledge_base_combined_2016-2026_trial.json` |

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
  现有 index/KB/eval 未改；现有 formal gate 重跑仍 57/60。
- `PS-11295` 的 title mismatch 是 raw title 有尾随空格、按既有 KB 规则 rstrip；
  已把校验器改为允许尾随空格差异（不是数据修改）。
- 评论计数差异已解释：116 个 issue 的 `comments_extracted` 比 index 少，
  1 个多（#2633，2 vs 1）。从 116 个偏少的 issue 抽 30 个 + 此前 10 个
  核对当前 GitHub API：**REST comments 数 = GraphQL `comments.totalCount` =
  本地 raw 评论数**；只有 issue 对象 `comments` 标量等于旧 index。
  结论：index 计数是含 deleted/hidden 评论的旧标量（GitHub 元数据噪声），
  不是我们漏抓；被删评论内容无法通过公开 API 恢复。证据：
  `data/generated/comment_count_sample30_results.json`。

### 明确还没做（下一阶段 fact-check 从这里继续）

1. **Timeline 内容抽查**：目前只验证了 issue 覆盖、事件数量，并补了 78 个
   长 thread 的第一页；**没有对 10,759 个 issue 逐条比对当前 API 的 timeline
   内容完全一致**。需要用 `gh api --paginate` / REST 抽样或全量核对事件序列/数量，
   特别检查 `timeline_fully_covered` 为 true 的记录的结论。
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

## 试合并回归（当前阻塞项，勿直接合并）

把新历史 KB 与当前 2,028 条 KB 合并为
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
**在策略解决并重新评估前，不要覆盖 `data/knowledge_base.json`。**

## 后续建议顺序

1. 先做上面的 timeline / reactions / semantic fact-check（不改当前 KB）。
2. 处理 276 条 Enhancement type 规则冲突与 ghost/docs/PR source 抽查。
3. 设计合并后的检索/排序（或扩一个覆盖历史窗口的评估集），解释 57→54 回归。
4. 只有合并 trial 通过评估后，才更新 docs、重建索引/向量、再考虑生产候选。

## 关键设计决策（仍有效）

### D1 存储：JSON 文件 + 内存索引

KB 是 JSON 文件（14 字段/record，`record_id` 为 `PS-<issue>-<seq>`）；
当前有 2,028 条记录的现有 KB 和 7,802 条记录的 2016–2023 候选 KB（未合并）。
BM25/向量索引在内存中现建；目前没有数据库。两个窗口合计 12,386 个 closed issue；
如果合并候选 KB，为 9,830 条记录、7,791 个 issue。

### D2 内存索引

BM25 索引由 `scripts/bm25.py`（Python 侧）与 MVP 页内 JS 在加载时从 KB 现建；
向量索引即加载进内存的 `.npz` 矩阵，暴力余弦；不落盘。

### D3 检索与评估

BM25 是当前生产路径；hybrid（BM25 + BGE-M3 向量，RRF）是候选；全局 reranker
不接入；issue-locked + CE 是记录选择候选，未上线（详见 `docs/VECTOR_RESULT.md`、
`docs/RERANK_RESULT.md`）。`data/eval.json` 统一 formal 60 + extended 49；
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
