# 进度与待办

项目级的待办清单与已定的关键设计决策。细节在各专项文档，这里只记
结论与状态；改动待办状态时同步更新本文档，决策变更时在这里改结论
并注明日期。

- **定位**：首要用途是查已有答案（新问题 → 已有答案 / 绕法 / 定论），
  其次是问答与研究；不是 duplicate triage（仓库已有 similar-issues-ai
  bot 做纯粹的重复上报）。
- **当前状态（2026-11-29）**：知识库 2,046 条记录，覆盖 1,315 个 issue，
  312 个 issue 零记录；正式评估 57/60（Recall@5 0.98、MRR 0.88）；
  远程 main = 8b0d747；工作区有未提交改动（2026-11-29：DESIGN 第 3 章
  对齐实际 JSON、新增扩展评估集与 eval_vector.py 分类指标）；
  工作树约 4.7 MB（含 .git 约 8 MB）；MVP（hosted Space）已上线，
  与最新数据一致（2026-11-29 刷新）。

## 已完成（摘要，详细过程见 docs/PIPELINE.md）

- 语料：1,627 个已关闭 issue（2023-11-27 至 2026-11-26），正文与
  11,588 条评论；timeline 全量 31,909 个事件。
- 抽取与核查：2,046 条记录；作者权重规则（maintainer、WG 总结、全部
  非 bot contributor 为高权重，bot 为零权重）已冻结；验证按需触发
  （不批量抓）；置信度复核与 reactions 复核已做；正式评估 57/60。
- 向量实验脚本与操作指南已写好并提交（`scripts/embed_bge_m3.py`、
  `scripts/eval_vector.py`、`docs/VECTOR_EXPERIMENT.md`）。2026-11-29
  补充扩展评估集（`data/eval_vector_ext.json`，50 条）与 `eval_vector.py`
  的分类 / 记录级 / 拒答阈值分析；正式集仍保持 57/60，扩展集 BM25
  基线 33/50。
- `docs/DESIGN.md` 第 3 章已按实际 JSON（`issues_index.json` 12 字段、
  `knowledge_base.json` 14 字段）重写；原五表关系模型与未落地字段集中在
  §3.9 标注。
- 可移植化：git 仓库、`.gitignore`、requirements、Dockerfile、
  CONTRIBUTING.md、README 复用手册均已就绪。
- 本地清理：`raw/` HTML 快照（165 MB）、两个原始语料 JSON、
  本地快照 tarball 已删；恢复路径为 Release 快照包
  `raw-data-2026-11-26` 或用脚本重抓。

## 待办（按重要性）

1. **跑向量实验，定 embedding 模型**（最主要的一项）。脚本与指南
   已就绪，原机器阻塞在内存不足（约 590 MB 可用，需约 4 GB）；换到
   内存足够的机器后按 `docs/VECTOR_EXPERIMENT.md` 跑。验收标准：
   正式评估不跌破 57/60、#9284 是否解决、扩展集 paraphrase 类是否
   有提升且 exact_term 不退化、拒答信号（abstain 与可回答 case 的
   top-1 余弦是否分得开）。扩展集 50 条已就绪（BM25 基线 33/50）。
   候选：本地 BGE-M3、Gemini
   Embedding 001、Azure 上的 text-embedding-3-large。
2. **托管选型与后端建设（REST API）**。厂商未定（VPS / Fly.io /
   Railway / Azure Container Apps）；`docs/BACKEND_DESIGN.md` 仍有
   开放问题（向量是否随后端批量发布、每周任务跑在哪里、反馈入口）；
   Dockerfile 已写但从未构建验证（本机无 Docker，需在别的机器上验）。
3. **每周更新机制**。知识库是 2026-11-26 的快照；计划是定时任务
   （增量抓取 → 抽取 → 合并 → 评估把关 → 开 PR 人工审，不静默发布），
   依赖第 2 项。
4. **覆盖更早窗口**（2023-11-27 之前已关闭的 issue）。抓取与合并
   脚本已就绪，按 `README.md` 复用手册走新窗口流程。
5. ~~`.gitignore` 补两行~~：`data/vectors_*.npz` 与
   `data/eval_vector_result.json`——**已做**（commit b219dfd，
   2026-11-29），生成物不再会被误提交。
6. **长期债**：评估集由实现者编写（非盲测），且只测检索不测记录内容
   保真度；MVP 是静态页，无反馈入口、无搜索统计。

## 关键设计决策

### D1 存储：知识库记录与向量记录不用数据库，文件 + 内存索引足够

（2026-11-28 定，2026-11-29 用最新数字复核，结论不变。）

- **当前规模**：2,046 条记录，`knowledge_base.json` 3.4 MB；向量
  矩阵按 3072 维算约 24 MB。
- **规模天花板**：PowerShell 仓库历史上总共只有 12,388 个已关闭
  issue（2026-11-29 查 GitHub Search API），已覆盖 1,627 个；即使
  把全部窗口补齐，记录数最多约 1.5 万条，知识库约 26 MB，向量
  （3072 维）约 180 MB——内存放得下，暴力算余弦相似度仍是毫秒级。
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

BM25 与向量并行各取 Top-50，RRF 合并（`score = Σ 1/(60 + rank)`），
Top-20 进 reranker；BM25 是兜底（精确术语、cmdlet 名、报错文本是
它的强项）。详见 `docs/DESIGN.md` §5。

### D4 模型选型以实验定，不以榜单分定

Embedding 模型最终以正式评估上的实验成绩定（见待办第 1 项）；
准确度优先，开销其次。

### D5 原始语料是脚本的中间产物

（2026-11-29 定。）`issues_raw_api.json` 与
`issues_timeline_api.json` 是抓取脚本的本地写出产物，从未进 git；
可重抓，不必长期保留。本机已删，需要时用 `fetch_api.py` /
`fetch_timeline.py` 重抓（需 PAT）或从 Release 快照包
`raw-data-2026-11-26` 恢复。`.gitignore` 条目保留，防重抓后误提交。
