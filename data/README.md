# data/ — 数据文件说明

本目录只保留**进 git 的源数据**和**`generated/` 下的本地生成物**。
抓取/切片类中间产物不在当前工作树中；需要时按主 `README.md` 的复用手册
重抓，或从 Release 快照包恢复。

| 文件 | 进 git | 大小 | 产生者 | 主要使用者 |
|---|---|---|---|---|
| `README.md` | 是 | — | 人工维护 | 人工查阅 |
| `knowledge_base.json` | 是 | 3.4 MB | `merge_batches.py`、人工核查修正 | `bm25.py`、`eval_formal.py`、`eval_vector.py`、`build_mvp.py` |
| `issues_index.json` | 是 | 0.9 MB | `fetch_index_search.py` | `build_mvp.py`、`fetch_api.py`、`fetch_timeline.py`、`fetch_pr_refs.py`、`fetch_crossrefs.py`、`build_timeline_review.py` |
| `author_weights.json` | 是 | 9 KB | 人工维护（冻结规则） | 抽取与核查时人工/模型查阅，**没有脚本读取它** |
| `eval_formal.json` | 是 | 9 KB | 人工维护（验收集 v2） | `eval_formal.py`、`eval_vector.py` |
| `eval_vector_ext.json` | 是 | 17 KB | 人工维护（向量实验扩展集，2026-11-29） | `eval_vector.py --cases` |
| `generated/` | 否（README 除外） | ~12 MB | 向量/评估脚本 | `eval_vector.py`、人工查阅；清单见 `generated/README.md` |

## knowledge_base.json — 知识库本体（金标准）

2,028 条记录，覆盖 1,313 个 issue；每条 14 个字段（`record_id`、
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

## issues_index.json — issue 索引（一个时间窗）

1,627 个 issue（PowerShell/PowerShell 2023-11-27 至 2026-11-26 间已关闭），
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
抓新窗口前先 `mv data/issues_index.json data/issues_index_<旧窗>.json`
（不要 `cp`，否则新旧混合），详见主 README 复用手册第 0 步。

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

## eval_formal.json — 正式评估集（验收门）

60 条 case：duplicate 25、qa 22、decision 11、abstain 2；每条含
`kind`、`query`、`expected`。这是验收标准：`eval_formal.py` 必须跑出
57/60（Recall@5 0.98、MRR 0.88），Dockerfile 默认也跑它当冒烟测试。
`eval_vector.py` 复用同一套题做三方对照。

评估结果由 `eval_formal.py` 写到
`data/generated/eval_formal_result.json`（本地生成物，不进 git）。

## eval_vector_ext.json — 向量实验扩展集（不进验收门）

49 条 case，用于判断向量检索是否值得接入，**不替代** `eval_formal.json`
的 60 条正式验收门。构成：`paraphrase_qa` 17、`exact_term` 8、
`paraphrase_decision` 10、`abstain_far` 8、`abstain_near` 6。

字段：`id`、`kind`（qa / decision / abstain）、`category`、`query`、
`expected`（期望 issue 号；abstain 为 `null`）、`expected_record_id`
（记录级诊断）、`note`。通过规则与正式集一致：期望 issue 出现在 Top-5
即通过；`expected_record_id` 只用于额外的记录级指标，不改变通过规则。

用途：
`eval_vector.py --cases data/eval_vector_ext.json --out data/generated/eval_vector_ext_result.json`。
BM25 基线为 32/49（paraphrase_qa 15/17、exact_term 8/8、
paraphrase_decision 7/10）；向量/混合应重点改善 paraphrase 类，同时
保持 exact_term 不退化。abstain 的 14 条只表示“KB 里没有答案”，不表示
现实中不支持该平台；主题已逐条核对不在 1,627 个 index 标题与 2,028 条
记录正文中。

## generated/ — 本地生成物目录

所有脚本生成的本地文件统一放在 `generated/`；该目录除 `README.md` 外
全部被 `.gitignore` 排除，也不进 Docker 镜像。当前文件清单、格式、
产生者与重建命令见 **`data/generated/README.md`**。

当前包含（2026-12-01）：

- `vectors_bge_m3.npz`：`embed_bge_m3.py` 生成的向量矩阵（2,028×1024，
  float32，约 8.5 MB）及对应的 `record_ids`。
- `eval_formal_result.json`：`eval_formal.py` 的正式评估输出。
- `eval_vector_result.json`：`eval_vector.py` 在正式集上的三方对照结果。
- `eval_vector_ext_result.json`：`eval_vector.py` 在扩展集上的结果。
- `eval_rerank_result.json`：`eval_rerank.py` 在正式集上的 rerank 对照。
- `eval_rerank_ext_result.json`：`eval_rerank.py` 在扩展集上的结果。
- 结果解读与判定见 `docs/VECTOR_RESULT.md` 与 `docs/RERANK_RESULT.md`。
