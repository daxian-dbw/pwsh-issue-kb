# 向量检索实验报告（BGE-M3，首轮）— OLD historical report

> 日期：2026-11-30
> **历史说明**：本报告仅对应当时 2,028 条 KB；7,880 条合并后的复测见 `docs/RERANK_RESULT_2026-12-25.md`。
> 状态：首轮完成。结论是**检索质量值得继续，但硬拒答不成立，暂不整体替换 BM25**。
> 运行步骤见 `docs/PIPELINE.md`「向量 / rerank 运行」；原始结果在
> `data/generated/eval_vector_result.json` 与 `data/generated/eval_vector_ext_result.json`
> （本地生成物，不进 git）。

## 结论摘要

- **正式集**：BM25 57/60 → 向量 57/60、混合 58/60。向量补上了唯一漏掉的 QA `#9284`，
  但在本轮 `PS-24435-2` 改写后丢了 `#24435`；混合仍命中全部 58 条可回答题。
  向量 MRR 0.943，高于 BM25 的 0.878；混合 MRR 0.923。
- **扩展集**：BM25 30/35 可回答题 → 向量 33/35、混合 35/35。混合把 BM25 漏掉的
  5 条全部找回；向量找回了这 5 条，但新丢 2 条（10683、21784）。精确术语题三种方式
  都是 8/8，没有被向量拖累。
- **记录级**：向量 33/35、混合 34/35，都明显高于 BM25 的 27/35；但混合的 issue 级
  35/35 中仍有 1 条命中了同 issue 的兄弟记录（10231），记录级 MRR 0.700，低于
  向量的 0.838。
- **拒答**：正式集上最佳阈值 balanced accuracy 0.905，但会误拒约 19% 的可回答题；
  扩展集上 separation −0.132，最佳阈值只能保留 52.8% 的可回答题。**没有可用的
  全局硬拒答阈值**，近域 abstain 与可回答题严重重叠。
- **按三条验收标准**：检索质量（第 1、2 条）通过；拒答信号（第 3 条）不通过。
  因此**不替换生产 BM25、不接入硬拒答**；混合检索作为下一轮候选。

## 实验设置

| 项 | 值 |
|---|---|
| 机器 | MacBook Pro，Apple M4，macOS 27.2，arm64，24 GB 内存 |
| 设备 | CPU（MPS 未启用） |
| Python | 3.12.16 |
| torch | 2.15.0（macOS arm64 CPU 构建） |
| sentence-transformers | 6.3.0 |
| numpy | 2.5.5 |
| 模型 | `BAAI/bge-m3`，1024 维 |
| 记录文本 | `issue_title + "\n" + summary + "\n" + detail` |
| 向量 | 2,028 条记录，一条一个向量，L2 归一化；`data/generated/vectors_bge_m3.npz` 约 8.5 MB |
| 编码耗时 | 259.2 秒（模型已缓存后加载 1.7 秒） |
| 查询格式 | BGE 检索指令 `Represent this sentence for searching relevant passages: ` |
| 混合方式 | BM25 Top-50 + 向量 Top-50，RRF `1/(60+rank)`，取 Top-5 计分 |
| 评估 | 正式集 60 条 + 扩展集 49 条（V-PQ-06 已随 #21073 删除）；pass 规则为期望 issue 进 Top-5 |

说明：安装时发现 `uvicorn==0.55.0` 在当前包索引不可用，`requirements.txt` 已改为
`uvicorn==0.54.0`；该依赖不参与向量实验。

## 正式集结果（60 条）

| 模式 | 通过 | 可回答题 | Recall@5 | MRR | #9284 排名 |
|---|---:|---:|---:|---:|---:|
| BM25 | 57/60 | 57/58 | 0.9828 | 0.8784 | 未进 Top-5 |
| 向量 | 57/60 | 57/58 | **1.0000** | **0.9425** | **1** |
| 混合 | **58/60** | **58/58** | **1.0000** | 0.9230 | 5 |

两种新模式仍不通过的两条都是拒答题（Haiku、z/OS）；混合命中所有可回答题，向量在 `PS-24435-2` 改写后未命中 `#24435`。
`#9284` 是 BM25 唯一漏掉的 QA，向量排第 1，混合排第 5。

## 扩展集结果（49 条）

| 模式 | 通过 | 可回答题（issue 级） | Recall@5 | MRR | 记录级 | 记录级 MRR |
|---|---:|---:|---:|---:|---:|---:|
| BM25 | 32/49 | 30/35 | 0.8571 | 0.6767 | 27/35 | 0.5567 |
| 向量 | 33/49 | 33/35 | 0.9429 | **0.8667** | **33/35** | **0.8381** |
| 混合 | **36/49** | **35/35** | **1.0000** | 0.8190 | **34/35** | 0.7000 |

通过数包含 abstain；比较检索质量时看“可回答题”和分类指标，abstain 的 pass 规则
不可靠，单独看下一节的余弦分布。

### 分类结果（可回答题）

| category | BM25 | 向量 | 混合 |
|---|---:|---:|---:|
| `paraphrase_qa` | 15/17 | 16/17 | **17/17** |
| `exact_term` | 8/8 | 8/8 | 8/8 |
| `paraphrase_decision` | 7/10 | 9/10 | **10/10** |
| `abstain_far` | 0/8 | 0/8 | 0/8 |
| `abstain_near` | 2/6 | 0/6 | 1/6 |

**主要收益与代价**：

- BM25 漏掉的 5 条可回答题：14605、16874、10231、19121、27544；向量和混合都找回了。
- 向量新丢 2 条 BM25 能过的题：10683（native globbing）、21784（stdin REPL 的退出码）；
  混合把这两条找回，因此 issue 级 35/35。
- 混合的记录级 34/35：10231 的 issue 进了 Top-5，但正确记录没进；说明
  “issue 级命中”不等于“结论记录命中”。（`21784` 已在 2026-12-01 修正
  `expected_record_id`，原报的兄弟记录问题不再存在。）
- 记录级与 issue 级的差距不是个别现象：正式集 58 条可回答题中，Top-5 出现同 issue
  多条记录的有 BM25 49 条、向量 53 条、混合 48 条；平均 `distinct_issues@5` 约 3.5。
  这也解释了为什么需要记录级指标，以及为什么 duplicate/issue 级检索需要按 issue 聚合。

## 拒答信号

### 分数分布

| 数据集 | 可回答 Top-1 余弦 | abstain Top-1 余弦 | separation |
|---|---|---|---|
| 正式集 | min 0.598 / p10 0.613 / median 0.682 | Haiku 0.568、z/OS 0.643 | −0.044 |
| 扩展集 | min 0.56 / p10 0.591 / median 0.645 | far 0.572–0.624、near 0.631–0.692 | −0.132 |

结论：**近域 abstain 与可回答题严重重叠**；远域 abstain 也只是部分可分。

### 阈值代价

- 正式集最佳阈值 0.6433：balanced accuracy 0.905，可回答题保留 81.0%，abstain 拒绝 100%。
  为拒绝 2 条 abstain，会误拒约 19% 的可回答题。
- 扩展集最佳阈值 0.6397：balanced accuracy 0.728，可回答题只保留 52.8%，abstain 拒绝 92.9%。
- 若只拒绝全部 8 条远域 abstain（阈值约 0.625），扩展集可回答题只剩 21/36（58.3%），
  近域 6 条全部仍被当成可回答。
- 若要求拒绝全部 14 条 abstain（阈值 >0.692），可回答题只剩约 9/36（25%）。

因此：**不存在既能拒答又不大量误拒的全局阈值**。如果产品必须拒答，需要下一阶段的
reranker / LLM 语义校验，而不是单靠 BGE-M3 的 Top-1 余弦。

## 判定

按 2026-11-29 定的三条验收标准：

1. **正式集不跌破 57/60**：通过（向量 57/60、混合 58/60）。
2. **扩展集 paraphrase 提升、exact_term 不退化、记录级不失控**：通过
   （paraphrase_qa 16/17、paraphrase_decision 9/10、exact_term 8/8、记录级 33/35；
   混合为 17/17、10/10、8/8、34/35）。
3. **拒答信号可用**：不通过（扩展集 separation −0.132；最佳阈值误拒约 47% 可回答题）。

**综合结论：检索质量值得继续，但不能整体替换 BM25 上线，也不能接入硬拒答。**

建议：

- 生产默认暂时保持 BM25；把混合检索作为下一轮的候选路径。
- 不实现“Top-1 余弦低就拒答”的硬规则；最多做“低置信，请核对来源”的提示，且要
  先在更多 abstain 样本上验证。
- 下一轮优先做 reranker / LLM 语义校验解决拒答；同时做“每个 issue 只取最佳记录”
  或按 `type` 选记录，缩小混合的记录级差距。
- 如果只选一个检索器：混合适合“找 issue / 找候选”，向量适合“精确到结论记录”；
  两者可以组合成“混合召回 + 向量/重排定序”。

## 复现

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install torch==2.15.0 \
    --index-url https://download.pytorch.org/whl/cpu
.venv/bin/python -m pip install -r requirements.txt

.venv/bin/python scripts/embed_bge_m3.py
.venv/bin/python scripts/eval_vector.py --split formal \
    --out data/generated/eval_vector_result.json
.venv/bin/python scripts/eval_vector.py --split extended \
    --out data/generated/eval_vector_ext_result.json
```

## 限制

- 正式集只有 60 条、abstain 只有 2 条；扩展集 abstain 14 条，仍不足以定一个生产阈值。
- 评估只测检索是否命中 issue/记录，不测答案内容的忠实度；Faithfulness / 引用准确率
  仍需人工抽检。
- 没有跑 `--no-instruction` 消融，也没有比较 MPS 与 CPU 的速度。
- 记录级指标目前只在扩展集有 `expected_record_id`；正式集没有记录级对照。
- 向量实验不改变知识库的 14 字段 schema；所有生成物（`.npz`、结果 JSON）都不进 git。
- 后续 reranker 结果见 `docs/RERANK_RESULT_OLD_2026-12-17.md`：全局版不接入；issue-locked 版保持 35/35、记录级 35/35、记录级 MRR 0.829，作为下一轮候选。
