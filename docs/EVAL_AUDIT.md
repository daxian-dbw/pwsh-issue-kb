# 评估集 Phase 1 只读审计（2026-12-21）

> 范围：`data/eval_formal.json`（60 条）+ `data/eval_vector_ext.json`（49 条）；
> 对照当前 `data/knowledge_base.json`（2,028 条）、`data/issues_index_2023-2026.json`（1,627 个 issue）
> 和最新生成结果。本次**没有修改**评估集或 KB。
>
> **Phase 2 已执行（2026-12-21）**：两条旧文件合并为 `data/eval.json`
> （formal 60 + extended 49）；本文中出现的旧文件名引用是 Phase 1 当时的快照。

## 审计方法

- 统计两套 JSON 的顶层 metadata、case 字段、kind / category；
- 校验 `expected` 是否存在于 issue 索引、是否仍有 KB 记录；
- 校验 `expected_record_id` 是否存在、是否属于 expected issue、confidence 是否 high；
- 对 query 做大小写/空白归一化，找 exact duplicate、跨集重叠、同 issue 重复；
- 用 token Jaccard ≥ 0.6 找 near-duplicate，再人工看是否存在语义重复；
- 检查 `kind` 与 expected record `type` 是否一致；
- 检查 abstain 标签和 formal notes 是否仍符合当前事实。

## 1. 通过项（无需修正）

- **109 条 case**：formal 60、extended 49；无重复 `id`（extended 49 个 ID 均唯一）。
- **expected issue 全部有效**：所有非 abstain 的 expected issue 都在
  `issues_index_2023-2026.json` 中，并且当前 KB 至少有一条记录。
- **expected record 全部有效**：extended 的 35 个 `expected_record_id` 都存在，
  且所属 issue 与 `expected` 一致；全部为 `confidence=high`。
- **abstain 标签完整**：formal 2 条、extended 14 条，expected 均为 `null`，
  没有误带 `expected_record_id`。
- **无 exact duplicate query**：两套集内部都没有归一化后完全相同的 query；
  跨集也没有同一 query；cross-set expected issue overlap = 0。
- **没有 expected issue 落在“无记录 issue”上**。

## 2. 合并前需要处理的 schema / metadata 问题

### Formal 缺字段

`data/eval_formal.json` 的 60 条全部只有：

```text
query, expected, kind
```

因此：

- 没有 `id`：60 条 case 目前无法被稳定引用；
- 没有 `category`：formal 的类别统计只能按 `kind`，无法和 extended 的
  `paraphrase_qa` / `exact_term` / `paraphrase_decision` / `abstain_far` /
  `abstain_near` 统一；
- 没有 `expected_record_id`：formal 没有记录级标签，**合并时不要凭空生成**；
- 没有每 case 的 `note`：后续审计修正无法在 case 上留痕。

`data/eval_vector_ext.json` 已有全部字段，49 条均有：

```text
id, kind, category, query, expected, expected_record_id, note
```

### Formal metadata 有过时内容

formal 的 top-level `notes` 仍提到：

- `scripts/eval_sample.py` / sample eval（已退役）；
- `data/issues_raw_sample.json`（旧的 sample 语料）；
- “五个 case 还没有 sample-KB records，等 full-corpus KB 完成再测”（full-corpus
  KB 已经是当前金标准）。

这些都是历史说明，合并时应删掉或移到审计历史，不要继续作为当前评估集的
metadata。

### Extended metadata 名称过时

`data/eval_vector_ext.json` 的 `name` 仍叫
`PS-KB vector experiment extended eval v1`。它现在也用于 reranker 实验；
合并文件应使用中性名称（例如 `PS-KB evaluation set`），并清楚标注
`formal` / `extended` 两个 split。

## 3. 重复与相似 case

### Formal 的重复 issue 组

Formal 60 条里有 17 个 issue 被多个 case 引用（共 37 个不同 expected issue）。
它们是**多角度测试**，不是 exact duplicate query：

- duplicate + QA 成对：24435、20892、17953、21074、20750、20782、28131、20400、
  9284、10983、7603；
- duplicate + QA + decision：19536、9552、17836、5699；
- duplicate + decision：23879；
- 26950 是 **2 条 decision**，不是 duplicate+QA 组合。

`26950` 的两条 case：

1. `Why was the automatic variable for current process path declined?`
2. `Why was Get-Process -Current preferred over a new automatic variable?`

该 issue 有两条 design_decision 记录：`PS-26950-1` 记录 Engine WG 否决新
automatic variable、偏好 Get-Process -Current；`PS-26950-2` 记录“新 automatic
variables 需要很高收益，否则会引入噪声/命名冲突”的一般政策。formal 没有
`expected_record_id`，所以这里**不把两条 query 硬绑定到某一条 record**。当前建议：
**两条都保留，在合并 schema 中给它们稳定 ID / note；不要当成重复删除。**

### Near-duplicate 检查

token Jaccard ≥ 0.6 的只有 3 对，人工检查后都不是语义重复：

- formal `Start-Process does not populate exit code with NoNewWindow`
  ↔ `Why does Start-Process not set the exit code with NoNewWindow?`
  —— 有意保留的 duplicate / QA 对；
- formal `Can I run PowerShell on Haiku OS?`
  ↔ extended `V-AF-01` OpenVMS —— 不同平台，均 abstain；
- extended `V-AF-06` Windows Phone ↔ `V-AN-03` Windows Server 2008 —— 不同平台，
  分别是 far / near abstain。

不把 token Jaccard 当作语义重复判定；以上不删除。

## 4. kind / expected record type

Extended 35 条 expected record 的 kind/type 分布：

| kind | expected record type | 条数 |
|---|---|---:|
| qa | root_cause | 9 |
| qa | answer | 8 |
| qa | workaround | 7 |
| qa | troubleshooting | 1 |
| decision | design_decision | 9 |
| decision | root_cause | 1 |

唯一的例外是 `V-PD-06`：`kind=decision`，expected 是 `PS-21784-2`（root_cause）。
这是此前明确修正过的标签：query 问的是 `$?`/退出码机制，`PS-21784-2` 才是直接
解释；`PS-21784-1` 只解释 REPL-by-design。**保留为已审核的例外，不再改回。**
它不需要改成 `kind=qa`，因为问题仍在问一个 by-design 行为的原因。

Formal 没有 `expected_record_id`，所以本阶段无法做 formal 的记录级标签审计；
若以后要测记录级，需要另行补 expected_record_id，不能在 merge 时自动推断。

## 5. Abstain

16 条 abstain（formal 2 + extended 14）标签结构完整，均无 expected issue/record。
当前结果只说明检索/rerank 分数不能形成可靠阈值，不说明这些 case 的 expected
标签有错：

- formal 的 Haiku OS / z/OS mainframe；
- extended 的 OpenVMS、Solaris/SPARC、AIX、ChromeOS、RISC-V、Windows Phone、
  ESXi、Arduino、Windows XP、.NET Framework 3.5、Windows Server 2008、
  CentOS 6、Ubuntu 16.04、Debian 8。

formal 的 2 条 abstain 在当前 baseline 下仍因 Top-1 是 high-confidence 记录而
“失败”，但这是旧 abstain 规则（看 record confidence）的问题，不是标签问题；
本阶段不改 abstain 规则或这些标签。

## 6. Historical / current

当前没有 `scope` 字段。需要单独决定是否在 merged schema 中加入：

```json
"scope": "current" | "historical"
```

明确值得复核的点：

- `V-PQ-09` 的 expected 是 `PS-23197-1`，内容是 PowerShell 7.4 ICU 依赖 root cause；
  7.4 已 EOL。此前的 KB 清理决定保留 root cause，所以它仍是有效记录，但它是否
  应该继续被当作“当前问答”case，需要单独定 `scope`。
- 7.4/7.5 时代的一般行为/设计题（formal 中不少）可能也有 historical 语义；
  不能因为“版本旧”就自动判错，必须有版本/证据。
- 本轮审计不建议用模型结果来判定 historical；`scope` 应在看模型分数前定，
  或至少只依据明确的版本/内容证据。

## 7. 当前 baseline（仅作上下文，不是本阶段修改）

- 正式集：BM25 57/60；vector 57/60；hybrid 58/60。
- 扩展集 49：hybrid answerable 35/35、record 34/35；issue-locked+CE
  answerable 35/35、record 35/35、record MRR 0.8286。
- formal 没有 record-level 标签；记录级指标只在 extended 有。

## 8. Phase 2 合并 schema（已执行）

推荐生成一个主文件，例如 `data/eval.json`：

```json
{
  "schema_version": 1,
  "name": "PS-KB evaluation set",
  "created": "2026-12-21",
  "splits": {
    "formal": "60-case acceptance gate",
    "extended": "49-case diagnostic set"
  },
  "cases": [
    {
      "id": "F-001",
      "split": "formal",
      "kind": "duplicate",
      "category": "duplicate",
      "query": "...",
      "expected": 24435,
      "expected_record_id": null,
      "note": ""
    }
  ]
}
```

建议：

- formal 按现有顺序生成 `F-001` … `F-060`；extended 保留已有 `V-*` ID；
- formal 的 `category` 暂用 `kind` 的值（duplicate / qa / decision / abstain）；
- extended 保留原 category；
- formal 的 `expected_record_id` 保持 `null`，不凭空补记录级标签；
- 清理 formal 的旧 sample metadata，extended 的 `name` 改为中性名称；
- 保留 `split`：**formal 仍是验收 gate；extended 仍是诊断集，不能把 109 条合并成
  一个通过率**；
- `scope` 若加入，先在 audit 中定规则再填；不要在本阶段凭模型结果填；
- `26950` 两条 decision 都保留，分别分配 ID / note。

## 结论

1. **引用完整性和 exact 去重没有发现问题**；全部 expected issue 有记录，全部
   extended expected record 属对应 issue 且为 high。
2. **主要工作是 schema/metadata 合并**：给 formal 补 `id` 和 `category`，清理
   过时 notes，统一名称与 split。
3. **需要人工决定但不阻塞合并的事项**：`26950` 两条 decision 保留；
   `V-PD-06` 的 decision/root_cause 例外保留；`V-PQ-09` 等是否标 historical。
4. **本阶段不删除任何 case**；没有基于模型失败修改标签。
5. Phase 2 已执行：`data/eval.json` 已生成，旧的两个评估文件已删除，脚本已改为 `--split` 接口；合并后 formal 仍是 57/60。
