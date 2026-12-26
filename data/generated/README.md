# data/generated/ — 本地生成物

本目录存放**脚本生成的、可重建的本地数据**，不是知识库源数据。
除本 README 外，所有文件都被 `.gitignore` 排除，也不会进入 Docker 镜像；
需要交接或复现时，按下面的命令重新生成即可。
做 fact-check 的其他 agent 需要这些**实际文件**（不只是本 README）；
它们随工作区存在，但 `git clone` 不会带回，跨机器/跨环境交接时要单独
拷贝整个目录或用其他方式传递。

> **历史窗口（2016–2023）的最终交付物不在本目录**：
> `data/issues_index_2016-2023.json`、`data/knowledge_base_2016-2023.json`、
> 历史窗口分析范围直接由 `data/issues_index_2016-2023.json` 唯一表示；
> 冗余的 `data/analyzed_issues_2016-2023.json` 已删除。
> 本目录的 `issues_index_2016-2023.json` 是 Search 工作副本；
> `knowledge_base_2016-2023_pre_review.json` 和 `knowledge_base_combined_2016-2026_trial.json`
> 是派生/试验文件。

## 当前窗口与评估文件

| 文件 | 大小 | 产生者 | 内容 | 重建 |
|---|---:|---|---|---|
| `vectors_bge_m3.npz` | ~8.0 MB | `scripts/embed_bge_m3.py` | 2,028 条记录 × 1024 维 BGE-M3 向量（float32，L2 归一化）+ `record_ids` + `model` | `python3 scripts/embed_bge_m3.py` |
| `knowledge_base_pre_prune.json` | ~3.2 MB | `scripts/prune_records.py` | 删除记录前的 KB 备份（2,046 条） | 无（清理时自动生成） |
| `knowledge_base_pre_prune_11.json` | ~3.2 MB | `scripts/prune_records.py` | 删除 11 条审计记录前的 KB 备份（2,043 条） | 无（清理时自动生成） |
| `knowledge_base_pre_prune_round2.json` | ~3.2 MB | `scripts/prune_records.py` | 第二轮删除前 KB 备份（2,032 条） | 无（清理时自动生成） |
| `knowledge_base_pre_edit_round2.json` | ~3.2 MB | `scripts/apply_record_changes.py` | 第二轮改写前 KB 备份（2,028 条） | 无（清理时自动生成） |
| `eval_bm25_result.json` | ~12 KB | `scripts/eval_bm25.py` | combined 159 BM25 smoke-check 输出 | `python3 scripts/eval_bm25.py` |
| `eval_vector_result.json` | ~72 KB | `scripts/eval_vector.py --split formal` | formal 60 条的 BM25 / 向量 / 混合结果 | `python3 scripts/eval_vector.py --split formal` |
| `eval_vector_ext_result.json` | ~70 KB | `scripts/eval_vector.py --split extended` | extended 49 条的三方结果 | 见下方命令 |
| `eval_rerank_result.json` | ~100 KB | `scripts/eval_rerank.py --split formal` | formal 的 hybrid / global / issue-locked / issue-locked+CE 对照 | `python3 scripts/eval_rerank.py --split formal` |
| `eval_rerank_ext_result.json` | ~102 KB | `scripts/eval_rerank.py --split extended` | extended 的 rerank 对照 | 见下方命令 |

当前评估结果（2026-12-21，历史窗口**未合并**）：

| 评估集 | BM25 | 向量 | 混合 |
|---|---:|---:|---:|
| 正式集 60 条 | 57/60 | 57/60 | 58/60 |
| 扩展集 49 条（issue 级可回答题 35） | 30/35 | 33/35 | 35/35 |

## 2016–2023 历史窗口中间产物（2026-12-23）

| 文件/目录 | 大小 | 产生/用途 |
|---|---:|---|
| `issues_index_2016-2023.json` | ~5.7 MB | 历史 Search 索引工作副本；最终索引在 `data/issues_index_2016-2023.json` |
| `issues_raw_api_2016-2023.json` | ~69 MB | 10,759 个历史 issue + 67,273 条评论的 raw API 快照 |
| `issues_timeline_api_2016-2023.json` | ~403 MB | 10,759 个 issue 的 timeline（补页后 183,266 events） |
| `issues_timeline_api_2016-2023_pre_pagination_fix.json` | ~386 MB | timeline 补页前备份；fact-check 完成前可保留，之后可删 |
| `comment_reactions_2016-2023.json` | ~9.0 MB | 最终 67,273 条评论的 reactions summary |
| `comment_reactions_fast_2016-2023.json` | ~8.3 MB | comments-list reactions 路径的中间结果；最终文件已包含其内容及 16 条单条 fetch |
| `historical_backfill_segments.json` | ~2 KB | 26 个 Search API 日期段的 query 清单 |
| `api_slices_2016-2023/slice_*.json` | ~70 MB | 216 个 50-issue 切片，供 LLM 抽取 |
| `historical_knowledge_batches/batch_001..216.json` | ~20 MB | 216 个抽取批次，共 7,802 条记录、6,478 个 issue |
| `historical_backfill_extraction_brief.md` | ~2 KB | LLM 抽取 prompt/规则说明 |
| `knowledge_base_2016-2023_pre_review.json` | ~15 MB | DBNull 定向修正前的历史 KB 备份 |
| `historical_review_edits_dedup_dbnl.json` | ~4 KB | DBNull 定向修正的 apply_record_changes manifest |
| `knowledge_base_combined_2016-2026_trial.json` | ~19 MB | 与当前 KB 合并的 trial（9,830 条）；**formal 54/60，不代表已合并** |
| `validate_historical_batches.py` | ~6 KB | 历史 batch 的临时结构校验器（不是进 git 的 scripts/ 成员） |
| `comment_count_sample30_issues.json` / `_results.json` | ~0.2 KB / ~8 KB | 从 116 个 comments 偏少的 issue 随机抽的 30 个样本，以及与 GitHub REST/GraphQL 的复核结果 |
| `extraction_test/` | ~124 KB | 20-issue 抽取 prompt 试跑（`slice_1000_1019.json`、`batch_test.json`） |
| `checkpoint_index_search_*.json` | 26 个 | 每个 Search 日期段的断点；`checkpoint_api.json` 是 raw fetch 断点 |
| `historical_backfill_*.log` | — | index / raw / curl / timeline / timeline pagination fix / reactions 的抓取日志；superseded 的旧日志仍保留以追溯 |

历史窗口的构建不是全由现有仓库脚本完成：`fetch_api.py` 用 urllib 到约
9,750 个 issue 后由临时 curl HTTP/2 脚本补齐；`fetch_timeline.py` 的后续段
和 78 个长 thread 的补页分别用临时 curl 脚本和 `gh api --paginate`；
reactions 大多来自 comments-list 的 `reactions` summary。完整过程和
fact-check 待办见 `docs/PROGRESS.md`。

## 重建命令

以下命令在已安装依赖的 venv 中执行（见 `docs/PIPELINE.md`「向量 / rerank 运行」）。
历史窗口的完整重建需要按 `docs/PROGRESS.md` 的 26 段查询和 transport 说明执行，
不能只跑一条命令。

```bash
# 现有正式集 / 扩展集
python3 scripts/embed_bge_m3.py
python3 scripts/eval_bm25.py
python3 scripts/eval_vector.py --split formal
python3 scripts/eval_vector.py --split extended \
    --out data/generated/eval_vector_ext_result.json
python3 scripts/eval_rerank.py --split formal
python3 scripts/eval_rerank.py --split extended \
    --out data/generated/eval_rerank_ext_result.json

# 历史窗口抽取结果 → 新 KB（先校验 batch）
python3 data/generated/validate_historical_batches.py
python3 scripts/merge_batches.py data/generated/historical_knowledge_batches/batch_*.json \
    --out data/knowledge_base_2016-2023.json
# 复现最终 DBNull 修订（merge 后）:
python3 scripts/apply_record_changes.py --kb data/knowledge_base_2016-2023.json \
    --changes data/generated/historical_review_edits_dedup_dbnl.json \
    --backup data/generated/knowledge_base_2016-2023_pre_review.json
```

## 目录约定

- 只放**生成物**：向量、评估结果、抓取/切片/检查点、历史窗口中间数据。
- 不放**源数据**：`issues_index_*.json`、`knowledge_base.json`、`eval.json`、
  `author_weights.json`、`issues_index_2016-2023.json`、
  `knowledge_base_2016-2023.json` 等进 git 的文件仍在 `data/` 根目录。
- 不要手工修改这里的 JSON；需要改结论时改抽取 batch/评估集或脚本，然后重跑。
- 当前 2026 窗口的 `issues_raw_api.json`、`issues_timeline_api.json`、
  `comment_reactions.json` 仍已删除；历史窗口的对应文件在本目录。
- 新增文件时，同步更新本 README 的文件表；本 README 是唯一会被 git 跟踪的文件。

## 当前向量基线

- 文件：`vectors_bge_m3.npz`
- 模型：`BAAI/bge-m3`
- 形状：`(7880, 1024)`，`float32`，L2 normalized
- `record_ids`：与 `data/knowledge_base.json` 顺序完全一致
- KB SHA-256：`6c46343f7a3e7b13ec7bf5c86754e5b0a92e38e936dc4fe89a5a692d84dbef8e`
- 向量 SHA-256：`5c82be9fe2c145fe0ddb8f22a791775faf2cedc27aa6cddb5af4b878518622f9`
- 重建：`.venv/bin/python -m scripts.embed_bge_m3`

校验顺序：

```bash
.venv/bin/python -c "import json,numpy as np; kb=json.load(open('data/knowledge_base.json')); z=np.load('data/generated/vectors_bge_m3.npz'); assert list(z['record_ids']) == [r['record_id'] for r in kb]; assert z['vectors'].shape == (7880, 1024)"
```

`.npz` 是派生物，不进 git；分享时应随 KB SHA、模型名和向量 SHA 一起提供。
