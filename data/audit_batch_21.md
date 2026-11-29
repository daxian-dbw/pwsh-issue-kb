# batch_21（slice_21）第二遍核查报告

- 核查员：第二遍核查（subagent）
- 日期：2026-11-27
- 范围：63 条记录、38 个有记录 issue、12 个零记录 issue（slice 共 50 个 issue）
- 事实来源：`data/api_slices/slice_21.json`；点赞数据：`data/comment_reactions.json`
- 改动文件（仅此一个）：`data/knowledge_full_batch_21.json`（原位修正，未增删记录，未改 record_id / issue_number / issue_url / labels / closed_at）

## 改动前后计数

| 置信度 | 改前 | 改后 |
|---|---|---|
| high | 48 | 48 |
| medium | 15 | 15 |
| low | 0 | 0 |

无置信度升降。类型计数唯一变化：`troubleshooting` 2 → 1，`workaround` 18 → 19（PS-24966-3 改类型，见下）。

## 改动清单（共 16 条记录）

### A. 内容修正（8 条）

| record_id | 改了什么 | 为什么 / 依据原文 |
|---|---|---|
| PS-24950-2 | summary 去掉 `[int[]]` | `[int[]]` 不出现在任何来源中；正文用的是 `[int]$test1`、`[int]$_`，jhoneill 用的是 `List[int]`（#24950 正文及 issuecomment-2642219963） |
| PS-25042-1 | detail "The reporter accepted the answer." → "The reporter thanked mklement0 for the reply." | 提问者 hyke123 只说了 "@mklement0 Thanks for your reply."（issuecomment-2671419972），没有明确接受结论；原表述夸大 |
| PS-25068-2 | detail 删除 "rkeithhill (COLLABORATOR) confirmed the symptom"；confidence_reason 同步改为 "no maintainer or contributor confirmation" | **错误归属**：rkeithhill 根本没有出现在 #25068 讨论串里；症状是 mikkolukas 本人报告的 "I get the same result."（issuecomment-2676535552）。置信度仍为 medium |
| PS-25069-1 | detail "iSazonov suggested reporting to .NET as a start." → "jborean93 suggested reporting to .NET as a start." | **错误归属**：iSazonov 没有出现在 #25069 讨论串里；建议报给 .NET 的是 jborean93 本人（"Most likely .NET for now…"，issuecomment-2677521962） |
| PS-25071-2 | detail "iSazonov confirmed the HelpFileHelpProvider angle is worth investigating." → "iSazonov raised HelpFileHelpProvider as a possible angle ('So perhaps it is an issue with HelpFileHelpProvider')."；并补来源 | iSazonov 只是推测性提问（issuecomment-2686885922），"confirmed … worth investigating" 夸大了确定性 |
| PS-24986-1 | detail 末尾加 caveat：报告者截图显示 7.4 亦受影响，与 TobiasPSP 的 "not present in 7.4" 冲突，本记录从 maintainer-tier 确认 | 正文 Visuals 部分写明 "5.1, but the same thing happens in 7.4"，与 TobiasPSP（issuecomment-2669268200）的 "Not present in 7.4 and WPS" 直接冲突；原记录只采信了一方且未注明 |
| PS-25098-1 | detail "the profile took 38s to load on first run" → "the profile took 38s to load (38088ms; …)" | "on first run" 是编造的限定词，正文只写 "Loading personal and system profiles took 38088ms."；"a restart made it much faster" 有据（GameLord2011，issuecomment-2685899436） |
| PS-24966-3 | type `troubleshooting` → `workaround`；confidence_reason 同步改写 | 记录内容是 7.2 用户的替代做法（用 Add-Type 编译 C# 类或不用类），没有任何排查/诊断步骤，不符合 troubleshooting 定义（DESIGN.md §3.5）；status 与置信度不变 |

### B. 来源补录（10 条，共补 14 条 source；其中 PS-25071-2、PS-25098-1 已计入 A 类）

| record_id | 补的来源 | 原因 |
|---|---|---|
| PS-24983-1 | mklement0 issuecomment-2651509615；LadyCailin 正文（裸 issue 链接） | detail 中 "security rationale is weak / no execution by itself" 与报错原文出自该评论与正文，原 sources 只有一条 mklement0 评论，覆盖不全 |
| PS-24983-2 | mklement0 issuecomment-2651509615；LadyCailin issuecomment-2650449271 | detail 的 caveat（整条 pipeline 转字符串、AddCommand 与 AddScript 不可混用）与 "not ideal" 引文出自这两条，原 sources 只有一条 |
| PS-25029-1 | mklement0 issuecomment-2671504984 | detail 引用 "RFC process is all but dead" 出自该评论，原 sources 未收录 |
| PS-25027-1 | mklement0 issuecomment-2712119548 | detail 中 mklement0 的反驳（implicitly fixes many cmdlets、decision highly unlikely to be re-negotiated）出自该评论，原 sources 只有 SeeminglyScience 一条 |
| PS-25060-2 | iSazonov issuecomment-2673621799、issuecomment-2677379080 | detail 提到 iSazonov 的 `using container` 与 `using namespace [System.Data]` 讨论，原 sources 只有 MartinGC94 一条 |
| PS-25070-1 | sdwheeler issuecomment-3992046899 | detail 称 "closed as a duplicate of #24076 (sdwheeler)"，该断言的唯一来源就是 sdwheeler 这条评论，原 sources 未收录 |
| PS-25098-1 | GameLord2011 正文（裸 issue 链接）、issuecomment-2685899436 | 38s 与重启变快的事实出自正文与该评论，原 sources 只有 SeeminglyScience 一条 |
| PS-25025-1 | DmitryFX 正文（裸 issue 链接） | detail 的 host.docker.internal / 15s / Get-Module -ListAvailable 约 20s / telemetry 关闭无效等事实全部出自正文与后续评论，原 sources 只有 "Sort of solved" 一条评论 |
| PS-25013-1 | FstTesla issuecomment-3415918186 | detail 称 "The reporter offered to implement it"，即该评论 "I would like to work on this issue. Can I be assigned to this?"，原 sources 未收录 |
| PS-25071-2 | iSazonov issuecomment-2686885922 | 见 A 类第 5 行 |

分类统计：内容修正 8 条、置信度升降 0 条、来源修正 10 条（去重后共 16 条记录被改动）。

## 未改动的抽查结论

- **引用核对（程序 + 人工）**：全部 134 条 source（改后）逐条核对：comment URL 均指向讨论串真实存在的评论，author / author_association / is_maintainer 与原文一致；无 bot 来源（microsoft-github-policy-service[bot]、similar-issues-ai[bot] 均未被引用）。9 条裸 issue 链接来源全部是正文引用，author 均与 issue 作者一致（BubbaBubbles #24950、crazyjncsu #24964、ltrzesniewski #24986、FstTesla #25013、surfingoldelephant #25015/#25043、kbarnes3 #25068、bavalpey #25097、另有本次补录的 LadyCailin #24983、DmitryFX #25025、GameLord2011 #25098），符合 DESIGN.md §3.5 的 issue 级引用退化情形。
- **Enhancement 规则**：带 `Issue-Enhancement` 标签的 issue（#24927、#25027、#25029、#25036、#25042、#25043、#25050）记录类型全部为 design_decision / known_limitation / workaround，零违规。
- **置信度抽查**：
  - PS-24942-3 保持 high：点赞复核依据有效（核心评论 +16，自报修好，S-Yuan137 与 TonyWriting 确认），无故不降级；jinzzasol 的反例已在 detail 中注明。
  - PS-24951-2、PS-24944-2 的来源评论 +1 均为 3，未达 +1 ≥ 5 门槛，medium 正确（与 reactions_review.md 的未升级判定一致）。
  - 其余 high 均有 maintainer（MEMBER/COLLABORATOR/OWNER 或 Committee 名单）或非 bot CONTRIBUTOR 或 sdwheeler 的确认支撑；medium 的理由（单 NONE 作者、无 maintainer/contributor 背书）与事实相符。逐条核对未发现应升应降的遗漏。
  - PS-24944-1 的 high 依据较弱但合规：ArmaanMcleod（CONTRIBUTOR）指向线程安全集合方案，santisq 的回答引用 .NET 官方文档并附 C# 复现；维持 high。
- **type/status 抽查**：status 均按"问题本身是否已修复"判定，如 PS-25043-1（-ExcludeProperty 已由 PR #26514 实现）status=resolved 正确；PS-25068-1（winget-pkgs 侧已修复）status=resolved 正确；PS-24998-2（WG 承认是 bug 但 Won't Fix）status=not_planned 正确；PS-24966-1（NoRunspaceAffinity 解决提问者问题）status=resolved 正确。PS-24944-1（answer）与 PS-24944-2（workaround）内容重叠（同一 santisq 评论的 Monitor 模式），但类型分工不同，保留不合并。
- **同一 issue 内 high 记录矛盾检查**：逐 issue 检查，未发现两条 high 记录结论矛盾。#25015-1（WG 承认 Get-Uptime 是 bug）与 #25015-2（三态 switch 本身是设计、逐个 cmdlet 修）兼容；#24986-1 与正文截图的 7.4 之争是**串内冲突**（见改动清单），已在 detail 中标注而非另立矛盾记录；#25071-1（缺 .ExternalHelp）与 #25071-2（.HelpFile 需访问后才填充）是互补角度，无矛盾。
- **标题/labels/closed_at**：程序比对，63 条的 issue_title、labels、closed_at、issue_url、timeline_fully_covered 与 slice 完全一致（#24942 标题本身就带 "Title: " 前缀，非抽取错误）。

## 零记录 issue 抽查结果（12 个全部浏览）

| issue | 结论 |
|---|---|
| #24938 | 合理。conda 激活问题，提问者自认与另一 issue 相似后自行关闭，串内无答案/绕法（知识在 #24942） |
| #24939 | 合理。Issue-Meta，用户贴 Windows 修复脚本，无仓库知识 |
| #24952 | 合理（边缘）。畸形 powershell.config.json 导致启动崩溃的复现，仅正文、无讨论，以 duplicate（#7802）关闭；可主张正文复现本身算根因，但与 #24982/#25111 的处理一致，零记录可接受 |
| #24972 | 合理。内部 StyleCop 规则迁移 chore，无用户侧知识 |
| #24978 | 合理。正文只有一个 CMakeLists.txt 附件，标题 "???"，无知识 |
| #24981 | 合理。7.5 启动崩溃，fMichaleczek 标为 #24435 的 duplicate，串内无新信息 |
| #24982 | 合理（边缘）。GetReflectionType  bug 只有现象复现，无根因、无绕法、无 maintainer 定性，In-PR 标签但串内未提修复 PR |
| #25007 | 合理。snap 版 $PROFILE.AllUsersAllHosts 问题，无任何评论，no-activity 关闭 |
| #25039 | 合理。与 #24951 同一 CET shadow-stack 崩溃（同一 assert、同一退出码 0xc0000602），kasini3000 仅贴出 #24863/#24951 链接；知识已由 PS-24951-1/2 覆盖；同时该串反向证实了 PS-24951-1 的跨 issue 引用 |
| #25040 | **疑似漏记（见下节）** |
| #25045 | 合理。问终端分屏快捷键（终端功能非 PowerShell），提问者自认发错地方 |
| #25111 | 合理（边缘）。7.4+ 属性补全回归，只有现象复现，In-PR 但串内未提根因/修复 PR |

抽查 12 个，问题 1 个（#25040）。

## 疑似漏掉的知识清单（未自行补录，请主审定夺）

1. **#25040 应有一条 `answer` 记录**：mklement0（CONTRIBUTOR，issuecomment-2663574291）回复："this repo is exclusively for PowerShell (Core) 7 … for modules that ship with Windows as well as for problems with Windows PowerShell, use the Feedback Hub application." 与本批已抽取的 PS-25005-1（DnsServer 模块）、PS-25067-1（ConfigCI 模块）完全相同的"外联模块/5.1 问题请走 Feedback Hub"模式，且置信度依据相同（mklement0 CONTRIBUTOR）。建议补录一条 high 置信度 answer 记录，status=by_design。注意：提问者本人未复现该问题（转述合作伙伴报告），但 mklement0 的路由回答本身是确定的知识。
2. **#24952（边缘，不建议补）**：正文给出畸形 `powershell.config.json` 导致启动崩溃的复现与 `PSInvalidOperationException` 堆栈，可写一条 body-only 的 root_cause，但无任何讨论确认，且已判为 #7802 的重复；与 #24982/#25111 的零记录处理保持一致即可。

## 系统性问题（供规则层参考）

1. **Detail 引用了 sources 之外的评论（本批 6 条记录）**：抽取时常把同一串内多条评论的内容写进一条记录的 detail，却只列部分来源（PS-24983-1/2、PS-25027-1、PS-25029-1、PS-25060-2、PS-25070-1）。建议规则层要求：detail 中出现的每一个归属断言（"X 说…"、引文、版本号、PR 号）都必须对应一条列出的 source。
2. **归属错误集中在未核对作者身份的转述句**：PS-25068-2（rkeithhill 从未出现在 #25068）、PS-25069-1（iSazonov 从未出现在 #25069）都是 detail 里凭印象写出的归属。建议复核时对 "maintainer X 说…" 句逐一核对作者是否在串内出现过。
3. **正文来源的引用形式不统一**：本批 12 条正文引用使用裸 issue 链接，虽可验证但与评论级链接混在一起时不易区分。建议规则层明确：正文来源用裸 issue 链接即可，但应在 confidence_reason 或 detail 中注明"出自正文"（已有记录多已做到，PS-25025-1/PS-25098-1 本次补录后仍建议后续抽取保持）。

## 程序自查结果

- record_id 唯一（63 条）、14 字段齐全、sources 全部非空、无 bot 来源、全部来源 URL 与作者身份复核通过。
- 改后置信度：high 48、medium 15、low 0；类型：workaround 19、root_cause 15、answer 13、design_decision 12、known_limitation 3、troubleshooting 1；status：workaround_available 22、by_design 14、known_limitation 11、not_planned 10、resolved 6。
- 未跑 merge、未重建 MVP、未动其他 batch 文件。
