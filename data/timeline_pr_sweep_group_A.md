# Timeline / PR 复核 A 组报告

- 裁决范围：44 个 issue，50 个标记（A 16、B 10、C 24）
- 证据：`data/timeline_pr_review.json`、`data/issues_pr_refs_api.json`、`data/pr_merged_check.json`、`data/issues_timeline_api.json`、`data/knowledge_base.json`、`data/api_slices/slice_01..33.json`（分片原文为准绳）、`docs/DESIGN.md` 附录 C.3
- 改动清单文件：`data/timeline_pr_changes_group_A.json`（11 条记录）
- 结论口径：B 类标记（非 resolved 记录 + 已合入 Fix PR）经逐条核对 PR 正文与标题均与 issue 主题吻合的，全部改为 resolved；A 类标记多为噪音（被引 PR 实际已合入，或被引号是致因 PR 而非修复 PR）；C 类标记只在串内完全无修复证据时才降级，本组无一例满足降级条件。

## 一、改动清单

### 1. status 变更（10 条，均为 →resolved）

| 记录 | issue | 原 status | 依据 |
|---|---|---|---|
| PS-8106-2 | #8106 | workaround_available | PR #20451 正文 "Fixes #8106"，2023-12-19 合入；iSazonov 合入后 1 秒关 issue |
| PS-9552-2 | #9552 | known_limitation | PR #21115 正文 "Fixes #9552"，2024-12-27 合入；iSazonov 合入后 1 秒关 issue，Resolution-Fixed 标签已加 |
| PS-9552-3 | #9552 | workaround_available | 同上（PR #21115） |
| PS-14054-1 | #14054 | known_limitation | PR #25497 正文 "Fixes #24749. Closes #14054."，2025-05-13 合入；daxian-dbw 合入后 1 秒关 issue |
| PS-14054-3 | #14054 | known_limitation | 同上（PR #25497 替换了 Out-GridView 的 BinaryFormatter 用法） |
| PS-16306-2 | #16306 | workaround_available | PR #25211 正文 "Fixes #16306"，2025-03-25 合入；iSazonov 合入后 1 秒关 issue；detail 一并改写（见下） |
| PS-16886-1 | #16886 | workaround_available | PR #20420 正文 "Fixes #16886"，2024-05-07 合入；TravisEz13 合入后 2 秒关 issue |
| PS-20400-2 | #20400 | workaround_available | PR #20749 正文 "Fixing issue #20400"，2023-12-07 合入；7.4.1 backport PR #20866 于 2023-12-08 合入；Resolution-Fixed 标签 |
| PS-20747-2 | #20747 | workaround_available | PR #20997 正文 "Fixes #20747"，2024-03-14 合入；daxian-dbw 合入后 1 秒关 issue |
| PS-20768-2 | #20768 | workaround_available | PR #20913 正文 "Fix #20768"，2023-12-13 合入；作者即 maintainer daxian-dbw，合入后 2 秒关 issue |

以上 10 条置信度均未动：status 翻转的证据（已合入 PR）不改变各记录原有 confidence_reason 所描述的知识依据（如 PS-9552-2 的 medium 仍指该限制报告本身无 maintainer 确认；PS-16886-1 的 medium 仍指 workaround 未经 maintainer 验证）。

### 2. 措辞修正（2 条，其中 1 条与 status 变更同条）

- **PS-8106-1（纯措辞修正，status 不变）**：detail 原文 "Status is resolved only because the issue carries the In-PR label and was closed 2023-12-19; no merged PR is referenced in the thread." 与事实不符——PR #20451 已于 2023-12-19 合入且正文写明 "Fixes #8106"。改写为说明该 PR 已实施此功能（见改动清单 JSON 中的完整新 detail）。
- **PS-16306-2（随 status 变更改写 detail）**：detail 原文 "Until `Escape()` is fixed, …" 已过时，改写为：该加倍反引号做法适用于修复前版本；PR #25211 已于 2025-03-25 修复 `Escape()`，此后 `[WildcardPattern]::Escape('abc`def')` 产生 `abc``def`，可正确匹配。

## 二、全部标记裁决一览（50 条）

### A 类（16 条）：resolved 记录引用的 PR 未合入（或搜索不到）

| issue | 记录 | 结论 | 依据一句话 |
|---|---|---|---|
| #5421 | PS-5421-1 | 维持 | A 标记噪音：PR #20866 实际已于 2023-12-08 合入；且报告者 mklement0 已在 v7.4.2 用原复现步骤验证修复 |
| #15456 | PS-15456-1 | 维持 | A 标记噪音：所引三 PR 全部已合入（#15452 2021-05-26、#15677 2021-06-25、#15839 2021-07-29）；xtqqczze 确认完成，iSazonov 关 issue |
| #15524 | PS-15524-1 | 维持 | A 标记噪音：PR #18735 已于 2023-01-25 合入；Resolution-Fixed 标签 + WG 复核确认 7.4 不复现 |
| #17542 | PS-17542-1 | 维持 | A 标记噪音：PR #19489 已于 2023-05-22 合入；kilasuit 在 7.4.0-preview4/最新 daily 验证无报错 |
| #19528 | PS-19528-1 | 维持 | A 标记噪音：PR #25725《Automate Store Publishing》已于 2025-09-30 合入；kilasuit 点名该 PR 并亲自关 issue，Resolution-Fixed 标签 |
| #20222 | PS-20222-1 | 维持 | A 标记噪音：PR #19471 已于 2023-04-13 合入；daxian-dbw 亲口定性为 Add-Type 竞态并点名该 PR，亲自关 issue，Resolution-Fixed 标签 |
| #20378 | PS-20378-1 | 维持 | A 标记噪音：PR #20420 已于 2024-05-07 合入；kilasuit 点名 "This should be fixed by #20420"，Resolution-Fixed 标签 |
| #20648 | PS-20648-1 | 维持 | A 标记噪音：PR #24194 已于 2025-02-27 合入；报告者 matteocoder 2026-05-09 确认 "Yes, it works now" 并亲自关 issue |
| #20648 | PS-20648-2 | 维持 | 同上（同一 PR #24194 与同一报告者确认） |
| #20693 | PS-20693-1 | 维持 | A 标记噪音：PR #20758 已于 2023-11-27 合入；记录措辞本就只是 "hoped to be fixed by #20758"，无错误归因 |
| #20706 | PS-20706-1 | 维持 | 见下节代表性例子：#24568 确未合入，但修复来自 #26565（kilasuit 确认并关 issue）+ Resolution-Fixed 标签；detail 只说 jborean93 开了 #24568，未称其已合入 |
| #20711 | PS-20711-1 | 维持 | A 标记误读：#20608 是致因 PR（2023-10-31 已合入，引入回归），修复 PR 是 #20745（正文 "Fixes #20711"，2023-11-30 合入，iSazonov 合入当秒关 issue） |
| #20716 | PS-20716-1 | 维持 | A 标记噪音：PR #20866 已于 2023-12-08 合入；本 issue 为 #5421 的重复，Resolution-Fixed 标签 |
| #20731 | PS-20731-1 | 维持 | A 标记误读：#19715 是致因 PR（2023-06-21 已合入），修复 PR 是 #20734（正文 "fixes #20731"，2024-01-11 合入，iSazonov 合入当秒关 issue） |
| #20740 | PS-20740-1 | 维持 | A 标记误读：#18356 是致因 PR（2022-11-07 已合入），修复 PR 是 #21361（正文 "Fix #20740, Fix #21319"，2024-03-21 合入，daxian-dbw 合入当秒关 issue） |
| #20750 | PS-20750-1 | 维持 | A 标记误读：#19489 是有意改动（2023-05-22 已合入），修复 PR 是 #21529（2024-04-24 合入，daxian-dbw 合入当秒关 issue）；报告者同日感谢 SteveL-MSFT 的修复 |

### B 类（10 条）：非 resolved 记录 + 已合入 Fix PR

10 条全部改为 resolved，见第一节 status 变更表（#8106、#9552×2、#14054×2、#16306、#16886、#20400、#20747、#20768）。每条均核对过 PR 正文的 Fix/Closes #N 字样、PR 标题与 issue 主题的吻合度、以及合入后关闭 issue 的时间关系，无一例仅凭 "Fix #N" 字样翻转。

### C 类（24 条）：resolved 记录未引 PR 且最后关闭为 stale-bot

| issue | 记录 | 结论 | 依据一句话 |
|---|---|---|---|
| #3173 | PS-3173-1 | 维持 | 报告者 Jaykul 自行找到并验证了解决组合，maintainer iSazonov 称 "Great gem!"；answer 记录，串内有修复证据 |
| #13515 | PS-13515-2 | 维持 | gregsdennis（JsonSchema.Net 作者）演示新实现对报告用例正确判定 invalid；detail 已如实注明无报告者复测、无 maintainer 确认 |
| #14605 | PS-14605-1 | 维持 | 用户 hanshardmeier 报告 7.3.0 已修复并附截图、建议关闭；属报告者/用户确认已修复 |
| #16696 | PS-16696-1 | 维持 | Resolution-Fixed 标签；sdwheeler 改 aka.ms 目标跳过坏重定向，报告者 kimsey0 确认 "Yep. Fixed for me." |
| #16696 | PS-16696-2 | 维持 | 同上（Resolution-Fixed 标签 + iSazonov 指明正确目标链接） |
| #16880 | PS-16880-1 | 维持 | CarloToso 在 7.2.7 测试通过，报告者 2023-11-15 确认不再出现 |
| #16992 | PS-16992-1 | 维持 | Resolution-Fixed 标签；rhubarb-geek-nz 报告 7.4.3 已发布 win-arm64 MSI 并附链接 |
| #18482 | PS-18482-1 | 维持 | Resolution-Fixed 标签；报告者 SeeminglyScience 2025-03-24 称帮助文档已更新、"marking as resolved" |
| #18708 | PS-18708-1 | 维持 | maintainer daxian-dbw 2025-05-13 确认 AppX 模块已修复（7.4+ 最新 Windows 升级）；Resolution-External |
| #19711 | PS-19711-1 | 维持 | 报告者确认 "It worked once I unchecked…"（取消临时控制台设置后生效）；answer 记录 |
| #19742 | PS-19742-1 | 维持 | 见下节代表性例子 |
| #19888 | PS-19888-1 | 维持 | Cmdlet WG 决定（TobiasPSP 转述）本身即为该 design_decision 记录的解决证据；detail 未声称已实现 |
| #20158 | PS-20158-1 | 维持 | Cmdlet WG 决定（TobiasPSP 转述）本身即为该 design_decision 记录的解决证据；detail 已注明未说明是否实现 |
| #20169 | PS-20169-1 | 维持 | maintainer TravisEz13 在 Win11 22H2 验证锁定行为正确，定性为测试问题 |
| #20199 | PS-20199-1 | 维持 | Resolution-Answered 标签；报告者确认 wWinMain + /SUBSYSTEM:WINDOWS 的 MSBuild 示例在 PowerShell 下工作 |
| #20199 | PS-20199-2 | 维持 | 同上（Resolution-Answered 标签；LightAndLight 的发现经报告者确认） |
| #20382 | PS-20382-1 | 维持 | 报告者确认 "it's perfect now"（mklement0 解释 -Command 与 -File 之别后） |
| #20418 | PS-20418-1 | 维持 | Cmdlet WG 决定（SteveL-MSFT 转述：同意加 -AsLiteral、否决 -Raw）本身即为该 design_decision 记录的解决证据；PR #21007 仍 open 的事实不改变 WG 已决定的结论 |
| #20474 | PS-20474-1 | 维持 | Resolution-Fixed 标签；Committee 决定（SteveL-MSFT 转述） |
| #20474 | PS-20474-2 | 维持 | Resolution-Fixed 标签；kilasuit 2026-06-23 确认已随 #27095 修复 |
| #20721 | PS-20721-1 | 维持 | maintainer daxian-dbw 确认根因分析；Resolution-Answered + Resolution-External 标签；报告者确认 workaround 有效 |
| #20748 | PS-20748-1 | 维持 | Resolution-Duplicate 标签；mklement0 指向 #19903 |
| #20762 | PS-20762-1 | 维持 | Resolution-Duplicate 标签；maintainer StevenBucher98 明确 "Duplicate #19889" |
| #20766 | PS-20766-1 | 维持 | Resolution-Answered 标签；237dmitry 以截图证明是终端/Cascadia Code 连字效果，非 pwsh 渲染 |

## 三、维持的有代表性例子

- **#19742（PS-19742-1，C 类）**：stale-bot 只是做了最后的关闭动作。status 的支撑是 Resolution-Fixed 标签 + maintainer kilasuit 两次确认（2025-09-19 "This has been fixed for the 7.6.0-preview.4 release"、2026-06-23 "This was resolved for 7.6.0 which removed the ThreadJob module"）。搜索到的 PR #19744（"fixes #19742"）确实未合入，但它不是修复的依据——先前 PR 横扫已去掉记录中错误的 #25352 归因，修复本身不依赖该 PR。维持 resolved。
- **#20706（PS-20706-1，A 类）**：这是 A 类噪音的典型——记录引用的 PR #24568 确实未合入（pr_merged_check：closed、merged=false），但这不推翻 resolved：真正的修复来自 #26565，ChrisTX 报告 "fixed on master by #26565（in 7.7.0-preview.1 and later）"，maintainer kilasuit 明确表示 "we can close this issue out as it now having been fixed" 并于 2026-11-03 亲自关闭 issue，另有 Resolution-Fixed 标签。且 PS-20706-1 的 detail 只说 jborean93 "opened PR #24568 to fix the problem"，并未声称其已合入，无措辞错误。维持 resolved。
- **#20711 / #20731 / #20740（A 类误读型）**：三条的被引 PR 号都是致因 PR 而非修复 PR（#20608、#19715、#18356 均已合入、均引入了回归），真正的修复 PR 分别是 #20745、#20734、#21361，均已合入且正文写明 Fix #N、关闭者都在合入当秒关闭 issue。A 标记只看"被引 PR 是否合入"会误伤此类记录。
- **#5421 / #15524 / #17542 / #20222 / #20378 / #20648（A 类噪音型）**：被引 PR 实际均已合入（#20866、#18735、#19489、#19471、#20420、#24194），以 pr_merged_check.json 为准即可排除；其中 #20648 还有报告者亲口确认 "Yes, it works now"。
- **#19888-1 / #20158-1 / #20418-1（C 类 design_decision 型）**：三条 design_decision 记录的 resolved 依据是 WG/Committee 在串内的决定本身，而非已合入 PR；其 detail 均未声称功能已实现（#20158-1 明确写 "The thread does not state whether it was implemented"）。按 C 类规则"只在串内完全无修复证据时才降级"，WG 决定即为串内证据，维持。口径问题见第四节。

## 四、需协调员定夺

无未决 case。

提请协调员注意的口径问题（非未决，仅供复核时定夺是否调整规则）：#19888-1、#20158-1、#20418-1 三条 design_decision 记录的 resolved 目前依据 WG 决定而非已合入 PR；若协调员要求 design_decision 记录也执行 C.3 的 PR 分档线（已合入 PR / 报告者确认 / Resolution-Fixed 标签 / maintainer 点名已审 PR），则三条应改为 known_limitation。本组按"WG 决定本身即为 design_decision 的解决证据"维持，未改动。

## 五、统计

- 裁决 issue 数：44
- 裁决标记数：50（A 16、B 10、C 24）
- 维持：40 条标记（A 16 条全维持；C 24 条全维持；B 0 条维持）
- status 变更：10 条（全部为 known_limitation/workaround_available → resolved；无 resolved → known_limitation）
- 措辞修正：2 条（PS-8106-1 纯措辞修正；PS-16306-2 的 detail 改写随其 status 变更同条，不另计）
- 改动记录总数（去重）：11 条
- 需协调员定夺：0
