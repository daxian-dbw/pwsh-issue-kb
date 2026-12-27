# PowerShell Issue 知识库演进路线图

最后更新：2026-12-26。

## 目标

当前项目已经具备可用的 7,880 条 active KB、统一检索入口、159-case 评测
和最小 FastAPI/MVP。但是它仍然是一个有时间截止点的本地快照，不是一个
持续覆盖、持续更新、可在云上运行的知识系统。

后续工作分成三个依次推进、彼此关联的阶段：

1. 补齐所有现有 issue 的知识覆盖。
2. 建立从 GitHub 变化到 KB 发布的自动增量更新 pipeline。
3. 根据真实数据与更新 workload 选择云部署和向量检索基础设施。

本路线图只定义产品目标、边界和实施顺序。具体抽取规则仍以
`DESIGN.md` 为准，日常实现状态以 `PROGRESS.md` 为准；现有服务职责和
运行入口以 `api/main.py`、`scripts/retrieval.py` 与 `README.md` 为准。

## Gap 1：现有 issue 的覆盖仍不完整

### 当前缺口

- 当前 active KB 的 issue 来源截止到 2026-11-26 左右；之后关闭的 issue
  尚未加入。
- 当前 KB 主要覆盖已关闭 issue，还没有系统处理所有 open issue。
- 已关闭 issue 不等于一定产出知识；旧 issue 中没有记录的部分可能是无知识、
  信息不足或抽取缺口，必须能够区分。
- Open issue 仍在变化，不能直接套用 closed issue 的最终结论语义。

### 目标

建立可复现、可审计的当前 snapshot：

- 对现有 closed issue 形成从 2016 至当前时间的连续覆盖。
- 对所有 open issue 至少完成状态分类和可检索性判断。
- 对仍有价值的 open issue 提取当前可用知识，但不把讨论中的观点冒充为
  已确认结论。
- 对没有知识产出的 issue 记录明确原因，而不是无声跳过。

### 建议的分类模型

对 issue 记录至少区分：

| 状态 | 含义 | 默认检索行为 |
|---|---|---|
| closed-confirmed | 关闭后仍有效的已确认答案、根因或设计结论 | 默认参与 |
| closed-historical | 对理解旧版本有价值，但已不适用于当前版本 | 默认降权或仅显式查询 |
| open-verified | 当前维护者/可信来源验证的 workaround、根因或限制 | 可参与，但显示 open/可能变化 |
| open-under-investigation | 有讨论但结论未稳定 | 不作为确定答案；可作为线索返回 |
| no-knowledge | 没有可提取的可复用知识 | 只保留审计分类，不写入回答 KB |

这里的分类是产品层语义，不要求立即修改为不同的数据库。可以先扩展
现有知识记录的状态/元数据，并保持 JSON 为 canonical source。

### 实施顺序

1. **冻结完成标准**
   - 明确 closed cutoff、open issue 范围和每种状态的枚举。
   - 定义 `no-knowledge` 的判定和抽取覆盖率统计。
2. **补齐 closed backlog**
   - 抓取 2026-11-27 至当前的 closed issue。
   - 验证原有历史窗口没有遗漏。
   - 走现有抽取、校验、合并和评测流程。
3. **小样本试验 open issue**
   - 选择不同 label、讨论活跃度和年龄的代表样本。
   - 调整抽取 prompt、record 状态和检索策略。
4. **全量处理 open issue**
   - 先对全部 open issue 做分类。
   - 仅对有可复用知识的 issue 生成记录。
5. **发布 baseline**
   - 输出覆盖矩阵、跳过原因、record 版本和评测结果。
   - 记录完成时点，作为之后增量更新的 watermark 起点。

### 阶段验收

- closed 索引从旧 cutoff 到当前日期连续且无重复窗口。
- 每个 open issue 都有分类结果，或明确记录自动处理失败。
- 抽取结果可按 issue/来源追溯。
- combined eval 不回退，并增加 open-issue diagnostic cases。
- JSON schema、ID 唯一性、source 校验和 KB hash 均可复现。

## Gap 2：KB 必须从 snapshot 变为持续演进系统

### 目标

从 GitHub 变化自动生成并发布经过校验的 KB 更新。推荐的第一阶段不是完全
无人值守，而是：

> 自动发现变化、自动抓取、自动生成候选、自动校验；高影响变化进入人工审核；
> 审核通过后自动合并、构建索引并发布。

### 增量更新模型

```text
GitHub issue sync
  -> detect changed issues by updated_at watermark
  -> fetch latest issue, comments, timeline and relevant PR evidence
  -> classify impact and extraction action
  -> extract candidate record changes
  -> validate schema, sources and evidence
  -> risk policy / optional human review
  -> idempotent merge
  -> rebuild affected indexes and vectors
  -> run regression gates
  -> version and publish
```

### 必须识别的变化

| GitHub 变化 | 预期处理 |
|---|---|
| 新 issue | 首次分类；必要时生成 open 记录 |
| Open issue 新评论或编辑 | 判断现有记录是否新增、修改、撤销或不受影响 |
| Issue 关闭 | 把 open 候选转换为 closed 结论或撤销不成立内容 |
| Issue reopen | 降低旧 closed 结论稳定性并重新核查 |
| 标签或 milestone 改变 | 更新分类语义；不一定重新抽取 |
| Closed issue 新评论或关联 PR | 触发重新校验，避免旧结论过时 |
| 现有记录的来源失效 | 进入人工检查，不静默删除 |

### 工程要求

- 使用 `updated_at` watermark，同时支持手动覆盖重跑日期窗口。
- 对已处理的 issue/event 记录幂等键，重复执行不得产生重复记录。
- 保存同步 checkpoint、每次运行的输入范围、失败 issue、重试次数和结果统计。
- 每个 record change 能追溯到触发它的 issue update 和 source URL。
- 支持局部重建：只更新受影响 record 的向量，而不是每次全量编码。
- 低风险新增与高风险修改分开：
  - 低风险：自动通过既有 schema/evidence gate。
  - 高风险：状态变化、maintainer 结论冲突、删除、reopen、来源失效需人工批准。
- 发布前至少运行：
  - 数据 schema 与 source 验证
  - record/issue 唯一性与引用验证
  - combined eval smoke gate
  - open/update-specific regression cases
- 每次发布生成版本号、KB hash、向量 provenance 和变更摘要。

### 最小可行实现

第一版应提供一个手动触发命令或 workflow：

1. 同步自上次 watermark 以来的变化。
2. 下载受影响 issue 的最新内容。
3. 生成候选变更而不是直接修改 canonical KB。
4. 对候选运行自动验证并输出 review manifest。
5. 人工批准高风险项。
6. 合并并重建索引。

手动触发路径稳定后，再接定时调度。不要在 pipeline 语义未稳定前直接追求
无人值守。

### 阶段验收

- 同一个已批准的 change manifest 重放两次不会产生重复记录或额外变更。
  AI 重新抽取时允许措辞和候选拆分不同，但必须经过相同的机器校验、审核和
  eval gate。
- 人为中断后可从 checkpoint 恢复。
- 一次普通更新只处理变化 issue。
- 能正确处理 new/open-update/close/reopen/closed-update 五类测试 fixture。
- 失败不会覆盖上一次成功发布版本。

## Gap 3：云部署、向量搜索与成本优化

### 设计原则

先用 Gap 1/2 得到真实数据规模、更新频率、模型成本和查询特征，再选择
服务。不要在当前本地性能数据上推断云性能，也不要先把检索实现绑定到
某一个云厂商。

### 部署时必须确认的 workload

- KB record 数、全文数据量和向量维度。
- closed/open issue 每月新增与变化频率。
- 新增或变更一个 record 的嵌入成本。
- 预计查询量、并发和峰谷分布。
- `bm25`、`hybrid`、`global_rerank` 的实际使用比例。
- 可接受的查询延迟和冷启动。
- 需要的可用性、备份、恢复时间和数据保留期。

### 云能力评估矩阵

候选架构应至少比较以下能力，而不是只比较 QPS：

- 托管全文与向量混合检索、metadata filtering。
- 增量 upsert/delete 与 alias/版本切换。
- embedding/reranker 的部署方式和模型兼容性。
- API 服务的 autoscaling、冷启动和并发行为。
- GitHub token、模型密钥与云身份管理。
- 观测性：吞吐、延迟分位、失败率、模型调用成本、索引 lag。
- 月固定费用、查询费用、嵌入更新费用和人工运维成本。
- 数据备份、回滚、跨区域恢复和 vendor lock-in。
- 从当前 JSON + `.npz` 迁移的改造量。

### 比较范围

至少进行小规模可重复的 architecture spike，比较：

1. Azure AI Search + 托管 API 运行环境。
2. 其他云厂商的同类 managed hybrid search。
3. 轻量 FastAPI + managed vector database / search service。
4. 对象存储版本管理 + 小规模自建内存索引，仅作为低流量基线。

是否使用 Azure 不预先决定；选择标准是总拥有成本、增量更新适配度、
检索质量和运维复杂度。

### 观测与调优

上线前定义统一指标：

- Search：Recall@5/MRR、abstain 行为和按 closed/open 状态分组结果。
- API：p50/p95/p99 latency、失败率、冷启动、并发限制。
- Update：sync lag、抽取成功率、人工审核率、发布失败率。
- Cost：每千次查询、每次 KB 发布、每月固定运行成本。
- Reliability：索引 lag、发布回滚时间、故障恢复成功率。

调优顺序：

1. 检索质量和正确的更新语义。
2. 索引与增量更新效率。
3. 模型/候选深度和缓存。
4. autoscaling、实例大小和区域部署。

不要用本地 API benchmark 直接决定云规格；它只能帮助排除代码级错误。

### 阶段验收

- 用同一 KB snapshot、查询集和更新 workload 比较候选服务。
- 可在不修改 canonical JSON 的情况下重建/切换云端索引。
- 有明确的部署、密钥、监控、备份和回滚文档。
- 给出月成本区间及触发成本上升的 workload 条件。
- 生产索引可回滚到已验证的 KB/向量版本。

## 总体里程碑

### M1：当前 snapshot 补齐

- closed backlog 补齐。
- open issue 小样本规则稳定。
- open issue 全量分类。
- 当前 coverage baseline 发布。

### M2：增量更新 MVP

- `updated_at` watermark sync。
- candidate change manifest。
- schema/evidence/eval gate。
- 人工审核与幂等发布。

### M3：自动调度

- 定时同步与告警。
- partial index/vector update。
- 失败恢复和版本回滚。

### M4：云架构验证

- workload 基线。
- 2–3 个候选架构 spike。
- 质量、延迟、成本、运维比较。
- 选定部署目标。

### M5：生产部署

- 云上部署与监控。
- 密钥、备份、恢复和成本告警。
- 文档化更新和回滚流程。

## 当前建议的下一个动作

先执行 **M1 的 scope 固化**：

1. 确定 closed 的新 cutoff。
2. 设计 open issue 的状态枚举与抽取规则。
3. 选取 20–50 个代表性 open issue 做抽取试验。
4. 用试验结果更新 `DESIGN.md` 和 eval schema。

完成这些后，再实现同步工具；否则自动化只会更快地产生错误语义。
