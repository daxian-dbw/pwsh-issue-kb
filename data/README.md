# data/ — 数据文件说明

本目录只保留**进 git 的源数据**和**`generated/` 下的本地生成物**。
抓取/切片类中间产物不在当前工作树中；需要时按主 `README.md` 的复用手册
重抓，或从 Release 快照包恢复。

| 文件 | 进 git | 大小 | 产生者 | 主要使用者 |
|---|---|---|---|---|
| `README.md` | 是 | — | 人工维护 | 人工查阅 |
| `knowledge_base.json` | 是 | ~15 MB | 分区合并、增量抽取、人工核查修正 | `bm25.py`、`eval_bm25.py`、`eval_vector.py`、`build_mvp.py` |
| `knowledge_base_2016-2023.json` | 是 | ~12 MB | 时效性清理后的历史分区归档 | 审计、回滚、分区重建 |
| `issues_index_2016-2023.json` | 是 | ~5.7 MB | `fetch_index_search.py` | `build_mvp.py`、历史窗口抓取/审计 |
| `issues_index_2023-2026.json` | 是 | 0.9 MB | `fetch_index_search.py` | `build_mvp.py`、`fetch_api.py`、`fetch_timeline.py`、`fetch_pr_refs.py`、`fetch_crossrefs.py`、`build_timeline_review.py` |
| `author_weights.json` | 是 | 9 KB | 人工维护（冻结规则） | 抽取与核查时人工/模型查阅，**没有脚本读取它** |
| `eval.json` | 是 | 31 KB | 人工维护（2026-12-21 统一 formal/extended） | `eval_bm25.py`、`eval_vector.py`、`eval_rerank.py` |
| `generated/` | 否（README 除外） | ~21 MB | 向量/评估脚本 | `eval_vector.py`、人工查阅；清单见 `generated/README.md` |

## knowledge_base.json — 知识库本体（金标准）

7,880 条记录，覆盖 6,174 个 issue；每条 14 个字段（`record_id`、
`issue_number`、`issue_title`、`issue_url`、`type`、`summary`、`detail`、
`status`、`confidence`、`confidence_reason`、`sources`、`labels`、
`closed_at`、`timeline_fully_covered`），按 `record_id` 字典序排列。
`summary`/`detail`/`confidence_reason` 为英文；`issue_title` 照抄 GitHub
原标题（2026-11-29 用户决定：issue 自身内容照抄原文，不翻译、不加英文
注释——6 个中文标题保持原样，另有少量记录在正文中引用中文文件名、日文
字符等原始内容——那是 bug 本身的复现材料，不是未翻译的正文）。

使用：BM25 检索（`bm25.py`）、正式评估、向量编码（`embed_bge_m3.py`）、
MVP 生成都只读这一个文件。**不要手工改它**：修正走核查流程
（见 `docs/DESIGN.md` 附录 C.3），合并新批次走 `merge_batches.py`
（增量语义：冲突默认保留库内版本）。

`knowledge_base_2016-2023.json` 是 active KB 中历史窗口的 5,859 条分区归档；
它不作为独立检索入口，但保留用于审计、回滚与从两个分区重建 active KB。
2026-12-24 applicability 审核的逐轮 JSON/CSV/TXT 过程产物统一存放在
`generated/applicability_review_2026-12-24/`，属于本地归档，不进 git。

## issues_index_*.json — issue 索引（按时间窗）

`issues_index_2016-2023.json` 含 10,759 个 issue，
`issues_index_2023-2026.json` 含 1,627 个 issue。各窗口均为已关闭 issue，
每条含 `number`、`title`、`labels`、`state`、`state_reason`（COMPLETED
1,480 / NOT_PLANNED 90 / DUPLICATE 57）、`author`、`created_at`、
`closed_at`、`updated_at`、`url`、`comment_count`（归一化后）与
`comment_count_raw`（列表页原值；46 条为 `null`，归一化时补 0）。文件按
issue 号排序，无任何抓取时间戳字段——在 GitHub 内容不变的前提下重抓可
得到内容相同的文件。

使用：`build_mvp.py` 用它生成 MVP 的索引页（多窗口时合并
`data/issues_index*.json`）；`fetch_api.py`、`fetch_timeline.py` 用它当
抓取范围（`--index`）；`fetch_pr_refs.py`、`fetch_crossrefs.py`、
`build_timeline_review.py` 只读这一个文件。**每个时间窗一个索引文件**：
新窗口应写为独立的 `issues_index_<日期>.json`；不要把不同窗口写入同一文件。

## author_weights.json — 作者权重规则（冻结的判定标准）

抽取与置信度判定用的作者权重：maintainer 名单（25 个账号，以评论的
`author_association` MEMBER/COLLABORATOR/OWNER 判定，并对照官方
Committee 名单）、WG 高频声音、受信任的非 maintainer（如文档作者
sdwheeler）、以及“所有非 bot contributor 均为高权重，等同 maintainer
确认”的规则；bot 权重为零。另含 Enhancement 类 issue 只抽三类记录的
规则。顶层键：`maintainers`、`trusted_non_maintainers`、
`community_expert`、`wg_voices_top`、`rules`、`rules_enhancement`。

注意：**没有任何脚本读取这个文件**——它是给抽取与核查（人工或模型）
查阅的规则文档，规则正文在 `docs/DESIGN.md` 附录 C。改规则要同步改
两处（本文件与 DESIGN.md）。

## eval.json — 统一评估集

159 条 case，统一字段：`id`、`split`、`kind`、`category`、`query`、
`expected`、`expected_record_id`、`note`。顶层 `schema_version` / `splits`
定义：

- `combined`：默认视图，包含全部 **159 条**；`eval_bm25.py` 的 smoke gate
  当前为 **131/159**。
- `split=formal`：**60 条**历史回归诊断集（duplicate 25、qa 22、decision 11、
  abstain 2）。
- `split=extended`：**49 条**，改写/难例诊断集。
- `split=historical`：**50 条**，覆盖清理后的 2016–2023 窗口，包含 6 类
  record/type；仅作 diagnostic。

formal 的 `expected_record_id` 为 `null`（此前没有记录级标签）；extended 保留
`expected_record_id` 记录级诊断。`category` 在 formal 中当前等于 `kind`。
通过规则：期望 issue 出现在 Top-5；`expected_record_id` 不改变通过规则。
两套 split 绝不能用同一个通过率笼统比较。

使用：

```bash
python3 scripts/eval_bm25.py                         # combined 159 + split diagnostics
python3 scripts/eval_vector.py --split formal
python3 scripts/eval_vector.py --split extended
python3 scripts/eval_rerank.py --split formal
python3 scripts/eval_rerank.py --split extended \
    --out data/generated/eval_rerank_ext_result.json
```

统一评估集由 2026-12-21 的 Phase-1 只读审计确认引用完整性后合并；审计报告见
`docs/EVAL_AUDIT.md`。旧的 `eval_formal.json` / `eval_vector_ext.json` 已删除，
git 历史可追溯。

## generated/ — 本地生成物目录

所有脚本生成的本地文件统一放在 `generated/`；该目录除 `README.md` 外
全部被 `.gitignore` 排除，也不进 Docker 镜像。当前文件清单、格式、
产生者与重建命令见 **`data/generated/README.md`**。

当前包含（2026-12-21；以下结果基于旧 2,028 条 KB，7,880 条合并后需重建）：

- `vectors_bge_m3.npz`：`embed_bge_m3.py` 生成的旧向量矩阵（2,028×1024，
  float32，约 8.5 MB）及对应的 `record_ids`。
- `eval_bm25_result.json`：`eval_bm25.py` 的 combined BM25 评估输出。
- `eval_vector_result.json`：`eval_vector.py --split formal` 的三方对照结果。
- `eval_vector_ext_result.json`：`eval_vector.py --split extended` 的结果。
- `eval_rerank_result.json`：`eval_rerank.py --split formal` 的 rerank 对照。
- `eval_rerank_ext_result.json`：`eval_rerank.py --split extended` 的结果。
- 结果解读与判定见 `docs/VECTOR_RESULT_OLD_2026-11-30.md` 与 `docs/RERANK_RESULT_OLD_2026-12-17.md`。
