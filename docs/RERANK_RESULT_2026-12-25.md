# Reranker 实验报告：7,880 条合并知识库

## 结论

- **hybrid + global rerank 是当前最佳检索候选**。
- `hybrid_issue_locked_rerank` 仍可改善同 issue 内的记录选择，但不能修复候选
  issue 本身未进入 Top-5 的问题，因此不再作为主检索方案。
- abstain 仍不能由 BM25、向量或 reranker 分数做可靠硬判定。

## 评测

7,880 条 active KB、159 个 case：

| split | BM25 | vector | hybrid | global rerank | issue-locked rerank |
|---|---:|---:|---:|---:|---:|
| formal 60 | 54/60 | 56/60 | 57/60 | **58/60** | 57/60 |
| extended 49 | 29/49 | 33/49 | 34/49 | **37/49** | 34/49 |
| historical 50 | 48/50 | **50/50** | 48/50 | **50/50** | 48/50 |

Formal 可回答题 58/58 在 global rerank 下全部命中；historical global rerank
50/50 issue-level、49/50 record-level。extended global rerank 的可回答题从
hybrid 33/39 提升到 36/39，record-level 从 32/39 提升到 35/39。

## 关键发现

1. **Global rerank 的收益大于旧实验。**
   7,880 条引入更多语义近邻后，RRF/issue-locked 受候选不足和同类历史记录影响。
   global reranker 能重新比较候选语义并恢复 issue。
2. **Issue-locked 只修记录、不能修召回。**
   Extended 候选 recall 为 issue 38/39、record 37/39；没有进入候选池的 issue
   无法被任何同 issue rerank 修复。
3. **Vector 对 historical 特别有效。**
   historical 50/50、记录级 50/50，说明历史 paraphrase/duplicate 需要语义召回。
4. **BM25、hybrid、vector 三者各有偏向。**
   BM25 保留精确术语，vector 覆盖 paraphrase，RRF 提供候选池，
   global reranker 决定最终排序。
5. **硬 abstain 仍不可用。**
   extended 的 global reranker 最佳阈值仍会在可回答与 abstain 之间冲突；
   separation 为负，不能上线固定阈值。

## 延迟

- global rerank：formal p50 约 3.47 秒，extended/historical 同量级。
- issue-locked rerank：p50 约 0.94–1.21 秒。

因此当前可考虑的方案是：

- 在线：BM25 + vector 召回 → RRF → global rerank Top-5
- 降低延迟时：RRF + issue-locked rerank，但接受更低的 issue 召回
- abstain：只做低置信提示/LLM 引用验证，不使用固定分数阈值

## Candidate depth 验证

Extended 上额外验证了 global rerank 的候选深度：

| candidate_top | 通过 | Recall@5 | MRR | issue recall | record recall | p50 |
|---:|---:|---:|---:|---:|---:|---:|
| 20 | **37/49** | 0.9231 | 0.7944 | 38/39 | 36/38 | 3.48 s |
| 30 | 36/49 | 0.8974 | 0.7880 | 38/39 | 37/38 | 5.07 s |
| 50 | 36/49 | 0.8974 | 0.7957 | 39/39 | 38/38 | 8.19 s |

增加候选数能补齐候选池，但 CE 排序没有把新增候选保留进 Top-5，反而降低
结果并显著增加延迟。因此 **candidate_top=20 保持为推荐值**。
注：depth sweep 在 V-PQ-16 恢复 record-level 标签前执行；issue-level 结论不受影响，
最终 combined 159 的 record-level 结果以本文下表为准。

## 159 case 总结

- BM25：54 + 29 + 48 = **131/159**
- Vector：56 + 33 + 50 = **139/159**
- Hybrid：57 + 34 + 48 = **139/159**
- Global hybrid rerank：58 + 37 + 50 = **145/159**

Global rerank 相对 hybrid 提升 6/159；相对 BM25 提升 14/159。
向量在 historical split 上 50/50，说明历史 paraphrase 需要语义召回；
global rerank 在新旧窗口均是当前最佳最终排序器。

按评估脚本口径，issue MRR 对 147 条可回答 case 加权计算（abstain 不参与 MRR）：

| 模式 | 通过 | Issue MRR（147 answerable） | Record-level | Record MRR（89） |
|---|---:|---:|---:|---:|
| BM25 | 131/159 | 0.7734 | 70/89 | 0.6923 |
| Vector | 139/159 | 0.8761 | 82/89 | 0.8384 |
| Hybrid | 139/159 | 0.8253 | 79/89 | 0.7519 |
| **Global hybrid rerank** | **145/159** | **0.9109** | **84/89** | **0.8833** |
| Issue-locked rerank | 139/159 | 0.8304 | 80/89 | 0.8013 |

这里 issue MRR 只统计 147 条可回答 case，与评估脚本的 Recall/MRR 口径一致；
record MRR 只统计有明确 `expected_record_id` 的 89 条。通过数仍按全部 159 条
报告，包含 abstain。

## 产物

- `data/generated/eval_merged_formal_rerank_2026-12-25.json`
- `data/generated/eval_merged_extended_rerank_2026-12-25.json`
- `data/generated/eval_merged_historical_rerank_2026-12-25.json`
- `data/generated/vectors_bge_m3.npz`：7,880 × 1,024，float32，L2 normalized
  - 模型：`BAAI/bge-m3`
  - 记录顺序与 `data/knowledge_base.json` 的 `record_id` 完全一致
  - KB SHA-256：`6c46343f7a3e7b13ec7bf5c86754e5b0a92e38e936dc4fe89a5a692d84dbef8e`
  - 向量 SHA-256：`5c82be9fe2c145fe0ddb8f22a791775faf2cedc27aa6cddb5af4b878518622f9`
  - 重建命令：`.venv/bin/python -m scripts.embed_bge_m3`
  - `.npz` 不进 git；若用于发布或调试，必须同时发布上述两个 SHA。
- `data/generated/eval_merged_extended_rerank_c30_2026-12-25.json`
- `data/generated/eval_merged_extended_rerank_c50_2026-12-25.json`

旧 `docs/RERANK_RESULT_OLD_2026-12-17.md` 保留为 2,028 条 KB 时点的历史实验，不能与本报告
的绝对分数直接比较。
