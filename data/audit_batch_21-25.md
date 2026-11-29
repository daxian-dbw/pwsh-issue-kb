# 第二遍 AI 核查汇总报告：batch_21–25（slice_21–25）

- 日期：2026-11-27
- 范围：331 条记录、250 个 issue（batch_21：63 条；batch_22：83 条；batch_23：60 条；batch_24：61 条；batch_25：64 条）
- 方法：5 名核查员各负责一批，逐条对照 slice 原文核查 type/status、内容忠实度、引用、置信度；主审复核各批报告、抽查关键改动、裁决批间标准不一致、跑程序校验
- 规则依据：DESIGN.md §3.5、§4.2–§4.6、附录 C；data/author_weights.json；data/reactions_review.md
- 各批详细报告：data/audit_batch_21.md、audit_batch_22.md、audit_batch_23.md、audit_batch_24.md、audit_batch_25.md

## 改动前后计数

| 置信度 | 改前 | 改后 |
|---|---|---|
| high | 271 | **269** |
| medium | 40 | **42** |
| low | 20 | 20 |
| 合计 | 331 | 331 |

| 状态 | 改前 | 改后 |
|---|---|---|
| resolved | 66 | **60** |
| known_limitation | 64 | **69** |
| workaround_available | 99 | **100** |
| by_design | 66 | **67** |
| not_planned | 36 | **35** |

类型变化仅 2 处：troubleshooting 19→17、workaround 88→90（PS-24966-3、PS-25793-2 两处类型修正）。

## 改动汇总（89 条记录，26.9%）

| 批 | 记录数 | 改动记录数 | 内容修正 | 置信度变动 | 来源修正 | 状态修正 |
|---|---|---|---|---|---|---|
| batch_21 | 63 | 16 | 8 | 0 | 10 | 0 |
| batch_22 | 83 | 12 | 6 | 1 降级 | 4 | 1 |
| batch_23 | 60 | 33（核查员 31 + 主审 2） | 19 | 1 降级 | 18 | 3（核查员 1 + 主审 2） |
| batch_24 | 61 | 19 | 11 | 1 降级 | 7 | 2 |
| batch_25 | 64 | 9 | 7 | 1 升级 | 0 | 1 |
| **合计** | **331** | **89** | **51** | **4（3 降 1 升）** | **39** | **7** |

注：同一记录可能同时计入多类（如 PS-25509-1 既是内容修正又涉来源），故分类数之和大于改动记录数。未增删记录；未改 record_id / issue_number / issue_url / labels / closed_at。

### 置信度变动 4 条
- 降级 high→medium：PS-25114-1（#25114，提问者一句"Ok, thank you"后继续追问，不构成"明确确认解决"）、PS-25505-1（#25505，报告者"I understand it now"是理解了回答，不是绕法被验证）、PS-25665-2（#25665，找到原因+指出修复途径≠确认修复有效）
- 升级 medium→high：PS-25735-2（#25735，SeeminglyScience 在 Engine WG 讨论中提出的 workaround，按附录 C contributor 规则；见"主审裁决"第 2 条，规则边界待定）

### 状态变动 7 条
- resolved→known_limitation：PS-25480-1（WG 只提议加 `-Delimiter`，无 PR）、PS-25616-1（只有"PR incoming"）、PS-25683-1（只有"fix submitted, planned for next release"）、PS-25419-1、PS-25482-1（主审追加，见下）
- not_planned→by_design：PS-25234-1（不活跃关闭而非否决，detail 自言"not rejected"）
- troubleshooting/resolved→workaround/workaround_available：PS-25793-2（限制未修复，reporter 只是绕过；与同 issue 的 known_limitation 记录自相矛盾）

### 内容修正代表性问题
- **编造事实**：PS-25115-1（"config.json 会在全新安装时覆盖旧文件"，全串无出处）、PS-25117-1（编造 `-replace` 归一化换行建议）、PS-25530-1（编造版本号 7.4.8/5.1）、PS-25752-1（推断的 7.5.3）、PS-25865-1（年份 2026-10-28 写成未来日期）、PS-25692-1（编造开关名 `-MultipleProperties`）、PS-25566-1（`[ValidateLength(1,10)]` 实为 `(0,2)`）
- **跨 issue 污染**：PS-25530-1（#24878 只在 bot 相似列表里、#24863 是另一 issue 的 duplicate 目标）、PS-25752-1（#24749/#25841 未出现在本串）、PS-25790-1（把 Debian 13 的 libicu76 错归到 Ubuntu 24.04）、PS-25856-1（SentinelOne/#24878/#24863 在本串一次未出现）、PS-25683-1（7.5.3 引自另一 batch）
- **归属错误**：PS-25068-2（rkeithhill 从未出现在 #25068）、PS-25069-1（iSazonov 从未出现在 #25069）、PS-25390-1（SeeminglyScience 被写成"Maintainer-side"）、PS-25676-1（mklement0 被写成"the maintainer's"）
- **代码被改写**：PS-25657-2（反射写法被改成 `[TypeAccelerators]::Add(...)`，该写法本身可能无法解析）、PS-25560-2（变量名与参数被改写）
- **限定词丢失**：PS-25457-2（"apparently"）、PS-25460-1（"as far as I know"）、PS-25599-1（条件句变定论）、PS-25647-1（maintainer 的"appears"）、PS-25677-2（"I guess"变"已知 bug"）、PS-25855-1（"should have helped"变定论）
- **同一 issue 内 high 记录直接矛盾**：PS-25509-1（推荐 `[WildcardPattern]::Escape()`）vs PS-25509-2（实验证明 Escape() 匹配失败）——已修正前者，矛盾消除

### 来源修正代表性问题
- detail 引用了未列出的来源（最普遍，共 39 条记录涉来源缺失）：正文事实未列正文来源、同串另一条评论未列入、报告者确认句未引用
- 指错来源 1 条：PS-25541-3（结论只在 daxian-dbw 17:53 评论里，原引 18:13 评论）
- 置信度理由张冠李戴 1 条：PS-25261-1（提问者"works!"确认的是 -LTS 脚本，不是本条的 winget 命令）

## 主审裁决（核查员提交、主审定夺的事项）

### 1. "resolved" 的证据标准（已裁决并执行）
批间出现分歧：batch_24 把"PR incoming / fix submitted"记为 known_limitation，batch_23 则保留了 4 条串内无合入证据的 resolved。主审逐条核对原串后定出分档线并执行：
- **有已合入 PR / 报告者确认修复 / Resolution-Fixed 标签 / maintainer 点名已审 PR → resolved**：PS-25492-2（PR #25510 已审、maintainer 同意接受）、PS-25432-2（maintainer 点名 PR #25511）、PS-25203-1（Resolution-Fixed 标签）、PS-25205-1（maintainer 提议 revert + In-PR 标签 + 已关闭）——维持 resolved。
- **只有修复方向 / 只要求提 PR / 只指出修复方法、无 PR、无标签 → known_limitation**：PS-25419-1（仅"Please pull the revert PR"，无 PR 号）、PS-25482-1（全串只有 1 条评论"Easy to fix"，无 PR）——主审追加改为 known_limitation（detail 已注明无合入证据）。
- 未决子问题（供规则层）：PR 已合入但未发布（如 PS-25744-1 的 PR #25186）是否算 resolved？本次维持 resolved，detail 已注明发布状态。

### 2. Contributor 提出、未经验证的 workaround，high 还是 medium（未决，提请规则层）
PS-25735-2（SeeminglyScience 在 WG 讨论中提出的 workaround，无 reporter 验证）本次按附录 C 字面规则与批内多数（PS-25769-3、PS-25836-2、PS-25736-2 同类均为 high）升为 high，**维持**。但全库先例分裂：PS-12544-2（同样是 SeeminglyScience 提出、未经验证）为 medium——那是 contributor 规则出台前的旧标准。核心问题是"contributor 提出解法"是否等于"contributor 确认结论"：若规则层定为"提议≠确认"，则 PS-25735-2、PS-25769-3、PS-25836-2 应一并降回 medium（不要只改单条）；若定为"完整可直接使用的解法即确认"，则 PS-12544-2 应升 high。**请主审/用户定夺后统一处理。**

### 3. batch_25 报告中"同一 record_id 在不同 batch 文件中置信度打架"的说法——主审核实为不成立
程序核查全部 33 个 batch 文件：**重复 record_id 共 0 个**。PS-10683-1、PS-11999-2 各只存在于 batch_03 一份文件中，均为 high，与合并后的 knowledge_base.json 一致。该说法不成立，无需处理（核查员可能对照了旧版数据）。

### 4. 其余提请主审注意（未改动）
- PS-25130-3：SydneyhSmith（CONTRIBUTOR）"same api as signtool"与 maintainer jborean93"不同 API"冲突，记录忠实引用未调和。
- PS-25297-2：status by_design 略显勉强（枚举中无更贴切值），已保留。
- PS-25439-1 与 PS-25439-2 的时序关系已在 detail 中加注（#25177 移除 legacy 提示）。

## 零记录 issue 抽查（45 个，全部浏览讨论串）

| 批 | 抽查数 | 合理 | 存疑/问题 |
|---|---|---|---|
| batch_21 | 12 | 11 | 1（#25040） |
| batch_22 | 7 | 7 | 0 |
| batch_23 | 8 | 7 | 1（#25496） |
| batch_24 | 10 | 10 | 0 |
| batch_25 | 8 | 7 | 1（#25848；#25787 为边缘，建议不补） |
| **合计** | **45** | **42** | **3** |

存疑的 3 个均为垃圾/无结论类 issue 之外的边缘情况（spam、空正文、纯指针类 issue 的零记录均合理，不再逐条列出，见各批报告）。

## 疑似漏掉的知识清单（未自行补录，请主审定夺）

1. **#25040（batch_21，最明确，建议补）**：mklement0（CONTRIBUTOR）回复"this repo is exclusively for PowerShell (Core) 7 … for Windows PowerShell / Windows 自带模块问题请走 Feedback Hub"，与本批已抽的 PS-25005-1、PS-25067-1 完全同模式。建议补一条 high 的 answer 记录，status=by_design。
2. **#25848（batch_25，最强候选）**：reporter VbhvGupta（CONTRIBUTOR）正文给出完整根因分析与修复方案（release-githubNuget.yml 大小写敏感比较导致发布逻辑颠倒），但全帖无人回应、无 PR、无验证。建议补一条 low 的 root_cause 记录，来源为正文（与 PS-25754-2、PS-25773-1 的正文来源 low 记录处理一致）。
3. **#25496（batch_23，边缘）**：报告者正文自述 about_*.txt 绕法（"This works around the issue"），但无人确认、核心问题无人回答。建议补一条 low 的 workaround，或维持零记录。
4. **#25787（batch_25，建议不补）**：reporter 凭目录清单自行关闭（"I will assume this was implemented"），无版本号、无 maintainer 确认。
5. **#25259-3 的补充（batch_22，价值低）**：flawrist 称 7.5.1 可在 Win7 跑的非官方 hack（单人 NONE、跨 issue 引用），建议不补或在 PS-25259-3 加一句 caveat。
6. **#25694（batch_24，复现而已）**：tab completion 崩溃有完整复现但无人诊断、无结论，按规则零记录合理；若主审认为复现本身值得一条 troubleshooting，需另行抽取。

## 系统性问题（供规则层修正）

1. **detail 夹带未引用来源的事实（最普遍，39 条记录涉来源缺失）**：抽取时常把串内另一条评论/正文的事实写进 detail，却只列主来源。建议：抽取 prompt 与规则校验（DESIGN.md §4.5）增加"detail 中每个事实断言必须被 sources 覆盖"的检查，或在复核清单中单列"逐句溯源"；正文事实必须把 issue 本身列为来源。
2. **限定词丢失**：apparently / as far as I know / I guess / 疑问句 / "should have helped" 等在抽取时被写成断言（本批至少 10 处）。建议抽取规则增加"保留来源的限定词，summary 不得比来源更肯定"。
3. **编造标识符**：版本号、开关名、参数名、日期年份只许抄录来源中出现的，不得按语义"起名"或推断（PS-25692-1、PS-25530-1、PS-25752-1、PS-25865-1）。
4. **代码/命令必须逐字抄录原文**，禁止"简化"或"规范化"改写（PS-25657-2 最严重；另有 PS-25560-2）。
5. **跨 issue 事实不得混入本 issue 记录**：版本号、PR 号、根因结论不得跨帖搬运；跨 issue 断言只能写进 detail 的"另见"行并标注来源 issue；不得引用 bot 相似列表（PS-25530-1）。
6. **"提问者确认"的高置信度标准**：致谢、"I understand it now"、"我会注意"不等于确认解决；high 须有明确的 "fixed / solved / works / as expected" 类表述，或提问者明确采纳解法并报告结果。且须区分答案被接受（概念性问题可算）与绕法/修复被验证（须报告者明确说跑通过或贴出结果）。
7. **"resolved" 证据标准**：按主审裁决第 1 条分档，写入规则。
8. **归属句须核对作者是否在串内出现过**：PS-25068-2、PS-25069-1 均为凭印象写出的归属；"maintainer X 说…"句逐一核对。
9. **Contributor workaround 的 high/medium 界线**：见主审裁决第 2 条，待规则层定夺后统一处理。

## 程序校验结果（主审复跑，5 批）

- 记录总数 331 条，record_id 唯一（批内与跨批均无重复）
- 14 字段齐全、sources 全部非空、无 bot 来源
- type/status/confidence 枚举值全部合法
- Issue-Enhancement 限类规则：0 违规
- record_id / issue_number / issue_url / labels / closed_at 未被改动（各批报告均有备份 diff 佐证；batch_23 的主审追加改动仅动 status/detail）
- 注意：合并后的 data/knowledge_base.json 与 MVP 尚未重建（主审统一处理时重跑 scripts/merge_batches.py）
