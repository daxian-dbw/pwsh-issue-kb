# Timeline / PR 复核 B 组报告

- 裁决范围：44 个 issue（20777, 20782, 20791, 20817, 20827, 20892, 20895, 20914, 20920, 20934, 20949, 20961, 21013, 21028, 21064, 21073, 21087, 21088, 21102, 21149, 21160, 21186, 21197, 21221, 21232, 21284, 21285, 21292, 21299, 21319, 21339, 21347, 21357, 21367, 21440, 21453, 21467, 21492, 21510, 21525, 21548, 21553, 21555, 21557）
- 裁决标记数：48（A 19、B 2、C 27）
- 结论：维持 47 条，status 变更 0 条，措辞修正 1 条，需协调员定夺 0 条
- 改动清单文件：`data/timeline_pr_changes_group_B.json`（仅含 1 条措辞修正）
- 方法：三渠道互补核查——分片原文（正文与评论）+ timeline（关闭者/标签历史）+ `pr_merged_check.json`（合入状态权威来源）+ `issues_pr_refs_api.json`（搜索到的 PR 完整 body，以 body 为准判定是否真的修了该 issue）。`knowledge_base.json` 未改动。

## 一、改动清单

### （一）status 变更（0 条）

无。

### （二）措辞修正（1 条）

| 记录 | issue | 标记 | 改动内容 |
|---|---|---|---|
| PS-21367-1 | #21367 | A | detail 中 "-AdditionalChildPath was added in PS Core as a non-breaking way to pass extra segments (PR #2014)" 改为 "(the non-breaking approach was decided in the review discussion of PR #2014, which itself was closed without merging)"；status 维持 resolved 不变 |

依据：`pr_merged_check.json` 中 #2014 为 closed、merged=False，未合入的 PR 不可能把该参数加进代码库；串内 MartinGC94（2024-03-24）的原话只是引用 #2014 的评审讨论（"they decided to add that new parameter to make it a non breaking change"，链接为 PR #2014 的一条评论），即 #2014 是决策出处而非实现 PR。resolved 状态本身有独立证据：实现 PR #24677 正文写明 "Fixes #21367"、已于 2025-03-18T04:44:06Z 合入，issue 由 iSazonov 在合入后 1 秒（04:44:07Z）关闭。

## 二、逐标记裁决表

### A 类（19 条：resolved 记录引用的 PR 被标未合入/搜不到）——全部维持

本组 A 标记的噪音来源有四类，逐条核实后均不成立：

| issue | 记录 | 结论 | 依据（一句话） |
|---|---|---|---|
| #20777 | PS-20777-2 | 维持 | #20913 实际已合入（2023-12-13），daxian-dbw 亲口确认"resolved by PR #20913"且 7.4.1 下可用，Resolution-Fixed 标签由 daxian-dbw 加上 |
| #20791 | PS-20791-1 | 维持 | #20788 实际已合入（2023-11-29）；报告者 kilasuit 亲口确认"This was fixed by #20788"（未合入的是另一 PR #20792，与记录无关） |
| #20895 | PS-20895-1 | 维持 | #19903 不是 PR，是 issue 号（mklement0 原文"regression from #19903"并引用其评论），记录仅称其为回归来源，未称其为修复 PR |
| #20895 | PS-20895-2 | 维持 | #20793 已合入（2023-11-29）、#20863 已合入（2023-12-08，backport），SteveL-MSFT 亲口确认"Fixed via PR #20793" |
| #20914 | PS-20914-1 | 维持 | #20745 已合入（2023-11-30）；报告者 chrisdent-de 亲口确认"Closing, fixed in preview" |
| #20920 | PS-20920-1 | 维持 | #19755 已合入（2023-07-24）；记录正确地将其写为"有意改动"而非修复 PR（实现者 MartinGC94 解释了该改动） |
| #20934 | PS-20934-1 | 维持 | #20913 已合入（2023-12-13）；本 issue 为 #20768 的重复，mklement0 指明后者"already closed because the problem was fixed in #20913" |
| #21064 | PS-21064-1 | 维持 | #21068 确未合入，但记录已写明"#21068 was not merged; re-opened as PR #24600"；#24600 正文"2nd attempt at fixes: #21064"、已合入（2024-11-26），报告者确认 7.6.0-preview.2 已修复 |
| #21073 | PS-21073-1 | 维持 | #20749 已合入（2023-12-07），记录正确地将其写为"疑似引入回归的 PR"；修复 PR #21393 已合入（2024-04-15），daxian-dbw 在合入同时关闭本 issue 并加 Resolution-Fixed 标签 |
| #21186 | PS-21186-1 | 维持 | #103551 是 dotnet/runtime 跨仓库 PR（pr_merged_check 只覆盖本仓库，404 属预期）；mklement0 在串内记录其已登陆 .NET 9 preview 6，EliahKagan 在 7.5.0 实测确认，mklement0 总结"effectively resolved"，另有 Resolution-Fixed 标签 |
| #21221 | PS-21221-1 | 维持 | #17716 已合入（2022-07-25），记录正确地将其写为"疑似引入回归的 PR"；#21223 正文"Fixes #21221"、已合入（2024-02-26），daxian-dbw 在合入后 2 秒关闭本 issue |
| #21284 | PS-21284-1 | 维持 | #829 是 PowerShell-Docker 跨仓库 PR（404 属预期），串内 harryzcy 确认其已合入；maintainer theJasonHelmick 确认"AZL 3 x64 distribution is released to PMC and MCR" |
| #21285 | PS-21285-1 | 维持 | 同上（ARM64），theJasonHelmick 确认"AZL 3 arm64 distribution is released to PMC and MCR" |
| #21319 | PS-21319-1 | 维持 | #18356 已合入（2022-11-07），记录正确地将其写为回归来源；#21361 正文"Fix #20740, Fix #21319"、已合入（2024-03-21），daxian-dbw 在合入后 2 秒关闭本 issue |
| #21347 | PS-21347-1 | 维持 | #19715 已合入（2023-06-21），记录正确地将其写为引入该行为的改动；报告者亲口确认"I've tested that, and it does seem to work as desired…this issue is now technically resolved, so I'm closing it" |
| #21367 | PS-21367-1 | 措辞修正（见第一节） | status 维持 resolved（#24677 "Fixes #21367" 已合入 2025-03-18）；仅修正 detail 中对未合入 #2014 的错误归因 |
| #21453 | PS-21453-1 | 维持 | #11184 是 MicrosoftDocs/PowerShell-Docs 跨仓库文档 PR（404 属预期）；sdwheeler 亲口确认"Documentation was added in …/pull/11184"，并由其本人加上 Resolution-Fixed 标签 |
| #21467 | PS-21467-1 | 维持 | #20420 已合入（2024-05-07）、#24143 已合入（2024-08-13）；记录如实写的是二者"claimed to fix"但 7.4.5 仍复现，报告者实测 7.4.6 已保留设置后关闭本 issue |
| #21492 | PS-21492-1 | 维持 | #24451 已合入（2024-12-09）、#24652 已合入（2024-12-11），记录如实写明后者修了前者的 bug；iSazonov 关闭本 issue 并加 Resolution-Fixed 标签 |

### B 类（2 条：非 resolved 记录但有已合入且正文写 Fix #N 的 PR）——全部维持

| issue | 记录 | 结论 | 依据（一句话） |
|---|---|---|---|
| #20782 | PS-20782-1（known_limitation） | 维持 | #23817 正文确为"Fixes #20782"、已合入（2024-06-24），但它只加了 opt-in 的 -Option 参数，WG 决定默认仍保持严格（见已 resolved 的 PS-20782-2）；本记录描述的限制（默认拒绝 JSONC）修后依然存在，故不升 resolved |
| #21367 | PS-21367-2（workaround） | 维持 | #24677 正文确为"Fixes #21367"、已合入（2025-03-18），但 workaround 记录的 status 按先例（PS-20892-2：issue 已修复且带 Resolution-Fixed 标签，workaround 记录仍为 workaround_available）不随 issue 修复而改 resolved；且 -AdditionalChildPath 的用法在各版本依然有效 |

### C 类（27 条：resolved 记录未引 PR 且最后由 stale-bot 关闭）——全部维持

| issue | 记录 | 结论 | 依据（一句话） |
|---|---|---|---|
| #20777 | PS-20777-1 | 维持 | daxian-dbw（maintainer）确认根因是 WDAC Audit mode，且由其本人加上 Resolution-Fixed 标签（2024-03-13），bot 只是执行关闭 |
| #20817 | PS-20817-1 | 维持 | maintainer kilasuit 定性为 Resolution-External（文档问题）；about_Type_Conversion 帮助主题已创建（mklement0 2024-12-24 确认） |
| #20827 | PS-20827-1 | 维持 | 报告者亲口确认 workaround 有效（"Thank you very much for your help. function working fine."）；timeline 显示 Resolution-Fixed 曾由 kilasuit 加上、后由 iSazonov 换为 Resolution-Answered，终态为已回答 |
| #20892 | PS-20892-1 | 维持 | 报告者亲口报告"Seems to have been resolved in 7.4.3"，maintainer StevenBucher98 随后加上 Resolution-Fixed 标签 |
| #20949 | PS-20949-2 | 维持 | mklement0 亲自实测模式"evaluates virtually instantaneously"，maintainer StevenBucher98 致谢并建议转 dotnet，已建 dotnet/runtime#96340，Resolution-External 关闭 |
| #20961 | PS-20961-1 | 维持 | Resolution-Answered 标签；报告者确认"Thank you for the pointers!"，mklement0 与 SeeminglyScience 两名 contributor 一致解释 |
| #21013 | PS-21013-1 | 维持 | maintainer SteveL-MSFT 定为 #12168 的重复（timeline marked_as_duplicate），mklement0 给出 -LiteralPath 答案 |
| #21028 | PS-21028-1 | 维持 | Resolution-Answered 标签；MartinGC94 与 SeeminglyScience 两名 contributor 一致确认 -Property/-ExpandProperty 的行为解释 |
| #21087 | PS-21087-1 | 维持 | maintainer StevenBucher98 加上 Resolution-Fixed 标签；7.4.1 已于 2024-02-20 进入 Microsoft Update Catalog |
| #21088 | PS-21088-1 | 维持 | Resolution-Answered 标签；SeeminglyScience（contributor）解释 profile 系 dot-sourced 并给出 & { } / New-Module 解法 |
| #21102 | PS-21102-1 | 维持 | #10805 的重复；MartinGC94 以实测证明 `?` 为通配符、反引号转义有效 |
| #21149 | PS-21149-1 | 维持 | Resolution-Answered 标签；报告者亲口确认"Wau!!! Thank you very much! … Works fine!"（nohup 与 -WindowStyle Hidden 两种绕法均确认） |
| #21160 | PS-21160-1 | 维持 | #19961 的重复；maintainer SteveL-MSFT 亲口确认"The original problem doesn't repro for me" |
| #21197 | PS-21197-1 | 维持（最弱的一条，见第三节说明） | Resolution-Answered 标签；答案为真实存在的 PSReadLine 选项 Set-PSReadLineOption -HistorySearchCursorMovesToEnd；置信度已为 medium，反映无报告者确认 |
| #21232 | PS-21232-2 | 维持 | maintainer daxian-dbw（2025-11-10）以 SDK 7.4.12 / 7.5.4 实测"cannot reproduce"，属 maintainer 核实已修复 |
| #21292 | PS-21292-2 | 维持 | 报告者亲口确认"OK I think I fixed it - I was setting POWERSHELL_TELEMETRY_OPTOUT in profile, but it needs to be set BEFORE PowerShell starts"；另有 maintainer SteveL-MSFT 对变量作用的确认 |
| #21299 | PS-21299-1 | 维持 | Resolution-Answered 标签；jhoneill 以实例说明 switch 子句须用脚本块；置信度已为 medium，反映无 maintainer 确认 |
| #21339 | PS-21339-1 | 维持 | maintainer daxian-dbw 定为 #20769 的重复（timeline marked_as_duplicate），并解释 7+ 与 Windows PowerShell 注册表键不同及 UseWindowsPowerShellPolicySetting 回退机制 |
| #21357 | PS-21357-1 | 维持 | Resolution-External 标签；maintainer StevenBucher98 确认".NET issue was fixed, PowerShell will get those updates"并给出 servicing 版本 8.0.4 / 7.0.18 / 6.0.29 |
| #21440 | PS-21440-1 | 维持 | sdwheeler（用户确认的高权重文档作者）亲口确认"@JustinGrote this is fixed now" |
| #21510 | PS-21510-2 | 维持 | 本 issue 的定论是 Won't Fix（见 PS-21510-1 的 WG 决定）；本记录仅解释 -Raw/-ReadCount/-AsByteStream 的既有交互，属已回答的答案记录 |
| #21525 | PS-21525-1 | 维持 | Resolution-Answered 标签；报告者亲口确认"That's good enough for me" |
| #21525 | PS-21525-2 | 维持 | 同上（同一报告者确认的线程内补充说明，mklement0 的 ViEditVisually 限制清单） |
| #21548 | PS-21548-1 | 维持 | 根因在串内有 dpkg 报错实证（libicu72 缺失）；maintainer StevenBucher98 定为 #21385 的重复；记录引用的 #23197 经核实确为同主题 issue，其记录 PS-23197-1 证实 7.4.6 已加 libicu74 依赖 |
| #21553 | PS-21553-2 | 维持 | maintainer jborean93 解释 BaseName 为 ETS ScriptProperty 的机制；同 issue 的 by_design 决定见 PS-21553-1 |
| #21555 | PS-21555-2 | 维持 | mklement0 解释 -LiteralPath 仅关闭通配符解释；同 issue 的 breaking-change 决定见 PS-21555-1 |
| #21557 | PS-21557-1 | 维持 | maintainer jborean93 诊断默认会话配置为 5.1 的 Microsoft.PowerShell；Resolution-Answered 标签 |

## 三、维持的有代表性例子

1. **A 类噪音之最——跨仓库号（#21186 / #21284 / #21285 / #21453）**：`pr_merged_check.json` 只覆盖 PowerShell/PowerShell 本仓库，dotnet/runtime、PowerShell-Docker、MicrosoftDocs/PowerShell-Docs 的 PR 号在其上均为 404，但这不代表未合入。本组 4 个此类标记均由串内原话（mklement0、harryzcy、sdwheeler）或 maintainer 确认独立证实，全部维持。建议后续标记生成时对已知跨仓库引用（dotnet/runtime、PowerShell-Docker、MicrosoftDocs）先行豁免或标注。
2. **A 类噪音之二——"回归来源 PR"与"修复 PR"混淆（#20920 / #21073 / #21221 / #21319 / #21347）**：5 条记录引用的 PR 是引入行为/回归的 PR 而非修复 PR，记录文本均如实写为回归来源或有意改动，status 的证据另有他处（报告者确认、修复 PR 正文、合入时间点关闭）。标记生成只看"引用 PR 是否合入"会误伤此类记录。
3. **A 类噪音之三——"一未合入一已合入"（#21064 / #21492 / #21467）**：记录同时引用未合入的初版 PR 与已合入的再版/后续 PR，且记录文本已明确区分二者（如 #21064 的"PR #21068 was not merged; re-opened as PR #24600"），status 有已合入 PR 支撑。
4. **C 类的典型正确维持（#20892）**：bot 只是执行关闭动作，真正的修复证据在串内——报告者"Seems to have been resolved in 7.4.3"加 maintainer 随后补上的 Resolution-Fixed 标签，与 #19742 先例同构。
5. **B 类的两个"看似漏网实则正确"的维持**：#20782-1（严格默认值是 WG 有意保留的，opt-in PR 不消除该限制）与 #21367-2（workaround 记录不随 issue 修复改 resolved，见 PS-20892-2 先例）。B 标记不能只看"Fix #N 已合入"，必须核对该 PR 是否消除了本记录所描述的具体结论。
6. **最弱的维持——PS-21197-1**：单条 NONE 身份用户的答案、无报告者回复、bot 按 answered 关闭；维持的理由是答案本身为真实存在的 PSReadLine 选项、且有 Resolution-Answered 标签，置信度已为 medium 而非 high。降级为 known_limitation 在语义上是错的（不存在未修复的限制），且 status 枚举中没有更贴切的值，故维持；如协调员认为此类"无确认的单人答案"应另立口径，可在全组层面统一处理，本组不单独改动。

## 四、需协调员定夺的 case

无。

## 五、统计

| 项 | 数量 |
|---|---|
| 裁决 issue 数 | 44 |
| 裁决标记数 | 48（A 19、B 2、C 27） |
| 维持 | 47 |
| status 变更 | 0（resolved→known_limitation 0；known_limitation/workaround_available→resolved 0） |
| 措辞修正 | 1（PS-21367-1，detail 中 #2014 归因） |
| 需协调员定夺 | 0 |

补充说明：本组 48 个标记中，A 类 19 条里有 17 条的"未合入/搜不到"经核实为误报（12 条引用的 PR 实际已合入，5 条为跨仓库 PR 或 issue 号）；真正未合入的只有 2 条（#21068、#2014），且这两条记录的文本均已正确处理（#21064 另有已合入的 #24600；#21367 仅 detail 背景归因有误，已作措辞修正）。C 类 27 条全部有串内修复/回答证据，无一满足"串内完全无修复证据"的降级条件；B 类 2 条均经 PR 正文核对后判定不构成漏掉的 resolved。
