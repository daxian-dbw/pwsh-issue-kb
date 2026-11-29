# PR 状态核查裁决报告 — C 组（2026-11-27）

裁决员：C 组。依据：docs/DESIGN.md 附录 C.3（resolved 分档线：resolved 须有已合入 PR、报告者确认、Resolution-Fixed 标签、maintainer 点名已审 PR 任一证据；引用到的 PR 可顺着核对事实性状态，不得把另一串的结论搬进来）。
核对数据：data/pr_status_check.json（主审 GitHub API 核对，2026-11-27）；每条均另读了记录原文与 data/api_slices/slice_NN.json 讨论串原文（batch 号 = slice 号）。

**结论：8 条中改 1 条（PS-24257-1），不改 7 条。** 只改了 data/knowledge_full_batch_17.json；其余 5 个 batch 文件（16、18、20、21、23）未动。改前 6 个文件已备份至 /tmp/pr_sweep_before_{16,17,18,20,21,23}.json。未合并知识库、未重建 MVP、未上传。diff 验证：batch_17 仅 PS-24257-1 的 status 与 confidence_reason 两字段变化，记录数 64 条不变；其余 5 个文件与备份逐字节一致。

## 逐条裁决

### 改 — 1 条

| 记录 | 改动 |
|---|---|
| **PS-24257-1**（#24257，batch_17，type answer） | `resolved` → `known_limitation`；confidence_reason 追加"引用的 PR #20041 经核对未合入（open，未合入，核对日期 2026-11-27），串内亦无其他已修复证据。" |

依据：记录的 resolved 完全依赖 PR #20041——summary 写"$IsFreeBSD automatic variable was added in PR #20041"，confidence_reason 亦以此为据；串内 iSazonov 原话只是"Will be in #20041"（将来时）。API 核对 #20041 为 open、未合入（"Add platform support for FreeBSD"）。串内无 Resolution-Fixed 标签（labels 为空）、无报告者确认、无其他已修复证据。按 C.3"PR 已开但无合入确认 → known_limitation"，改。另注：记录 summary 用过去时"was added"表述与 PR 未合入的事实不符，但按本次任务口径只改 status 与 confidence_reason，未动 summary——主审如认为措辞需同步修正，可另行处理。

### 不改 — 7 条

**1. PS-24044-1**（#24044，batch_16，root_cause，resolved）— 不改。被 flag 的 microsoft/winget-command-not-found#9 不是 PR（是该仓库已关闭的同名 issue，标题"`Microsoft.WinGet.Client.Engine` throws `Failedtocreateinstance`"），但 resolved 并不依赖它"是 PR"：依据是 maintainer daxian-dbw（MEMBER）在串内明确说"It looks the issue was already fixed in the winget-command-not-found repo via …/issues/9"，加 Resolution-External 标签。#9 只是 maintainer 引用的上游 issue 链接，从来不是"修掉本 issue 的 PR"，PR 合入测试不适用。

**2. PS-24054-1**（#24054，batch_16，answer，resolved）— 不改。被 flag 的 PowerShell/PSScriptAnalyzer#2014 不是 PR（是 open 的规则请求 issue，"Rule request: PossibleArgumentWithOperatorConfusion"），且只是报告者 iRon7 在接受解释后另开的跟进请求，从来不是修复证据。resolved 的依据是 Resolution-Answered 标签 + 报告者明确致谢接受 mklement0 的解释，与 #2014 无关。

**3. PS-24485-1**（#24485，batch_18，answer，resolved）— 不改。resolved 有独立依据：Resolution-Answered + Resolution-Fixed 双标签，maintainer kilasuit 确认"7.4.6 is available"（winget 发布延迟已过）。#186064 只是 kkamegawa 补充的 arm64 清单细节（"7.4.6 for Arm64 is merged …/pull/186064"），不是 resolved 的唯一依据。另注：核对表查的是 PowerShell/PowerShell#186064（不存在，404），实际引用是 microsoft/winget-pkgs#186064——核对表 repo 抓错了。我另行抓取该 PR 页面核实：标题确为"Add platform: Microsoft.PowerShell version 7.4.6.0 Arm64 by kkamegawa"，但抓取文本只含 PR 描述、未显示合入状态，无法确认 merged 与否；不影响本条"不改"的裁决（见上），留给主审用 API 复核 arm64 细节。

**4. PS-24526-1**（#24526，batch_18，root_cause，resolved）— 不改。与 24044 同模式：被 flag 的 microsoft/winget-command-not-found#12 不是 PR（是该仓库已关闭的同名 issue），但 resolved 的依据是 SeeminglyScience（CONTRIBUTOR，高权重）在串内明确说"A fix was released, you'll need to update the module to receive it"，加 Resolution-External 标签。#12 只是上游 issue 链接，不是"修掉本 issue 的 PR"。

**5. PS-24749-1**（#24749，batch_20，root_cause，resolved）— 不改。真正的修复证据是 #25497，API 核对已合入（2025-05-13，与本 issue 关闭同日），标题"Fix Out-GridView by replacing use of obsolete BinaryFormatter with custom implementation"与本串根因（.NET 移除 BinaryFormatter 导致 Out-GridView 损坏）完全对应，且 mklement0 在串内确认"fix (#25497) has been merged"。被 flag 的 #14054 只是 iSazonov 早期指的"可能的修复方向"（BinaryFormatter 废弃策略 issue 的一条评论），不是修复证据。

**6. PS-25068-1**（#25068，batch_21，root_cause，resolved）— 不改。修复证据是 microsoft/winget-pkgs#232947，API 核对已合入（2025-02-25），标题"PowerShell 7.5.0.0: Remove .zip installers added that are causing breaking change"与本串问题直接对应，maintainer daxian-dbw 在串内确认"the fix was merged"，且有 Resolution-Fixed 标签。#231998 是导致问题的 PR（原因），不是修复证据，其合入状态与裁决无关；核对表里 PowerShell/PowerShell#231998 / #232947 不存在是正则误抓 repo 所致（实际链接均在 microsoft/winget-pkgs 下）。

**7. PS-25362-1**（#25362，batch_23，root_cause，resolved）— 不改。被 flag 的 #25421（closed、未合入，"Update metadata.json to reflect latest"）不是修复证据：记录原文已写明修复路径是 #25438（maintainer kilasuit："This will be fixed by #25438"）。#25438 不在核对表内，我另行抓取 PR 页面核实：**已合入**——jshigetomi 于 2025-04-28 合入 master（commit 7ef4249），PR 摘要"Fixes: #25362"，将 PreviewReleaseTag 由 v7.6.0-preview.3 更新为 v7.6.0-preview.4，正是本串所缺的修复。resolved 成立。#25421 是被 #25438 取代的社区 PR，与裁决无关。

## 值得主审看的 2 条（不改之中）

**1. PS-25362-1——核对表漏掉了真正的修复 PR。** 本条差点被误判：被 flag 的 #25421 确实未合入，但记录依赖的是 #25438，而 #25438 根本不在 pr_status_check.json 的 121 个 PR 里（candidates 里也没有）。我用页面抓取补核才确认 #25438 已合入（Fixes: #25362，2025-04-28 合入）。建议主审检查核对表的提取逻辑：它似乎只抓了记录 detail 里显式出现的 PR 号，漏掉了只在 confidence_reason / 串内评论里出现的 #25438 这类"第二引用"。同类漏检可能存在于其他组（凡记录称"fix will come via #X"而 X 未进表者）。

**2. PS-24485-1——核对表查错了仓库。** 记录引用的 #186064 是 microsoft/winget-pkgs 的 PR，但核对表查的是 PowerShell/PowerShell#186064（404、不存在），于是被标成"不存在"。实际的 winget-pkgs#186064 存在（kkamegawa 的 arm64 清单 PR），我抓取页面只能确认标题、未看到合入状态。本条裁决不受影响（resolved 另有 Resolution-Fixed 标签 + maintainer 确认），但说明核对表的跨仓库引用存在系统性 repo 误抓——PS-25068-1 的 #231998/#232947 同样如此（PowerShell 仓库下 404，实际在 winget-pkgs 下，其中 #232947 已核实合入）。建议主审对所有跨仓库大数字引用复核 repo 归属后再定性。
