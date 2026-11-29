# batch_23（slice_23）第二遍复核报告

- **复核范围**：60 条记录、50 个 issue（`data/knowledge_full_batch_23.json`），逐条对照唯一事实来源 `data/api_slices/slice_23.json` 原文；点赞数据 `data/comment_reactions.json`。
- **复核人**：第二遍核查员（subagent），2026-11-27。
- **规则依据**：`docs/DESIGN.md` §3.5、§4.2–§4.6、附录 C；`data/author_weights.json`；`data/reactions_review.md`。
- **改动总数**：**31 条记录**（内容修正 19 条、来源修正 18 条，其中 7 条两者兼有；置信度降级 1 条；状态修正 1 条）。未增删记录，未改 `record_id`、`issue_number`、`issue_url`、`labels`、`closed_at`。
- **置信度计数**：改前 high 50 / medium 10 / low 0 → **改后 high 49 / medium 11 / low 0**（唯一变化：PS-25505-1 high→medium）。
- **状态计数（改后）**：resolved 16 / workaround_available 13 / by_design 13 / known_limitation 11 / not_planned 7（改前 known_limitation 10、resolved 17；唯一变化：PS-25480-1 resolved→known_limitation）。

---

## 一、改动清单（31 条）

### A. 内容修正（summary / detail 与原文不符、编造、曲解、归属错误）

| record_id | 改了什么 | 为什么 | 依据原文 |
|---|---|---|---|
| PS-25509-1 | summary 删除"或用 `[WildcardPattern]::Escape()` 逃逸" 的推荐，改为"只逃逸 `[`；Escape() 逃逸两个括号、目前匹配失败，见 PS-25509-2"；detail"escaping bugs tracked separately"改为"escaping failure is a bug in its own right" | 同一来源（mklement0 2025-05-05 评论）先说可用 Escape()、紧接着用实验证明 Escape() 失败；原 summary 把已证伪的方法写成推荐，且与同 issue 的 PS-25509-2（high）直接矛盾 | #25509 mklement0 2025-05-05 评论："If you escape _both_ `[` and `]` - which is what `[WildcardPattern]::Escape()` does - the property name is unexpectedly _not_ matched"；"it _does_ work if you escape `[` _only_" |
| PS-25509-2 | detail"a bug that should be filed separately"改为"a bug in its own right (not merely a docs gap)"；detail"reporter verified in the body that the workaround syntax … works"改为"reporter documented in the body that direct quoted member access works"；confidence_reason 同步改写 | "filed separately"在全串中不存在（grep 无"separately"）；"reporter verified the workaround"与本条结论（escaping bug）无关，且"verified"一词在串中不存在 | #25509 mklement0 2025-09-03 评论："there's a _bug_ here … (your docs issue merely touches on an _incidental_ aspect of this bug report)"；正文 Error details 节："Using `ForEach-Object` to access the property works as expected: `$csv \| ForEach-Object { $_.'[JVN] Title' }`" |
| PS-25530-1 | detail"while 7.4.8 and 5.1 worked"改为"7.5.0 and 7.6.0-preview.4 crashed the same way, while 7.4.7 worked"；删除"Same root cause as #24878 …"整句及"(The duplicate target #24863 … CET shadow-stack assert.)" | 正文写的是"Installing 7.4.7 runs totally fine"，7.5.0 与 7.6.0-preview.4 同样崩溃；"7.4.8""5.1"在串中不存在；#24878 只出现在 similar-issues-ai[bot] 的相似列表里（bot 零权重、不能作来源），#24863 在本串中完全不存在（它是 #25550 的 duplicate 目标，不可跨 issue 引用） | #25530 正文；#25530 评论仅 3 条（bot 相似列表、JohnicBoom 确认修复、bot 反馈问卷） |
| PS-25566-1 | detail"[ValidateLength(1,10)]"改为"[ValidateLength(0,2)]"，并补输入 `"11111"`（5 个字符） | 正文复现用的是 `[ValidateLength(0,2)]$bar` 与 `foo "11111"`；(1,10) 是编造的数字 | #25566 正文："`PS> function foo {param ( [ValidateLength(0,2)]$bar) … PS> foo "11111"`" |
| PS-25540-1 | summary 与 detail 删除"(loading the DLL alone does not help)"及"ETS member definitions come from the module's types.ps1xml / module manifest" | 全串只有一条人类评论（jborean93），其中没有 DLL 与 types.ps1xml 的说法；该机制解释无来源 | #25540 jborean93 2025-05-12 评论全文："The formatting type for `ObjectSecurity` is loaded by pwsh but the ETS properties of that type are only defined in the `Microsoft.PowerShell.Security` module." |
| PS-25543-1 | detail 例子"(e.g. 2025-01-01 reported as week 01 instead of 01 of the previous year's week 52, or similar)"改为"(e.g. Monday 2025-05-12 returned week 19 instead of 20, while Tuesday 2025-05-13 correctly returned 20; it occurs in years where 1 January is a Wednesday)" | 原例子语义自相矛盾（"week 01 instead of 01 … week 52"），与正文复现完全不符 | #25543 正文："`Get-Date 12.05.2025 -uformat %V` → 19（Expected 20）；`Get-Date 13.05.2025` → 20"；"It seems this just happens in years when the 1st of January is a Wednesday" |
| PS-25492-1 | detail 删除"The reporter had considered the existing -SkipHeaderValidation for the header case；" | "-SkipHeaderValidation"在 #25492 全串（正文+20 条评论）中不存在 | grep #25492 全串：`SkipHeaderValidation` → False |
| PS-25459-2 | detail"(Original report #6920 … had been accepted as something to fix, then auto-closed without a fix.)"改为"(The original report #6920 had been tagged Up-for-Grabs.)" | 原文只说 #6920 被标为 Up-for-Grabs；"accepted as something to fix""auto-closed without a fix"均无来源 | #25459 mklement0 2025-04-26 20:16 评论："the original issue, #6920, was tagged as `Up-for-Grabs`." |
| PS-25535-1 | summary/detail 不再把"7.4.8/7.4.9 were internal releases. 7.4.10 was released publicly."作为 kilasuit 的原话引用；改为"kilasuit 链接了一个讨论称其为内部版本；报告者随后确认 7.4.10 已公开发布" | kilasuit 评论全文只是一条讨论链接"[As mentioned here its an internal release](…discussions/25389…)"，引用的句子不在该评论里；"7.4.10 was released publicly"是报告者 davidmatson 2025-05-21 评论的原话 | #25535 kilasuit 2025-05-10 评论；davidmatson 2025-05-21 评论："7.4.10 was released publicly, which resolves this issue."（davidmatson 即报告者本人） |
| PS-25545-1 | summary 归属修正：".rpm 支持与 .deb 是 #24076 的重复"改归 sdwheeler，".cm 通用包"归 iSazonov；detail 删除"sdwheeler noted the docs page lists .deb for Debian/Ubuntu x64 only" | ".rpm 支持 + duplicate #24076"是 sdwheeler 评论的内容，summary 原先全归于 iSazonov；"docs page lists .deb … x64 only"在 sdwheeler 评论中不存在 | #25545 sdwheeler 2026-03-03 评论："We only support Arm64 for Azure Linux .rpm. Support of Arm64 for .deb is a duplicate of #24076"；iSazonov 2026-01-29 评论："These packages are designed to be universal…" |
| PS-25536-1 | detail"mklement0 notes about_Switch was substantially revised (docs issues #12067, #12077)"改为"mklement0 filed docs issues #12067 and #12077 … and later reported about_Switch was substantially revised"；"The issue was closed as By Design."改为"jborean93 concluded the behavior is working as intended." | "substantially revised"是 mklement0 2025-05-20 的更新评论，不是 2025-05-13 创建 docs issue 的那条；该 issue 标签只有 `WG-Engine`，并无 Resolution-By Design，所谓"closed as By Design"无据（jborean93 原话是"this is working as intended"） | #25536 mklement0 2025-05-13 评论（创建 #12067/#12077）；mklement0 2025-05-20 评论："the about_Switch help topic has been substantially revised"；jborean93 2025-05-12 评论："this is working as intended" |
| PS-25442-1 | detail"[Console]::Title … renames a conhost console window, but does not rename Windows Terminal tabs."改为"[Console]::Title … was suggested as a workaround for renaming a console window." | "does not rename Windows Terminal tabs"在来源中不存在，且技术上可疑（WT 标签标题通常跟随控制台标题）；来源只说"as a workaround, you can always use `[Console]::Title`" | #25442 mklement0 2025-04-25 评论 |
| PS-25390-1 | detail"Maintainer-side contributor SeeminglyScience"改为"Contributor SeeminglyScience" | SeeminglyScience 的 association 是 CONTRIBUTOR，不是 maintainer；"Maintainer-side"属身份拔高 | #25390 来源作者 association：SeeminglyScience = CONTRIBUTOR |
| PS-25541-2 | detail"(works but is disallowed by compliance in the reporter's environment)"改为"(works, but PowerShell itself cannot roll the package back to 1.2.0 — that is disallowed by compliance — so this remains a user-side workaround)" | daxian-dbw 说的是 PowerShell 产品自身不能把包回滚到 1.2.0（合规要求），不是"报告者的环境"不允许；原句归属对象错误 | #25541 daxian-dbw 2026-07-29 18:13 评论："there is nothing much PowerShell can do except for rolling back to the 1.2.0 … package, but **that is disallowed by Compliance requirement**." |
| PS-25560-2 | detail 代码草图"$promptModulesLoaded / Import-Module CompletionPredictor"改为与来源一致的"$global:__did_load_interactive / Import-Module CompletionPredictor -Global" | 来源代码用的是 `$global:__did_load_interactive` 标志与 `-Global` 参数；记录改写了变量名并丢了参数 | #25560 SeeminglyScience 2025-06-25 评论代码块 |
| PS-25574-1 | detail 命名辩论列表删除不存在的"-Splatted"，改为"-Splat vs -SplatParameters vs -PSSplat vs @@{...}" | "-Splatted"在 #25574 全串中不存在；串内实际候选名是 -Splat、-PSSplat、-SplatParameters、-BindParameters、@@{...} | grep #25574 全串：`Splatted` → False；mklement0 2025-05-16 评论提议 `-PSSplat`；MartinGC94 评论提议 `@@{X="Y"}` |
| PS-25457-2 | summary"There is no automated process …"改为"There is apparently no automated process …" | 来源原话带"apparently"（推测语气），summary 删去后变成断言 | #25457 mklement0 2025-04-26 评论："there's apparently no automated process to update all installation sources automatically" |
| PS-25460-1 | summary"and cannot be disabled."改为"and, as far as is known, cannot be disabled." | 来源是转述的 SuperUser 回答，原话为"as far as I know, it cannot be disabled"；summary 删去限定词后变成绝对断言 | #25460 rhubarb-geek-nz 2025-04-27 评论转述："This message is for information; as far as I know, it cannot be disabled." |
| PS-25439-1 | detail 末尾追加跨记录说明："Note: maintainer daxian-dbw later stated (Aug 2025) that PR #25177 removed the legacy suggestion entirely, so the empty message no longer appears; enabling PSFeedbackProvider is still required to see typo suggestions (see PS-25439-2)." | 本条（2025-04 的理解：空提示=特性未启用）与同 issue 的 PS-25439-2（2025-08，daxian-dbw：#25177 已移除 legacy 提示）存在时序上的张力；不加注会让单读本条的用户以为"空提示"至今仍会出现 | #25439 daxian-dbw 2025-08-25 评论："This issue should've been fixed by …/pull/25177. The legacy suggestion for fuzzy command names is removed…" |

### B. 来源修正（增补遗漏的来源 / 替换指错的来源；均经逐条核对 author / author_association / is_maintainer / URL 与原文一致）

| record_id | 来源改动 | 原因 |
|---|---|---|
| PS-25362-1 | 增补 Dan-Albrecht（NONE）2025-04-22 评论 | detail 称"Dan-Albrecht filed PR #25421"，该事实只在该评论里，原来源（mklement0、kilasuit）未覆盖 |
| PS-25362-2 | 增补 kilasuit（COLLABORATOR）2025-04-21 17:53 评论 | detail 的 MSI 句（"needs separate tracking"）出自该评论，原唯一来源是 17:51 的另一条评论 |
| PS-25428-1 | 增补 issue 正文来源（cameronfairbairn，NONE） | detail"affects all platforms and PowerShell 7.4+"出自正文（"affects multiple recent PowerShell versions, including LTS (7.4) and … (7.5) and preview (7.6)"），原两个评论来源均未提版本 |
| PS-25432-2 | 增补 mklement0（CONTRIBUTOR）2025-05-08 评论 | detail"new method will be available on all types … in code targeting v7.6+"出自该评论，原来源（SeeminglyScience、powercode）未覆盖 |
| PS-25432-3 | 增补 mklement0（CONTRIBUTOR）2025-04-29 评论 | detail"(note it has no .AddRange() method)"出自该评论（"``[Collection`1]`` lacks an `.AddRange()` method"） |
| PS-25439-1 | 增补 daxian-dbw（MEMBER）2025-08-25 评论 | 与 A 节追加的 #25177 跨记录说明对应 |
| PS-25445-1 | 增补报告者 tonnesen-ncqa（NONE）2025-04-25 18:00 评论 | detail 称"the reporter confirmed the fix"，该确认（"It appears someone fixed the issue in the past hour."）原先未被引用 |
| PS-25457-1 | 增补报告者 tsteven4（NONE）2025-04-25 23:05 评论 | detail 称"The reporter confirmed it started working (7.5.1.0 listed)"，该 winget 输出原先未被引用 |
| PS-25459-2 | 增补 mklement0（CONTRIBUTOR）2025-04-26 20:16 评论 | detail 的 #6920 句出自该评论（见 A 节） |
| PS-25465-1 | 增补 mklement0（CONTRIBUTOR）2025-05-09 评论 | detail"idea was first discussed in #8692 with related issues #6856, #4135, #4715, #4626"出自该评论，原来源（theJasonHelmick、iRon7）未覆盖 |
| PS-25480-1 | 增补 3 条来源：SteveL-MSFT（MEMBER）2025-09-03、MartinGC94（CONTRIBUTOR）2025-09-03 19:49、MartinGC94 2025-09-05 15:44 | detail 叙述了"SteveL 先拒绝 → MartinGC94 反驳（Get-Clipboard 已按平台换行切分）→ AWX/Notepad 场景"三段，原来源（SteveL 10-01、daxian-dbw）只覆盖最后一段 |
| PS-25491-1 | 增补 mklement0（CONTRIBUTOR）2025-05-01 17:53 评论 | detail"keywords can still be used as function/alias/script names when invoked with & … e.g. New-Alias try Get-Date; & try."出自该评论 |
| PS-25509-2 | 增补 mklement0（CONTRIBUTOR）2025-05-05 评论 | detail 的 #17068 相关 bug（逃逸字符残留在新建属性名中）出自该评论的"A closely related bug"一节，原来源（9-03 评论+正文）未覆盖 |
| PS-25530-1 | 增补 issue 正文来源（JohnicBoom，NONE） | detail 的崩溃描述（0x80131506 / 0xc0000005、各版本表现）出自正文，原唯一来源是 JohnicBoom 的一句修复确认 |
| PS-25536-1 | 增补 2 条来源：237dmitry（NONE）2025-05-11、mklement0（CONTRIBUTOR）2025-05-20 | detail 的"[int] 转换绕法"出自 237dmitry 评论（mklement0 随后确认）；"about_Switch was substantially revised"出自 mklement0 5-20 更新评论（见 A 节） |
| PS-25541-3 | 来源由 daxian-dbw 2026-07-29 **18:13** 评论替换为同一作者 **17:53** 评论 | 本条结论（`pwsh -noninteractive` 避开崩溃、但 Tab 补全与 Get-ExecutionPolicy 仍崩溃）只在 17:53 的根因分析评论里；原引用的 18:13 评论全文是合规说明与 workaround 列表，完全不含该诊断测试——属于**指错来源** |
| PS-25543-1 | 增补 issue 正文来源（haarloserhund，NONE） | detail 的 %V 复现例子（2025-05-12 周一返回 19、周二返回 20）出自正文，原唯一来源是 iSazonov 的一句回复 |
| PS-25574-1 | 增补 issue 正文来源（iRon7，NONE） | detail 的"RFC0002 was rejected"出自正文（"The proposal for inline splatting has been rejected some time ago. … Rejected RFC: …/RFC0002-Generalized-Splatting.md"），原来源（SeeminglyScience、jborean93）未覆盖 |

### C. 置信度降级（1 条）

| record_id | 改动 | 书面理由 |
|---|---|---|
| PS-25505-1 | high → medium；confidence_reason 改写 | 唯一实质来源是 rhubarb-geek-nz（NONE）的单条评论；报告者 atiq-cs 的回复是"So sorry! I understand it now. You can close this issue."——确认的是**理解了回答**，不是 workaround 被试过/有效。DESIGN.md §3.5 的 high 依据"提问者明确回复'解决了'"未满足（与本批其他报告者确认形成对比：PS-25353-1"-LiteralPath works :-)"、PS-25461-1"Now it works"、PS-25457-1 贴出 winget 输出、PS-25535-1"which resolves this issue"）。原 confidence_reason 援引 §3.5 属于过度主张。降级后 medium 与事实相符；点赞数据亦不支持升级（该来源 +1 = 0）。 |

### D. 状态修正（1 条）

| record_id | 改动 | 书面理由 |
|---|---|---|
| PS-25480-1 | status resolved → known_limitation | 按"问题本身是否已修复"判：WG 只是**提议**加 `-Delimiter` 参数（SteveL-MSFT 2025-10-01："we propose adding a `-Delimiter`"），串内没有任何 PR、没有任何实现；detail 自身也写明"The thread does not name a merged PR implementing -Delimiter"。Get-Clipboard 只按平台换行切分这一限制仍然存在，故应为 known_limitation 而非 resolved。置信度保持 high（WG 决定本身由 maintainer 转述，依据充分）。 |

---

## 二、未改动的 29 条记录抽查结论

以下记录逐条对照原文后未发现错误，类型/状态/置信度/引用均合规（包括抽查时重点看过的点）：

PS-25353-1、PS-25354-1、PS-25368-1、PS-25390-2、PS-25419-1、PS-25428-2、PS-25431-1、PS-25431-2、PS-25432-1、PS-25439-2、PS-25446-1、PS-25447-1、PS-25459-1、PS-25459-3、PS-25461-1、PS-25464-1、PS-25465-2、PS-25480-2、PS-25482-1、PS-25486-1、PS-25492-2、PS-25493-1、PS-25509-3、PS-25541-1、PS-25542-1、PS-25556-1、PS-25560-1、PS-25565-1、PS-25570-1。

抽查中确认无误的关键点（抽样说明，非全部）：

- **置信度 high 均有据**：PS-25353-1（报告者"-LiteralPath works :-)"）、PS-25461-1（报告者"Now it works"+ mklement0 CONTRIBUTOR 确认）、PS-25570-1（报告者 jroy-meno 贴出两边输出对照并确认理解）、PS-25368-1（mklement0 CONTRIBUTOR 在正文中的源码级根因分析，无串内反驳）、PS-25556-1（daxian-dbw MEMBER 在正文中的根因分析）、PS-25541-1（daxian-dbw MEMBER 的完整实验矩阵与根因分析）、PS-25432-1（mklement0 CONTRIBUTOR + SeeminglyScience 转述 Engine WG by-design）、PS-25459-2（SteveL-MSFT MEMBER 转述 Cmdlets WG 决定）、PS-25493-1（iSazonov 拒绝新参数 + JustinGrote 主动合入 #25492）。
- **medium 均有据且理由诚实**：PS-25390-2、PS-25428-2、PS-25431-2、PS-25459-3、PS-25480-2、PS-25509-3、PS-25565-1 均为 NONE 身份单人建议、无 maintainer/报告者确认，medium 正确；PS-25460-1 的 confidence_reason 明确写出"cannot be disabled"部分依赖 NONE 身份转述的 SuperUser 回答，诚实。
- **点赞复核**：10 条 medium 记录的来源最高 +1 仅为 2（PS-25565-1 的 237dmitry 评论 +1=2），无一达到 reactions 升级门槛（单一来源 +1 ≥ 5 且内容实质+有确认），与 `reactions_review.md` 的全库复核结论一致，无遗漏升级；high 记录来源中 +1 ≥ 3 者（PS-25432-1/3、PS-25482-1、PS-25541-2 等）本身已是 high，无需处理。
- **Enhancement 规则**：全部 16 条来自 `Issue-Enhancement` issue 的记录均为 design_decision / known_limitation / workaround 三类，无 answer / root_cause / troubleshooting 违规。
- **来源程序核对**：全部 60 条记录的每条 source URL 均指向本串真实存在的评论或正文，author / author_association / is_maintainer 与原文一致，无 bot 来源（microsoft-github-policy-service[bot]、similar-issues-ai[bot] 只出现在串中，未被引用）。

---

## 三、同一 issue 内 high 记录矛盾检查

- **PS-25509-1 vs PS-25509-2（已修正，见 A 节）**：修正前 -1 的 summary 推荐 `[WildcardPattern]::Escape()`，-2 的结论是 Escape() 匹配失败——两条 high 直接矛盾。已修正 -1 的 summary，矛盾消除。
- **PS-25439-1 vs PS-25439-2（已加注，见 A 节）**：-1（workaround_available，2025-04 理解）与 -2（resolved，2025-08 #25177 移除 legacy 提示）是同一问题的先后状态，不构成逻辑矛盾，但单读 -1 会过时；已在 -1 的 detail 追加 #25177 的跨记录说明。
- **其余多记录 issue**（#25362、#25432、#25459、#25541 等）：-1/-2/-3 分别为机制、WG 决定、绕法/诊断，互补无矛盾。注：#25459 中 mklement0 曾称该行为"clearly a _bug_"（2025-04-26），而 WG 随后决定按 by-design 处理并只做文档（PS-25459-2）；两条记录分别忠实记录了机制分析与最终 WG 决定，归属清晰，不视为矛盾。

---

## 四、零记录 issue 抽查（8 个，全部逐个读过讨论串）

| issue | 结论 | 理由 |
|---|---|---|
| #25458 屏幕亮度变暗 | 合理 | 与 PowerShell 无关的笔记本亮度问题；唯一人类评论是 mklement0 的范围说明（"issues are solely focused on PowerShell 7 itself"），无知识可抽 |
| #25481 `_TEMPLATE/Bug_Report.yaml` | 合理 | 正文为无意义文本（"In file .git/COMMIT_EDITMSG undefined"），无任何人类评论 |
| #25496 Get-Help 找不到 psm1 顶部帮助块 | **存疑 1 处（见下）** | 见"疑似漏掉的知识" |
| #25549 `cd -` 在特殊字符路径失败 | 合理 | iSazonov 一句"Duplicate #25282"即关闭，无讨论、无答案；知识在 #25282 |
| #25550 终端打开报错无法使用 | 合理 | daxian-dbw 以 duplicate of #24863 关闭；串内无诊断、无答案 |
| #25555 aka.ms buildinfo-stable 指向 7.4.10 | 合理 | 无 maintainer 回复、无诊断、无修复确认，只有一位用户的催促；与 #25445–#25447 不同，本串无可引用的结论 |
| #25558 aka.ms powershell-release 指向 7.4.10 | 合理 | 只有 bot 评论，无人类讨论 |
| #25564 NuGet 7.4.10 全局工具安装失败 | 合理 | 以 duplicate 关闭（bot 相似 #24894），无人类诊断 |

**抽查结果：8 个中 7 个零记录合理，1 个存疑。**

## 五、疑似漏掉的知识清单（未补录，供主审定夺）

1. **#25496 —— 可能漏掉一条 low 置信度 workaround 记录**。报告者 DHorse2 在正文明确写道："Use the pattern `.\\MyModule\\en-us\\abou_MyModule.txt` per the documentation. This works around the issue."（并称"Contrary to the documentation, you can not place a help text (comment) block at the top of a module"）。但该 issue 因"Waiting on Author"被 bot 关闭：sdwheeler（CONTRIBUTOR）要求提供"incorrect documentation"链接与最小复现 psm1，报告者未回复，核心问题（Get-Help 为何找不到模块顶部帮助块）始终无人回答、无 maintainer 定性。按抽取规则，单人未经验证的建议至多为 low；且"绕法有效"只是报告者自述，未经第二人确认。故**未自行补录**，建议主审决定：补一条 low-workaround（来源为正文），或维持零记录。

## 六、系统性错误（供规则层修正，不要只改单条）

1. **detail 夹带未引用来源的事实（本批最普遍，共 18 条记录涉来源缺失）**。抽取时常把串内另一条评论/正文的事实写进 detail，却只保留了主来源。典型模式：(a) 报告者确认句未引用（PS-25445-1、PS-25457-1）；(b) 正文事实未引用（PS-25428-1 的版本范围、PS-25530-1 的崩溃描述、PS-25543-1 的复现例子、PS-25574-1 的 RFC0002）；(c) 同串另一条评论的事实未引用（PS-25362-1 的 PR #25421、PS-25432-2 的 v7.6+、PS-25465-1 的 #8692 列表、PS-25480-1 的先拒绝/反驳、PS-25509-2 的 #17068、PS-25536-1 的 [int] 绕法与文档修订）。建议：抽取 prompt 与规则校验（DESIGN.md §4.5）增加"detail 中每个事实断言必须被 sources 覆盖"的检查，或在复核清单中单列"逐句溯源"。
2. **"已修复"状态的证据标准不统一**。本批有 4 条 resolved 记录的修复在串内无直接证据：PS-25419-1（仅要求提交 revert PR，未见 PR 号）、PS-25482-1（仅指出一行修复，未见 PR 号）、PS-25492-2（PR #25510"complete, passed tests, reviewed"，未见合入确认）、PS-25432-2（PR #25511 已提交，未见合入确认）。本次均维持 resolved（issue 均以 completed 关闭、且 maintainer 明确指向修复路径/已审 PR），但 PS-25480-1（连 PR 都没有、只有 WG"提议"）已改为 known_limitation。建议规则层明确分档：**有已合入 PR/报告者确认修复 → resolved；有已审 PR 但未见合入 → resolved（须在 detail 注明未见合入确认）；只有修复方向/PR 请求 → 维持 resolved 需谨慎，优先 known_limitation 或在 detail 明确标注证据缺口；只有 WG 提议、无 PR → 不得标 resolved**。
3. **"报告者确认"的高置信度标准被放宽使用**。PS-25505-1 把报告者"I understand it now"当作 §3.5 的"解决了"来支撑 high（已降级）。同类表述（"I understand"、"Thanks, that makes sense"）在问答类 issue 中常见，但对 workaround 型记录而言，"理解了解释"≠"绕法被验证"。建议：high 的"提问者确认"须区分**答案被接受**（概念性问题可算）与**绕法/修复被验证**（须报告者明确说跑通过或贴出结果）。
4. **跨 issue 事实被写进本 issue 记录**。PS-25530-1 的"#24878 同根因""#24863 是 duplicate 目标且为 CET 原因"均不在本串内（#24878 只出现在 bot 相似列表中；#24863 是另一 issue #25550 的 duplicate 目标）。抽取时疑似把切片内其他 issue 的信息混入。建议规则层重申：记录的事实来源只限本 issue 的正文与评论，跨 issue 结论只能出现在 detail 的"另见"行并标注来源 issue，且不得引用 bot 相似列表。
5. **限定词丢失（hedge dropping）**。多处把来源的推测/限定语气写成断言："apparently no automated process"→"no automated process"（PS-25457-2）、"as far as I know, it cannot be disabled"→"cannot be disabled"（PS-25460-1）、"It's already possible …, right?"（疑问句）→"can already be …"（PS-25354-1，未改，因基本可接受但值得注意）。建议抽取规则增加"保留来源的限定词（apparently / as far as I know / I guess / 疑问句）"。

## 七、程序自查结果

- record_id 唯一：60 条，全部唯一 ✓
- 14 字段齐全：全部 60 条均为 14 字段 ✓
- sources 非空：全部 60 条均有 ≥1 条来源 ✓
- 无 bot 来源：0 条 ✓
- 全部来源 URL 复核：逐条对照 slice_23，author / author_association / is_maintainer 全部一致；5 条正文来源的 author 与 issue 作者一致 ✓
- 禁止改动字段：`record_id`、`issue_number`、`issue_url`、`labels`、`closed_at` 与改前完全一致；记录总数 60 条不变 ✓
- 改动前备份：`/tmp/knowledge_full_batch_23.bak.json`（临时备份，非项目文件）

## 八、留待主审确认的事项

1. #25496 是否补一条 low-workaround（见第五节）。
2. PS-25419-1 / PS-25482-1 / PS-25492-2 / PS-25432-2 的 resolved 状态：本次维持（理由见第六节第 2 条），如规则层收紧证据标准，这 4 条需同步复议。
3. PS-25505-1 的 high→medium 降级是本次唯一的置信度改动，判断依据是"理解≠验证"；如主审认为概念性问答的"I understand it now"可算报告者确认，可恢复为 high。
4. PS-25439-1 的 #25177 跨记录注记：-1 与 -2 的时序关系已在 detail 中说明，未改 -1 的 status（workaround_available，指"获得提示仍需启用特性"这一层面的事实仍成立）。
