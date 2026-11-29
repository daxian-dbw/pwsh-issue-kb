# batch_25（slice_25）第二遍核查报告

- **核查范围**：`data/knowledge_full_batch_25.json` 全部 64 条记录、50 个 issue（42 个有记录、8 个零记录）
- **事实来源**：`data/api_slices/slice_25.json`（原始讨论串，271 条评论）；点赞数据 `data/comment_reactions.json`
- **核查日期**：2026-11-27
- **核查方式**：逐条读原文核对 type / status / summary / detail / sources / confidence；程序预检来源 URL 真实性、作者与 association 一致性、bot 来源、Enhancement 类型违规；交叉引用逐条核对是否出现在本 issue 讨论串内；版本号/日期逐条核对
- **改动**：共改动 **9 条**记录（内容修正 7 条、置信度升级 1 条、类型+状态修正 1 条）；来源修正 0 条（程序预检：全部 source URL 均指向本 issue 真实评论或正文，作者与 association 全部一致，无 bot 来源）；未增删记录；未改 record_id / issue_number / issue_url / labels / closed_at

## 改动前后计数

| 置信度 | 改前 | 改后 |
|---|---|---|
| high | 57 | **58** |
| medium | 3 | **2** |
| low | 4 | 4 |
| 合计 | 64 | 64 |

类型计数变化：workaround 18→19、troubleshooting 2→1，其余不变（answer 11、root_cause 18、design_decision 14、known_limitation 1）。
状态计数变化：workaround_available 18→19、resolved 17→16，其余不变（known_limitation 14、by_design 9、not_planned 6）。

## 改动清单

### 1. PS-25735-2（workaround，medium → high）——置信度升级
- **改了什么**：confidence medium→high；confidence_reason 改写。
- **为什么**：该 workaround 出自 Engine WG 讨论，由 SeeminglyScience（CONTRIBUTOR、本仓库头号 WG 声音）在 WG 讨论串里提出；按 DESIGN.md 附录 C（2026-11-27 用户决定），非 bot CONTRIBUTOR 的确认可支撑 high。本批另有 6 条 contributor 提出的 workaround 均为 high（PS-25736-2、PS-25742-2、PS-25769-3、PS-25782-3、PS-25820-2、PS-25836-2），本条 medium 是批内不一致。
- **依据原文**：SeeminglyScience 2026-07-27 评论："The Engine WG discussed this today. … As a workaround (though admittedly unwieldy) you can do something like this:"（附 flag 方案代码）。
- **保留的诚实标注**：detail 中"未获 reporter 在帖内验证"一句保留；confidence_reason 也写明了这一点。
- **判断说明（请主审复核）**：全库先例是分裂的——PS-12544-2 同样是 SeeminglyScience 提出、未经验证的 workaround，复核后保持 medium；而批内多数同类记录为 high。本次按批内多数与附录 C 字面规则升 high；如主审认为"提议≠确认"应为统一标准，则应把本条连同 PS-25736-2、PS-25769-3、PS-25836-2 一并降回 medium（见"系统性问题"第 1 条），不要只改单条。

### 2. PS-25752-1（root_cause）——内容修正：删除推断版本号与编造的交叉引用
- **改了什么**：summary 删除 "(7.5.3)"；detail 删除 "See also #24749 and #25841 for the related Enter-key hang/close quirks, which the fix may not cover."；detail 中 "(#24749)" 改为 "the linked issue"。
- **为什么**：(a) 本帖来源 SeeminglyScience 只说 "planned to be included in the next servicing release"，未提 7.5.3——7.5.3 是抽取者推断（虽然后来在 #25841 帖里 jborean93 证实了 7.5.3，但不是本条来源的说法）；(b) #24749、#25841 均未出现在本 issue 的正文与评论中，"which the fix may not cover" 是 #25841 帖里的结论，被错移到本条——属跨 issue 污染。
- **依据原文**：SeeminglyScience 评论（2025-07-15）："Fixed in #25497 and planned to be included in the next servicing release."（无版本号、无 #24749/#25841）。

### 3. PS-25790-1（root_cause）——内容修正：删除跨帖措辞、纠正事实归属错误
- **改了什么**：(a) summary 删除 "due to a release-pipeline issue"；(b) detail 中 "(and Ubuntu 24.04, which only has libicu76 while the package lists older libicu versions)" 改为 "(and Ubuntu 24.04)；a separate report noted Debian 13 'Trixie' only has libicu76, which is not among the libicu versions the package accepts."。
- **为什么**：(a) 本帖 daxian-dbw 只说 "the Linux packages were not published to packages.microsoft.com"，"release pipeline issue" 是他在相关 issue #25860 帖里的措辞，不是本帖来源；(b) libicu76 是 Debian 13 Trixie 的情况（danielfdickinson 评论："Debian 13 'Trixie' only has libicu76"），原 detail 错误地把它归到 Ubuntu 24.04 头上（Ubuntu 24.04 实际有 libicu74，且在接受列表内）。
- **依据原文**：daxian-dbw 评论（2025-08-22）："For some reason, the Linux packages were not published to `packages.microsoft.com`."；danielfdickinson 评论（2025-08-12）贴出的 dpkg 报错与 "Debian 13 'Trixie' only has libicu76, not any lower versions."；Tau512 评论只说 "also affects Ubuntu 24.04"，未提 libicu76。

### 4. PS-25793-2（troubleshooting / resolved → workaround / workaround_available）——类型与状态修正
- **改了什么**：type troubleshooting→workaround；status resolved→workaround_available；confidence_reason 改写。
- **为什么**：按"status 按问题本身是否已修复判，不是'有没有办法'"的规则——单文件发布的应用无法自动加载 CimCmdlets 这一 SDK 限制在 PowerShell 里并未修复，reporter 只是在自己应用启动时设置 PSModulePath 绕过；且同 issue 的 PS-25793-1（root_cause）状态正是 known_limitation，两条记录的状态原本自相矛盾。内容本身是完整可用的绕法代码，故 type 应为 workaround 而非 troubleshooting（后者应为排查路径）。
- **依据原文**：reporter MacKey-255 评论（2025-07-31）贴出的最终方案 SetPowershellModulePath（在启动时拼 PSModulePath 加入 bundle 解压目录下的 runtimes\win\lib\net9.0\Modules）；TarunSaviynt 2025-11-17 确认该方案有帮助。
- **置信度不变**：仍为 high（reporter 方案 + 独立用户确认 + contributor fMichaleczek 指导）。

### 5. PS-25841-2（root_cause）——内容修正：PR 号注明出处
- **改了什么**：summary "is a bug fixed by PR #25497, expected in 7.5.3" 改为 "is a bug with a fix expected in 7.5.3"；detail 末尾加 "The fixing PR (#25497) is named in the related issue #25752."。
- **为什么**：本帖 jborean93 只说 "the bugfix for the text filtering is going to be in 7.5.3"，未提 PR 号；#25497 出自相关 issue #25752 帖里 SeeminglyScience 的评论。PR 号本身属实，但必须注明出处，不能写成好像是本帖来源说的。
- **依据原文**：jborean93 评论（2025-08-08）："Also the bugfix for the text filtering is going to be in 7.5.3 which is not out yet."；#25752 帖 SeeminglyScience 评论："Fixed in #25497…"。

### 6. PS-25855-1（known_limitation）——内容修正：把推测写成定论的问题
- **改了什么**：detail "The fix that added libicu76 support is PR #26792." 改为 "Kretikus pointed to PR #26792 as a change he expected to help; the libicu76 dependency fix discussed in the related issue #25865 is PR #25866."。
- **为什么**：Kretikus 原文是 "This PR should have helped:"（推测语气），原 detail 把它写成了已确立的事实；且相关 issue #25865 帖里 maintainer 明确的 libicu76 依赖修复是 PR #25866（daxian-dbw 评论）。
- **依据原文**：Kretikus 评论（2026-03-04）："This PR should have helped: https://github.com/PowerShell/PowerShell/pull/26792"；#25865 帖 daxian-dbw 评论（2025-10-27）："The fix #25866 was not backported to 7.5 branch…"。

### 7. PS-25856-1（answer）——内容修正：删除编造的对比、弱化未确证的因果
- **改了什么**：(a) summary "is caused by running on an unpatched Windows 10 build; update Windows to a fully patched build." 改为 "was reported on an unpatched Windows 10 build (10.0.19044.1288); iSazonov noted the build was not fully patched, and the reporter confirmed the issue then resolved (the exact update applied is not named in-thread)."；(b) detail 删除 "Note this is distinct from the SentinelOne startup crash in #24878 / #24863: here the cause is the unpatched OS, not a third-party agent."。
- **为什么**：(a) iSazonov 原文只是 "It looks like it is not full patched version."（推测），reporter 只说 "its resolved now"（未说明具体做了什么更新），原 summary 把推测写成了确证的因果与修复方法；(b) #24878 / #24863 / SentinelOne 在本帖正文与全部评论中一次都未出现，属抽取者注入的外部知识。
- **依据原文**：iSazonov 评论（2025-08-13）："It looks like it is not full patched version."；reporter ghost 评论（2025-08-13）："its resolved now"。
- **置信度不变**：仍为 high（maintainer 诊断 + reporter 确认已解决）。

### 8. PS-25865-1（root_cause）——内容修正：年份错误
- **改了什么**：detail "the .NET 9 supported-OS table was updated on 2026-10-28" 改为 "2025-10-28"。
- **为什么**：daxian-dbw 评论发表于 2025-11-17，说的是 "The table was updated on Oct 28th"——即 2025-10-28；2026-10-28 在当时是未来日期，属编造的年份。本批程序扫描中唯一的 "2026-" 日期错误。
- **依据原文**：daxian-dbw 评论（2025-11-17T19:48:18Z）："The table was updated on Oct 28th, after my comment was posted"（其前一条评论为 2025-10-27）。

### 9. PS-25854-1（root_cause）——内容修正：弱化无出处的断言
- **改了什么**：detail "it goes back to Windows PowerShell." 改为 "TobiasPSP noted such wrapping/unwrapping artefacts have existed from early on and went unflagged for years."。
- **为什么**：没有任何来源说该行为"可追溯到 Windows PowerShell"；TobiasPSP 原文是 "many of these behaviors existed from early on and weren't flagged in the past 15 years"。
- **依据原文**：TobiasPSP 评论（2025-10-29）。

## 未改动的抽查结论（55 条）

逐条读过原文后，以下记录无问题，抽查结论按组简述：

- **WG 决策类（high，来源为 MEMBER/COLLABORATOR 的 WG 结论）**：PS-25735-1、PS-25736-1、PS-25769-1、PS-25782-2、PS-25820-1、PS-25826-1、PS-25754-1、PS-25765-1（TobiasPSP/kilasuit 的 WG 成员申请标准与决定）、PS-25781-1（kilasuit；detail 已如实注明 reporter 的异议未解决）——类型、状态、置信度均正确，引文与原文一致。
- **maintainer 诊断/修复类（high）**：PS-25752-1（除已修正的两处外无问题）、PS-25778-1（jborean93 的 PR #25780 + reporter 实测有效）、PS-25790-1（除已修正的两处外无问题）、PS-25794-1、PS-25860-1、PS-25863-1/-2（daxian-dbw 的 WinGet 超时诊断与 PSCommandNotFoundSuggestion 设计澄清）、PS-25869-1/-2（daxian-dbw 的 remoting 栈解释与 Start-ThreadJob 绕法，数字 9110/1298/8845 与原文一致）、PS-25825-1、PS-25833-1（detail 诚实注明"fixing PR is not named in-thread"）、PS-25835-1（0x80040154 与"Class not registered"均在正文中）、PS-25836-1、PS-25859-1、PS-25761-1、PS-25775-1。
- **contributor 解答类（high，CONTRIBUTOR 确认）**：PS-25728-1、PS-25738-1（"literal 查找后 wildcard 也能工作"一句已在正文 "And now the first command set also appears to work..." 中核实）、PS-25739-1（-Verbose/$VerbosePreference 复现描述与正文一致）、PS-25742-1/-2、PS-25749-1、PS-25755-1（detail 自承"按 enhancement 限类规则记为 design_decision"，处理透明）、PS-25791-1（detail 含 237dmitry 的系统级 UTF-8 caveat，忠实完整）、PS-25744-1（PR #25186 已合并、未发布，status resolved 与 PS-25752-1 的处理一致，属"已合并修复"口径）。
- **reporter 确认类（high，提问者明确确认解决）**：PS-25741-1（"Yes it does!"）、PS-25784-1（-NoProfile 定位到 oh-my-posh，jhoneill 为 NONE 但提问者确认是 high 的合法依据）、PS-25793-1（fMichaleczek 的根因解释；-2 已修正）。
- **medium/low（均核实无升降理由）**：
  - PS-25754-2（low）：workaround 仅见于正文，NONE 身份 reporter，无人验证；issue 级 URL 来源正确（出处即正文）。
  - PS-25773-1（low）：$ProgressPreference 绕法见于正文，NONE 身份 reporter，无人验证，且 fmuecke 报告 7.5.5.0 仍有该 bug；#24575/#3366 的提及均在正文中。
  - PS-25855-2（medium）：kasini3000 自称 tested + cpressland 清理版，两人均为 NONE，+1 数分别为 0 与 1（未达 5 的点赞门槛），无 maintainer 背书——medium 正确。
  - PS-25860-2（low）：kasini3000 的 NONE 身份建议，reporter 未确认——low 正确。
  - PS-25865-4（low）：捆绑两条绕法，kasini3000 来源 -1×4、scibotaru 自报仅覆盖其中一条——与 reactions_review.md 的不升级决定一致，维持 low。
  - PS-25865-5（medium）：fdcastel + vand3rlinden 两位 NONE 用户一致确认，+1 均为 0——medium 正确。
  - PS-25865-2（high）、PS-25865-3（high）：点赞复核已升级（分别为 +6、+23 且有确认），依据有效，**未降级**；原文复核：-2 的 jsf9k 确认与 -3 的三人确认均属实。
- **同一 issue 内 high 记录矛盾检查**：#25769（by_design 决策 + 根因 + 绕法，同一行为的不同侧面）、#25782（根因 + WG 拒绝修复 + 绕法）、#25841（-PassThru 阻塞是 by design，Filter 失效是已修复 bug——不同缺陷）、#25863（WinGet 超时回归 vs 内置建议功能 by design——不同机制）、#25865（五条绕法为不同安装路径，无矛盾）、#25793（-1 known_limitation 与修正后的 -2 workaround_available 现已一致）——**均无矛盾**。
- **Enhancement 限类检查**：全部 8 个带 Issue-Enhancement 标签的 issue（#25736、#25741、#25742、#25749、#25754、#25755、#25826、#25855）的记录均为 design_decision / known_limitation / workaround，**零违规**。
- **来源程序检查**：64 条记录的全部 source URL 均指向本 issue 讨论串内真实存在的评论或正文；author 与 author_association 与原文逐一核对无误；无 bot 来源；is_maintainer 与身份相符。

## 零记录 issue 抽查结果（8 个，全部逐个读过讨论串）

| issue | 结论 | 理由 |
|---|---|---|
| #25732 Support Question | 零记录合理 | 正文为空，仅一条 bot 反馈征集评论，无任何人类内容 |
| #25756 macOS Terminal 显示转义序列 | 零记录合理 | 正文只有现象描述，两条评论均为 bot（similar-issues-ai 指 #9420 相似、policy bot 关闭），无人诊断、无答案 |
| #25783 Failed to install MSI package | 零记录合理 | 正文为 Burn 安装日志，两条评论均为 bot，无人类诊断 |
| #25787 Publish packages for CentOS/RHEL/Alma/Rocky Linux 10 | 零记录基本合理（见疑似漏掉清单第 1 条） | Enhancement 请求；reporter 最后凭 packages.microsoft.com 目录有包而自行关闭（"I will assume this was implemented"），无 maintainer 确认、无版本号，属未经证实的推测 |
| #25801 Minor typo in RegisterMicrosoftUpdate.ps1 | 零记录合理 | 拼写错误（Autmatic/predifened），ThioJoe 自愿提 PR 修复；无可复用的知识 |
| #25834 Only reason this is marked for the Engine WG… | 零记录合理 | 正文是 kilasuit 在 #25763 下评论的转贴片段，关于某 PR 是否需 Engine WG 复审；无结论性知识 |
| #25848 Guard condition may misfire due to case sensitivity | 零记录存疑（见疑似漏掉清单第 2 条） | 正文含完整根因分析与修复方案，但全帖无人回应、无 PR、无验证 |
| #25870 Release Process for v7.x.x | 零记录合理 | 发布流程 checklist（Issue-Meta），无人类实质讨论 |

## 疑似漏掉的知识清单（未自行补录，请主审定夺）

1. **#25787（EL10 包）——边缘候选，建议维持零记录**。Reporter 在 2026-08-26 称在 https://packages.microsoft.com/rhel/10/prod/Packages/p/ 看到 powershell 包并自行关闭。可抽一条 low 置信度 answer（"RHEL 10 包已出现在 packages.microsoft.com"），但依据只是 reporter 的"assume"，无版本号、无 maintainer 确认，且 nwsparks 式的事后质疑在 #25855 帖里已有先例。建议不补。
2. **#25848（pipeline guard 大小写）——最强的漏记候选，建议主审决定是否补一条 low 置信度 root_cause**。Reporter VbhvGupta（CONTRIBUTOR）正文给出完整分析：`release-githubNuget.yml` L194/L198 的条件拿 `skipPublish` 与小写 `'true'` 做大小写敏感比较，而 Azure DevOps 布尔 true 常展开为 `'True'`，导致 `ne('True','true')` 为真、发布任务在应跳过时仍运行，逻辑完全颠倒；并给出修复（`ne(${{ parameters.skipPublish }}, true)` 布尔比较）。全文无人回应、无 PR、无验证；issue 因无活动关闭。若补，来源只能是 issue 级 URL（正文），置信度 low，类型 root_cause（或 design_decision 不适用）。与本批已有的正文来源记录（PS-25754-2、PS-25773-1，均为 low）处理方式一致。
3. **#25756**：bot 提示与 #9420 相似（84%），但 bot 相似度不是已核实的 duplicate 关系，且 #9420 不在本批事实来源内，不作跨 issue 断言，不补。

## 系统性问题（供规则层修正，不要只改单条）

1. **Contributor 提出、未经验证的 workaround，high 与 medium 的界线不统一**。本批：PS-25735-2 原为 medium（本次升 high），PS-25736-2 / PS-25769-3 / PS-25836-2 为 high；全库先例分裂：PS-12544-2（SeeminglyScience 提出、未经验证）为 medium，而 PS-11999-2（mklement0 详解）在一份 batch 文件中为 high、在另一份中为 medium（同一 record_id 在不同 batch 文件中置信度不一致，见核查过程记录）。建议规则层明确一条可操作的界线，例如：contributor 给出**完整可直接使用的解法**（精确命令/代码）→ high；仅为**草图/模板**（含占位内容、"something like this"、"admittedly unwieldy" 等措辞）且无人验证 → medium；并统一处理全库中同一 record_id 在不同 batch 文件里置信度打架的情况。
2. **跨 issue 交叉引用是本批最常见的错误模式**（4 处，见 PS-25752-1、PS-25790-1、PS-25841-2、PS-25856-1，另有 PS-25855-1 的 PR 断言）。其中"Same root cause as #25794/#25860"类（PS-25790-1、PS-25794-1、PS-25860-1）在本批是**属实的**（三帖 maintainer 措辞相同的同一事故），与 PS-25752-1/PS-25856-1 的**编造**性质不同。建议抽取规则明确：跨 issue 断言只能写进 detail 的"另见"行，且必须能由本帖或被引帖的来源逐字支撑；版本号、PR 号不得跨帖搬运（PS-25752-1 的 7.5.3、PS-25841-2 的 #25497 均属此类）。
3. **"已合并未发布"的修复，status 口径需写进规则**。PS-25744-1（PR #25186 已合并、未进任何发布）与 PS-25752-1（#25497 已修复、待下个 servicing 发布）均记 resolved；若严格按"问题本身是否已修复（已发布）"判，两条都应降级。本次维持 resolved（与批内一致、且 detail 已写明发布状态），但建议规则层明确：merged-fix-PR 是否算 resolved，还是应另设口径（如 detail 注明"fix merged, not yet released"）。
4. **同一 record_id 在不同 batch 文件中置信度不一致**（核查中发现，非本批问题，提请主审注意）：PS-10683-1、PS-11999-2 在 `knowledge_full_batch_*.json` 的不同文件中分别为 high 与 medium。疑似 batch 文件版本漂移，合并前值得一查。

## 程序自查结果

- record_id 唯一：通过（64/64）
- 14 字段齐全：通过（无缺失字段）
- sources 非空：通过（无空 sources）
- 无 bot 来源：通过
- type/status/confidence 枚举值合法：通过
- 与改前备份 diff：仅上述 9 条记录的字段被改动；record_id、issue_number、issue_url、labels、closed_at 零改动
- PS-25865-2、PS-25865-3 仍为 high（点赞复核依据有效，未降级）
