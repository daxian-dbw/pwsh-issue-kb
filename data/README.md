# data/ — 数据文件说明

本目录是知识库的全部数据。分两类：**进 git 的文件**（小、可交接）和
**脚本的中间产物**（抓取输出，不进 git，用 `.gitignore` 排除，可重抓，
不必长期保留——本机已删，需要时重抓或从 Release 快照包恢复）。

| 文件 | 进 git | 大小 | 产生者 | 主要使用者 |
|---|---|---|---|---|
| `knowledge_base.json` | 是 | 3.4 MB | `merge_batches.py`、人工核查修正 | `bm25.py`、`eval_formal.py`、`eval_vector.py`、`build_mvp.py` |
| `issues_index.json` | 是 | 0.9 MB | `fetch_index_search.py` | `build_mvp.py`、`fetch_api.py`、`fetch_timeline.py`、`fetch_pr_refs.py`、`fetch_crossrefs.py`、`build_timeline_review.py` |
| `author_weights.json` | 是 | 9 KB | 人工维护（冻结规则） | 抽取与核查时人工/模型查阅，**没有脚本读取它** |
| `eval_formal.json` | 是 | 9 KB | 人工维护（验收集 v2） | `eval_formal.py`、`eval_vector.py` |
| `eval_vector_ext.json` | 是 | 17 KB | 人工维护（向量实验扩展集，2026-11-29） | `eval_vector.py --cases` |
| `eval_formal_result.json` | 是 | 12 KB | `eval_formal.py` | 人工查阅（最新成绩） |
| `eval_formal_report.md` | 是 | 10 KB | 人工撰写（2026-11-27） | 人工查阅 |
| `issues_raw_api.json` | 否（本地） | —（已删） | `fetch_api.py` | `split_api.py`、`fetch_reactions.py`、抽取与核查 |
| `issues_timeline_api.json` | 否（本地） | —（已删） | `fetch_timeline.py` | `build_timeline_review.py` |

## knowledge_base.json — 知识库本体（金标准）

2,046 条记录，覆盖 1,315 个 issue；每条 14 个字段（`record_id`、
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
`comment_count_raw`（列表页原值，46 条两者不同）。文件按 issue 号排序，
无任何抓取时间戳字段——在 GitHub 内容不变的前提下重抓可得到内容相同的
文件。

使用：`build_mvp.py` 用它生成 MVP 的索引页（多窗口时合并
`data/issues_index*.json`）；`fetch_api.py`、`fetch_timeline.py` 用它当
抓取范围（`--index`）；`fetch_pr_refs.py`、`fetch_crossrefs.py`、
`build_timeline_review.py` 写死只读这一个文件。**每个时间窗一个索引文件**：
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

## eval_formal_result.json — 最新一次正式评估的结果

`eval_formal.py` 每次运行后写出（`rows` / `summary` 两节），当前为
57/60（duplicate 25/25、qa 21/22、decision 11/11、abstain 0/2）。
这是成绩的权威记录；跑完评估不提交结果文件就等于成绩没留档。

## eval_formal_report.md — 正式评估的文字版报告

2026-11-27 生成的文字报告，含失败分类与分析。注意：其中成绩
（52/60、2,019 条记录）是**当时的快照**，已过期；最新成绩以
`eval_formal_result.json` 为准（57/60、2,046 条记录）。

## issues_raw_api.json — 原始语料（本地，不进 git）

API 抓取的全量详情：1,627 个 issue、11,588 条评论（正文与全部评论，
含作者、`author_association`、时间、URL）。缺口：8 个 issue 各缺 1–2
条已被删除的评论，API 无法补回；另有 46 个零评论、6 个空正文的 issue。
文件无抓取时间戳字段，可重抓复现。

使用：抽取的分片来源（`split_api.py`）、reactions 抓取的 `--src`、
以及一切需要回看原文的核查。**原始快照，勿改**。

**已于 2026-11-29 从本机删除**（本地文件，从未进 git；真正的核心
资产是进 git 的 `knowledge_base.json` 与 `issues_index.json`）。需要时
用 `fetch_api.py` 重抓（需 PAT，内容字段可复现）或从 Release 快照包
`raw-data-2026-11-26` 恢复。

## issues_timeline_api.json — 全量 timeline（本地，不进 git）

1,627 个 issue 的 31,909 个 timeline 事件（含 1,814 个关闭事件）。
REST 的关闭事件不带 PR 信息（全部 1,814 个的 commit 字段为空），
因此核查修复 PR 时走 GraphQL `ClosedEvent.closer`（`fetch_closer.py`，
按需查，不批量抓）。

使用：`build_timeline_review.py` 的输入之一。**原始快照，勿改**。

**已于 2026-11-29 从本机删除**（脚本中间产物，从未进 git；本窗口的
核查已做完，结论已进知识库与 DESIGN.md 附录 C.3）。需要时用
`fetch_timeline.py` 重抓（需 PAT）或从 Release 快照包
`raw-data-2026-11-26` 恢复。

## eval_vector_ext.json — 向量实验扩展集（不进验收门）

50 条 case，用于判断向量检索是否值得接入，**不替代** `eval_formal.json`
的 60 条正式验收门。构成：`paraphrase_qa` 18、`exact_term` 8、
`paraphrase_decision` 10、`abstain_far` 8、`abstain_near` 6。

字段：`id`、`kind`（qa / decision / abstain）、`category`、`query`、
`expected`（期望 issue 号；abstain 为 `null`）、`expected_record_id`
（记录级诊断）、`note`。通过规则与正式集一致：期望 issue 出现在 Top-5
即通过；`expected_record_id` 只用于额外的记录级指标，不改变通过规则。

用途：`eval_vector.py --cases data/eval_vector_ext.json --out
data/eval_vector_ext_result.json`。BM25 基线为 33/50（paraphrase_qa
16/18、exact_term 8/8、paraphrase_decision 7/10）；向量/混合应重点
改善 paraphrase 类，同时保持 exact_term 不退化。abstain 的 14 条只表示
“KB 里没有答案”，不表示现实中不支持该平台；主题已逐条核对不在
1,627 个 index 标题与 2,046 条记录正文中。

## 以后会出现的文件（向量实验的生成物，不进 git）

- `vectors_bge_m3.npz`：`embed_bge_m3.py` 生成的向量矩阵（2,046×1024，
  float32，约 8 MB）及对应的 `record_ids`；可随时重算，不提交。
- `eval_vector_result.json`：`eval_vector.py` 在正式集上的三方对照结果
  （`params` / `modes` / `focus` 三节）；不提交。
- `eval_vector_ext_result.json`：`eval_vector.py` 在扩展集上的结果；
  不提交。
- `.gitignore` 已排除 `data/vectors_*.npz`、
  `data/eval_vector_result.json` 与 `data/eval_vector_*_result.json`。
