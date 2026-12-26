# Reranker 实验报告：global vs issue-locked — OLD historical report

> 日期：2026-12-17（第二轮清理后重跑）
> 状态：global reranker 不接入；issue-locked reranker 有明确收益，作为下一轮候选。
> 数据：扩展集 49 条（#21073 记录删除后移除了 V-PQ-06）。
> **历史说明**：本报告仅对应当时 2,028 条 KB。7,880 条合并后的复测见
> `docs/RERANK_RESULT_2026-12-25.md`。
> 代码：`scripts/rerank.py`、`scripts/eval_rerank.py`；结果在
> `data/generated/eval_rerank_result.json` 与
> `data/generated/eval_rerank_ext_result.json`（本地生成物，不进 git）。

## 结论摘要

- **global reranker 不接入**：正式集 58/60 不变，但扩展集可回答题从
  35/35 降到 33/35，记录级 34/35 降到 33/35。
- **issue-locked reranker 有明确收益**：扩展集可回答题保持 **35/35**，记录级
  达到 **35/35**，记录级 MRR 从 **0.700 升到 0.829**，issue 级 MRR 从
  0.819 升到 0.829；CPU 延迟约 **1.0 秒/查询**，明显低于 global 的 3.2 秒。
- 内容清理（2026-12-01）：`#23197` 的 3 条过期 7.4 workaround 已从 active KB
  删除，只保留 `PS-23197-1` root_cause；因此 issue-locked 不再有 `23197`
  记录选择失败。
- 第二轮清理（2026-12-05）：删除 `#25865`/`#26061` 的 4 条过期 workaround，
  合并 `#26061` 为 `PS-26061-1`，改写 `PS-24435-2`；当前 KB 为 2,028 条。
  本轮表格是清理后的重跑结果；正式集向量因该改写为 57/60，但混合和
  rerank 的正式集仍为 58/60。
- 建议：**global reranker 放弃；issue-locked 作为 Q&A 记录选择器的下一轮
  候选**，继续做更大样本验证后再决定生产。

## 实验设置

| 项 | 值 |
|---|---|
| 查询模型 | `BAAI/bge-m3` |
| Reranker | `BAAI/bge-reranker-v2-m3` |
| 设备 | CPU（Apple M4，未启用 MPS） |
| 候选生成 | BM25 Top-50 + 向量 Top-50 → RRF(k=60) → **Top-20** |
| 评估集 | 正式集 60 条 + 扩展集 49 条（V-PQ-06 已随 #21073 删除） |
| batch size | 16 |
| 候选召回 | 正式集 issue 58/58；扩展集 issue 35/35、记录 35/35 |

四种模式：

1. `hybrid`：RRF Top-5 记录（基线）。
2. `hybrid_rerank`：RRF Top-20 → CE 全局重排 → Top-5；CE 可以改变 issue 集合。
3. `hybrid_issue_locked`：按 RRF 顺序取前 5 个 issue，每个 issue 取 RRF 最好的
   记录；不调用 CE。
4. `hybrid_issue_locked_rerank`：同样锁定这 5 个 issue，但每个 issue 内部由 CE
   选最佳记录；issue 顺序不因 CE 改变。

### 如何运行与读结果

脚本默认**一次跑完四种模式**，没有 `--mode` 开关；这样同一份 JSON 里可以直接
对比，不会因为分批运行产生不一致。

```bash
# 正式集：写 data/generated/eval_rerank_result.json
.venv/bin/python scripts/eval_rerank.py

# 扩展集：显式指定 split 和输出
.venv/bin/python scripts/eval_rerank.py --split extended \
    --out data/generated/eval_rerank_ext_result.json
```

可调参数：

- `--candidate-top`：RRF 候选数，默认 20；
- `--issue-limit`：issue-locked 保留的 issue 数，默认 5；
- `--top-k`：最终记录数，默认 5；
- `--vector-top` / `--rrf-k`：候选生成参数，默认 50 / 60；
- `--limit`：只跑前 N 条，冒烟用。

输出 JSON：

- `modes.<模式>.rows`：逐题 query / 期望 / rank / pass / record_rank；
- `modes.<模式>.summary`：issue 级、记录级、分类指标；
- `candidate_recall`：rerank 前的 issue/record 候选召回；
- `delta`：各模式相对 baseline 的 fixed/broken；
- `focus`：`#9284` 排名、abstention 分数分布、CE 延迟。

判定时优先看 **可回答题（issue 级）**、**记录级**和 **记录级 MRR**；`passed`
总数包含 abstain 的启发式判定，不能单独当作检索质量。

## 正式集结果

| 模式 | 通过 | 可回答题（issue 级） | MRR | #9284 排名 | CE 延迟 p50 |
|---|---:|---:|---:|---:|---:|
| hybrid | 58/60 | 58/58 | 0.9230 | 5 | — |
| hybrid_rerank | 58/60 | 58/58 | **0.9799** | **1** | 3.3 s |
| hybrid_issue_locked | 58/60 | 58/58 | 0.9259 | 5 | — |
| hybrid_issue_locked_rerank | 58/60 | 58/58 | 0.9259 | 5 | **1.3 s** |

正式集的可回答题在四种模式下都全部命中。global reranker 提升了 MRR 和
`#9284` 排名；issue-locked 在正式集上小幅提升 MRR（0.9230 → 0.9259），没有回退。

CE 延迟（p50 / p95）：正式集 global **3.3 / 4.2 秒**，issue-locked
**1.3 / 1.7 秒**；扩展集 global **3.3 / 4.2 秒**，issue-locked
**1.0 / 1.6 秒**。issue-locked 只对选中的 issue 内部记录打分，因此同时降低了
调用量和延迟。

## 扩展集结果

| 模式 | 通过 | 可回答题（issue 级） | MRR | 记录级 | 记录级 MRR |
|---|---:|---:|---:|---:|---:|
| hybrid | 36/49 | **35/35** | 0.8190 | **34/35** | 0.7000 |
| hybrid_rerank | 35/49 | 33/35 | **0.9143** | 33/35 | **0.9143** |
| hybrid_issue_locked | 36/49 | **35/35** | 0.8286 | 27/35 | 0.6190 |
| hybrid_issue_locked_rerank | **36/49** | **35/35** | 0.8286 | **35/35** | **0.8286** |

分类（issue-locked reranker）：`paraphrase_qa` 17/17、`exact_term` 8/8、
`paraphrase_decision` 10/10；abstain 的 pass 规则不可靠，单独看分数。

### 为什么 issue-locked 有效

`hybrid_issue_locked`（不调用 CE）记录级只有 **27/35**：它按 RRF 取每个 issue 的
第一条记录，而 RRF 经常选到兄弟记录。
`hybrid_issue_locked_rerank` 用 CE 在同 issue 内选记录，记录级达到 **35/35**，
并且没有像 global 那样把 issue 挤出 Top-5。

对 `hybrid_issue_locked_rerank` 与 `hybrid` 的逐条比较：

- **记录级修好**：`10231`，正确记录从“issue 命中但记录未命中”变成第 3；
- **记录级弄坏**：无；
- **issue 级**：可回答题 35/35 全部保持，没有 broken；
- **`23197`**：删除过期的 7.4 workaround 后，同 issue 只剩 `PS-23197-1`
  root_cause，CE 没有兄弟记录可选，记录级通过。这是内容清理的收益，不是
  reranker 自己变强。

## 拒答信号（补充）

| 数据集 | 模式 | abstain max | answerable min | separation | 最佳阈值 balanced acc |
|---|---|---:|---:|---:|---:|
| 正式集（2 条 abstain） | 全局 rerank | 0.564 | 0.780 | **+0.215** | 1.000 |
| 正式集（2 条 abstain） | issue-locked rerank | 0.011 | 0.240 | **+0.229** | 1.000 |
| 扩展集（14 条 abstain） | 全局 rerank | 0.973 | 0.065 | **−0.908** | 0.780 |
| 扩展集（14 条 abstain） | issue-locked rerank | 0.763 | 0.023 | **−0.740** | 0.829 |

正式集只有 2 条 abstain，阈值看起来完美但没有统计意义；扩展集上 issue-locked
的 separation 仍为负，最佳阈值也只保留 65.7% 的可回答题。因此两种 rerank 都
不能用于硬拒答。

## 判定

- **global reranker：不接入。** 它提升 MRR，但改变 issue 集合，扩展集损失 2 条
  可回答题。
- **issue-locked reranker：作为 Q&A 记录选择器的下一轮候选。** 它满足关键结构
  目标：issue 级 35/35 不变，记录级 35/35，记录级 MRR 0.829，延迟约 1.0 秒。
- **暂不生产上线。** 扩展集只有 49 条、35 条可回答题，且只测了一个 reranker
  模型；需要合并/审计评估集并做更多样本验证。

## 下一步

1. 合并并审计现有两套评估集，区分 current / historical / abstain，避免用过时
   知识评估当前问答。
2. 把 `issue_locked_rerank` 与 `type` 过滤、confidence 过滤组合，验证是否进一步
   提升记录级。
3. 用更多 abstain / 困难负例验证拒答；当前 issue-locked 的 CE 分数 separation
   仍为负，不能做硬拒答。
4. 评估更轻量的 reranker（`bge-reranker-base`）和缓存策略，确认 1 秒级延迟可
   接受后再考虑 serving。
5. 继续用 issue-locked 作为 Q&A 记录选择器；global rerank 不再考虑。

## 复现

```bash
.venv/bin/python scripts/eval_rerank.py --split formal
.venv/bin/python scripts/eval_rerank.py --split extended \
    --out data/generated/eval_rerank_ext_result.json
```

## 限制

- 扩展集只有 49 条、35 条可回答题；1 条记录差异都会显著改变比例。
- `23197`、`#21073` 和 `#26061`/`#25865` 的清理改变了指标（`V-PQ-06` 因记录删除而移出扩展集）；这是知识库时效性修正，不应算作 reranker 的模型提升。
- 只测了一个 reranker 模型、一个候选深度（20）、一个 batch size。
- 没有做 CE 分数与 RRF 分数的加权融合。
- 评估只测检索命中，不测答案内容忠实度；没有测试 MPS。
