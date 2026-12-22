# 进度与待办

项目级的待办清单与已定的关键设计决策。细节在各专项文档，这里只记
结论与状态；改动待办状态时同步更新本文档，决策变更时在这里改结论
并注明日期。

- **定位**：首要用途是查已有答案（新问题 → 已有答案 / 绕法 / 定论），
  其次是问答与研究；不是 duplicate triage（仓库已有 similar-issues-ai
  bot 做纯粹的重复上报）。
- **当前状态（2026-12-05）**：知识库 2,028 条记录，覆盖 1,313 个 issue，
  314 个 issue 零记录；正式评估 57/60（Recall@5 0.98、MRR 0.88）；
  向量首轮已跑（BGE-M3）：正式集向量 57/60、混合 58/60，扩展集混合可回答
  35/35，但拒答阈值不成立；reranker 全局版不接入；issue-locked 保持 35/35、记录级 35/35、记录级 MRR 0.829。
  本地 main = 9a1d00b；origin/main = e10d095（本地领先 2 个提交，尚未 push）。
  源码工作树约 4.7 MB（不含本地 `.venv` 与 `data/generated/` 生成物）。
  MVP 静态页上次记录刷新为 2026-11-29；当前工作树没有 `mvp/` 目录，未随
  2026-12-05 清理重建，需单独确认。

## 已完成（摘要，详细过程见 docs/PIPELINE.md）

- 语料：1,627 个已关闭 issue（2023-11-27 至 2026-11-26），正文与
  11,588 条评论；timeline 全量 31,909 个事件。
- 抽取与核查：2,028 条记录；作者权重规则（maintainer、WG 总结、全部
  非 bot contributor 为高权重，bot 为零权重）已冻结；验证按需触发
  （不批量抓）；置信度复核与 reactions 复核已做；正式评估 57/60。
- 向量实验脚本已提交（`scripts/embed_bge_m3.py`、`scripts/eval_vector.py`）；
  运行说明见 `docs/PIPELINE.md`「向量 / rerank 运行」。2026-11-29
  补充扩展评估集（现合并进 `data/eval.json`，49 条）与 `eval_vector.py`
  的分类 / 记录级 / 拒答阈值分析；正式集仍保持 57/60，扩展集 BM25
  基线 32/49。
- 首轮向量实验已完成（2026-11-30，BGE-M3，CPU）：正式集 BM25 57/60、
  向量 57/60、混合 58/60；扩展集可回答题 BM25 30/35、向量 33/35、
  混合 35/35；精确术语 8/8 未退化；`#9284` 被向量/混合找回。拒答阈值
  在扩展集上不可用（separation −0.132，最佳阈值只保留 52.8% 可回答题）。
  详见 `docs/VECTOR_RESULT.md`。
- reranker 实验已完成（2026-12-05）：全局 rerank 正式集 58/60、MRR 0.980，
  但扩展集可回答题 35→33，不接入；issue-locked rerank 正式集 58/60，扩展集
  可回答题保持 35/35，记录级 35/35，记录级 MRR 0.700→0.829，延迟约 1.0 秒；
  `#23197` 的过期 workaround 已清理，root_cause 保留。详见 `docs/RERANK_RESULT.md`。
- `docs/DESIGN.md` 第 3 章已按实际 JSON（`issues_index.json` 12 字段、
  `knowledge_base.json` 14 字段）重写；原五表关系模型与未落地字段集中在
  §3.9 标注。
- 可移植化：git 仓库、`.gitignore`、requirements、Dockerfile、
  CONTRIBUTING.md、README 复用手册均已就绪。
- 本地清理：`raw/` HTML 快照（165 MB）、两个原始语料 JSON、
  本地快照 tarball 已删；恢复路径为 Release 快照包
  `raw-data-2026-11-26` 或用脚本重抓。

## 过期知识审计（2026-12-05）

- 过期知识审计与两轮清理完成：删除 15 条（第一轮 11 条 + 第二轮 4 条）；
  `#26061` 合并为 `PS-26061-1`，`PS-24435-2` 已改写；C 节保留、D 节保持现状。
  KB 2,028 条；向量与评估已重跑。详见 `docs/CLEANUP_AUDIT.md` 与
  `docs/CLEANUP_LOG.md`。
- 评估集 Phase 1 只读审计完成（2026-12-21）：60 条 formal + 49 条 extended，引用
  完整性通过；formal 缺 id/category、旧 sample metadata 待清理，26950 两条 decision
  和 V-PD-06 例外已标记。详见 `docs/EVAL_AUDIT.md`。
- 评估集 Phase 2 已完成（2026-12-21）：合并为 `data/eval.json`（formal 60 +
  extended 49），旧的两个评估文件删除；脚本改为 `--split`；
  `eval_cases.py` 负责统一读取。合并后 formal 仍 57/60，向量/混合/rerank 结果
  与合并前一致。
- 下一步：用统一 split 继续筛选/验证，确定 issue-locked+CE 的生产候选；
  继续拒答验证。

## 待办（按重要性）

1. **检索后续：拒答与 reranker 改进**。向量首轮已完成（BGE-M3，详见
   `docs/VECTOR_RESULT.md`）：检索质量值得继续，但硬拒答不成立，暂不整体
   替换 BM25。全局 reranker 已放弃；issue-locked reranker 保持 35/35、
   记录级 35/35，记录级 MRR 0.829。下一步：审计并合并评估集；
   把 issue-locked 与 type/confidence 过滤组合；LLM 语义校验解决拒答；
   补更多 abstain 与困难负例；可选 `--no-instruction` 消融和 MPS 速度对比。
2. **托管选型与后端建设（REST API）**。厂商未定（VPS / Fly.io /
   Railway / Azure Container Apps）；`docs/BACKEND_DESIGN.md` 仍有
   开放问题（向量是否随后端批量发布、每周任务跑在哪里、反馈入口）；
   Dockerfile 已写但从未构建验证（本机无 Docker，需在别的机器上验）。
3. **每周更新机制**。知识库是 2026-11-26 的快照；计划是定时任务
   （增量抓取 → 抽取 → 合并 → 评估把关 → 开 PR 人工审，不静默发布），
   依赖第 2 项。
4. **覆盖更早窗口**（2023-11-27 之前已关闭的 issue）。抓取与合并
   脚本已就绪，按 `README.md` 复用手册走新窗口流程。
5. ~~生成物 ignore~~：2026-11-29 先补了向量 `.npz` / 结果 JSON 的规则；
   2026-11-30 统一为 `data/generated/`（除 `README.md` 外全忽略），
   生成物不再会被误提交。
6. **长期债**：评估集由实现者编写（非盲测），且只测检索不测记录内容
   保真度；MVP 是静态页，无反馈入口、无搜索统计。

## 关键设计决策

### D1 存储：知识库记录与向量记录不用数据库，文件 + 内存索引足够

（2026-11-28 定，2026-11-29 用最新数字复核，结论不变。）

- **当前规模**：2,028 条记录，`knowledge_base.json` 3.4 MB；向量
  矩阵按 BGE-M3 的 1024 维算约 8 MB。
- **规模天花板**：PowerShell 仓库历史上总共只有 12,388 个已关闭
  issue（2026-11-29 查 GitHub Search API），已覆盖 1,627 个；即使
  把全部窗口补齐，记录数最多约 1.5 万条，知识库约 26 MB，向量
  （1024 维）约 60 MB——内存放得下，暴力算余弦相似度仍是毫秒级。
- **写入模式**：只有一个写入方（每周批量更新，原子替换文件），没有
  并发写入；查询只有按 ID 取记录与 Top-K 检索，没有联表与事务。
  git 本身就是知识库的版本管理与备份。
- **翻盘条件**：一是出现用户产生的数据（反馈、账号、搜索日志），
  那种并发写入的数据才值得上数据库，但那是另一份数据，不是知识库
  记录；二是语料暴涨 100 倍——仓库的 issue 总数已经封顶，不可能。

### D2 内存索引现建现用，不落盘

- BM25 索引由 `scripts/bm25.py`（Python 侧）与 MVP 页内 JS 在加载时
  从 `knowledge_base.json` 现建：读入记录后在内存里算出词频、IDF、
  文档长度；每次启动都重建，磁盘上没有索引文件。
- 向量索引即加载进内存的 `.npz` 矩阵（向量 + record_id 对应关系），
  直接暴力算余弦相似度，不用 FAISS / ANN。

### D3 混合检索

BM25 与向量并行各取 Top-50，RRF 合并（`score = Σ 1/(60 + rank)`）。
向量实验在 RRF 后直接取 Top-5；reranker 第一版另见 D7。BM25 是兜底
（精确术语、cmdlet 名、报错文本是它的强项）。详见 `docs/DESIGN.md` §5。

### D4 模型选型以实验定，不以榜单分定

Embedding 模型最终以正式评估上的实验成绩定；准确度优先，开销其次。
首轮 BGE-M3 结果见 `docs/VECTOR_RESULT.md`；检索质量达标，但拒答
仍需下一轮验证，不能仅凭首轮就定为生产模型。

### D5 原始语料是脚本的中间产物

（2026-11-29 定。）`issues_raw_api.json` 与
`issues_timeline_api.json` 是抓取脚本的本地写出产物，从未进 git；
可重抓，不必长期保留。本机已删，需要时用 `fetch_api.py` /
`fetch_timeline.py` 重抓（需 PAT）或从 Release 快照包
`raw-data-2026-11-26` 恢复。`.gitignore` 条目保留，防重抓后误提交。

### D6 向量检索首轮：不替换 BM25，不接硬拒答（2026-11-30）

- 检索质量：混合检索在正式集 58/60、扩展集可回答题 35/35，精确术语
  8/8 未退化，`#9284` 已找回；向量在记录级 MRR 更高（0.8381 vs 0.700）。
- 拒答：扩展集 separation −0.132，最佳阈值 balanced accuracy 0.7357，
  只保留 54.3% 可回答题；没有可用的全局硬阈值。
- 结论：暂不替换生产 BM25，不实现“Top-1 余弦低就拒答”；混合检索作为
  下一轮候选，优先补 reranker / LLM 语义校验与记录级选择。

### D7 reranker：全局不接入，issue-locked 继续（2026-12-05）

- 全局 rerank：RRF Top-20 → CE Top-5。正式集 58/60、MRR 0.923→0.980；
  但扩展集可回答题 35/35→33/35，不接入。
- issue-locked：RRF 取前 5 个 issue，CE 只在同 issue 内选记录。扩展集
  可回答题保持 35/35，记录级 35/35，记录级 MRR 0.700→0.829；正式集 58/60；
  CPU 延迟约 1.0 秒。`#23197` 的过期 7.4 workaround 已清理，root_cause 保留。
- 评估集修正：V-PD-06 的 expected_record_id 由 PS-21784-1 改为 PS-21784-2；
  后者直接解释 $?/退出码机制。
- 结论：全局 rerank 不接入；issue-locked 作为 Q&A 记录选择器继续迭代，暂不生产。
  下一步：审计并合并评估集、type/confidence 过滤、LLM 拒答校验、轻量模型与
  更多样本。详见 `docs/RERANK_RESULT.md`。
