# data/generated/ — 本地生成物

本目录存放**脚本生成的、可重建的本地数据**，不是知识库源数据。
除本 README 外，所有文件都被 `.gitignore` 排除，也不会进入 Docker 镜像；
需要交接或复现时，按下面的命令重新生成即可。

## 当前文件

| 文件 | 大小 | 产生者 | 内容 | 重建 |
|---|---:|---|---|---|
| `vectors_bge_m3.npz` | ~8.5 MB | `scripts/embed_bge_m3.py` | 2,028 条记录 × 1024 维 BGE-M3 向量（float32，L2 归一化）+ `record_ids` + `model` | `python3 scripts/embed_bge_m3.py` |
| `knowledge_base_pre_prune.json` | ~3.2 MB | `scripts/prune_records.py` | 删除记录前的 KB 备份（当前为 2,046 条，用于回滚/审计） | 无（清理时自动生成） |
| `knowledge_base_pre_prune_11.json` | ~3.2 MB | `scripts/prune_records.py` | 删除 11 条审计记录前的 KB 备份（2,043 条，用于回滚/审计） | 无（清理时自动生成） |
| `knowledge_base_pre_prune_round2.json` | ~3.2 MB | `scripts/prune_records.py` | 第二轮删除前 KB 备份（2,032 条） | 无（清理时自动生成） |
| `knowledge_base_pre_edit_round2.json` | ~3.2 MB | `scripts/apply_record_changes.py` | 第二轮改写前 KB 备份（2,028 条） | 无（清理时自动生成） |
| `eval_formal_result.json` | ~12 KB | `scripts/eval_formal.py` | 正式验收门的 BM25 评估输出（`rows` / `summary`） | `python3 scripts/eval_formal.py` |
| `eval_vector_result.json` | ~69 KB | `scripts/eval_vector.py --split formal` | formal split 60 条的 BM25 / 向量 / 混合三方结果（`params` / `modes` / `focus`） | `python3 scripts/eval_vector.py --split formal` |
| `eval_vector_ext_result.json` | ~71 KB | `scripts/eval_vector.py --split extended` | extended split 49 条的三方结果与逐题诊断 | 见下方命令 |
| `eval_rerank_result.json` | ~48 KB | `scripts/eval_rerank.py --split formal` | formal split 的 hybrid / global / issue-locked / issue-locked+CE 对照 | `python3 scripts/eval_rerank.py --split formal` |
| `eval_rerank_ext_result.json` | ~51 KB | `scripts/eval_rerank.py --split extended` | extended split 的 rerank 对照、候选召回与记录选择诊断 | 见下方命令 |

当前结果（2026-12-21）：

| 评估集 | BM25 | 向量 | 混合 |
|---|---:|---:|---:|
| 正式集 60 条 | 57/60 | 57/60 | 58/60 |
| 扩展集 49 条（issue 级可回答题 35） | 30/35 | 33/35 | 35/35 |

reranker 结果：全局 rerank 扩展集可回答题 33/35，不接入；issue-locked rerank
保持 35/35、记录级 35/35、记录级 MRR 0.829，作为下一轮候选。详见 `docs/RERANK_RESULT.md`。

## 重建命令

以下命令在已安装依赖的 venv 中执行（见 `docs/PIPELINE.md`「向量 / rerank 运行」）。

```bash
# 1) 生成向量（需 torch + sentence-transformers）
python3 scripts/embed_bge_m3.py

# 2) 正式验收门（BM25）
python3 scripts/eval_formal.py

# 3) 正式集三方对照
python3 scripts/eval_vector.py --split formal

# 4) 扩展集
python3 scripts/eval_vector.py --split extended \
    --out data/generated/eval_vector_ext_result.json

# 5) reranker（global / issue-locked，正式集 / 扩展集）
python3 scripts/eval_rerank.py --split formal
python3 scripts/eval_rerank.py --split extended \
    --out data/generated/eval_rerank_ext_result.json
```

## 目录约定

- 只放**生成物**：向量、评估结果、抓取/切片/检查点等可重算的本地文件。
- 不放**源数据**：`issues_index.json`、`knowledge_base.json`、`eval.json`、
  `author_weights.json` 等进 git 的文件仍留在 `data/` 根目录。
- 不要手工修改这里的 JSON；需要改结论时改评估集或脚本，然后重跑。
- 抓取/切片类的历史中间产物（`issues_raw_api.json`、timeline、reactions、
  `api_slices/`、checkpoint）已删除，当前不在本目录；重抓时用 `--out` 指向
  `data/generated/` 并在上表登记。
- 新增文件时，同步更新本 README 的文件表；本 README 是唯一会被 git 跟踪的文件。
