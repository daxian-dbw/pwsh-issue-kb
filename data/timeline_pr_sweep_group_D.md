# Timeline / PR 复核裁决报告 — D 组（2026-11-27）

裁决员：D 组。范围：44 个 issue、45 条标记（A 20 条、B 5 条、C 20 条）。
依据：`docs/DESIGN.md` 附录 C.3（resolved 分档线：已合入 PR、报告者确认已修复、`Resolution-Fixed` 标签、maintainer 点名已审 PR，任一即可；引用到的 PR 只核对事实性状态）；`data/timeline_pr_review.json`、`data/pr_merged_check.json`、`data/issues_pr_refs_api.json`（搜索 API 原始结果，含 PR 完整 body）、`data/issues_timeline_api.json`、`data/knowledge_base.json`；每条均另读了 `data/api_slices/slice_*.json` 的讨论串原文。
未修改 `knowledge_base.json` 或任何 batch 文件；改动只以清单形式写入 `data/timeline_pr_changes_group_D.json`。

**结论：45 条标记中，维持 42 条，status 变更 2 条，措辞修正 0 条，需协调员定夺 1 条。**

## 改动清单

### status 变更 — 2 条

| 记录 | 改动 | 依据 |
|---|---|---|
| **PS-27346-1**（#27346，root_cause，resolved → known_limitation；置信度 medium 不变） | status 改为 `known_limitation`；confidence_reason 追加复核说明 | 唯一引用的 PR #26565 是**导致回归**的 PR（2025-12-12 已合入），而非修复 PR；记录 detail 自己写明“no fixing PR named in-thread”；issue 只有 `Issue-Bug` 标签、无 `Resolution-Fixed` 标签；报告者 jshigetomi 关闭 issue 时未留任何说明评论；搜索 API 对 #27346 返回 0 个引用 PR。串内只有一个修复方向（“always add psHomeModulePath”），按 C.3“只有修复方向 → known_limitation”。summary/detail 原文无虚假修复表述，不动。 |
| **PS-27969-1**（#27969，root_cause，known_limitation → resolved；置信度 high 不变） | status 改为 `resolved`；detail 末句改写（去掉“串内无修复 PR、fix 状态存疑”的过时 caveat，补入 #28141）；confidence_reason 改写（补入 #28141） | B 标记属实：搜索 API 找到的 PR #28141 正文写明 `Fix #27969`，标题“Treat `StringCollection` as a list collection with the `String` element type”与本 issue 主题完全吻合，已于 2026-10-09T16:37:49Z 合入；maintainer daxian-dbw 在合入后 1 秒（16:37:50Z）关闭本 issue；issue 另带 `Resolution-Fixed` 标签。另注：报告者自己的 PR #27970（body 也写 fixes #27969）未合入，真正修掉本 issue 的是 #28141。 |

### 措辞修正 — 0 条

无。两处曾考虑的措辞点均未达到修正标准，见“值得主审看”第 2、3 条。

## 维持的有代表性例子

### 四个先例 issue（按任务要求维持）

- **#26277 PS-26277-1（root_cause，resolved）— 维持。** A 标记所指的 #26286（Copilot 提交）确实未合入，但搜索 API 找到的 #26291 正文写明 `Fix #26277`，已于 2025-10-23 合入，backport #26487 于 2025-12-05 合入；daxian-dbw 在合入同一秒关闭本 issue。confidence_reason 已载明该更正。
- **#26458 PS-26458-1（root_cause，resolved）— 维持。** A 标记为误报：#26457 “Respect -Shuffle:$false in Get-Random”已于 2025-11-17 合入（pr_merged_check.json）；另有 #26460（同题，Get-SecureRandom）同日合入。confidence_reason 已载明 #26457 的合入事实。
- **#26665 PS-26665-1（root_cause，resolved）— 维持；PS-26665-2（troubleshooting，known_limitation）— 维持。** #26669 “Fix the CLR internal error and null ref exception when running `show-command` with PowerShell API”已于 2026-01-12 合入，daxian-dbw 在合入后 1 秒关闭本 issue。PS-26665-2 不改回 resolved：#26669 修的是崩溃（null ref / CLR 内部错误），不改变该记录的结论——用 SDK 须配 WindowsDesktop SDK、且 GraphicalHost 程序集不在 SDK 包内——该限制仍然成立。
- **#26713 PS-26713-1（root_cause，resolved）— 维持。** A 标记为误报：#25571 已于 2026-01-21 合入；搜索另找到 #27074（2026-03-20 合入）关闭本 issue。且本记录属 maintainer 亲手修复并获报告者确认的先例：daxian-dbw 2026-01-26 手动把 LTS build info 更新到 7.4.13，报告者 romanofski 次日确认。

### A 标记误报为主（被 flag 的 PR 实际已合入，共 11 条）

#25439-2（#25177，2025-03-17 合入，daxian-dbw 点名，另有 Resolution-Fixed 标签）、#25624-1（#25346，2025-04-12 合入，jborean93 点名；#25112 为回归来源，同样已合入）、#25744-1（#25186，2025-05-12 合入）、#25752-1（#25497，2025-05-13 合入）、#26497-1（#25866，2025-09-10 合入，logiclrd 点名，daxian-dbw 承诺 backport 并以 duplicate 关闭）、#26579-1（#24591，2025-06-03 合入，jborean93 点名，Resolution-Fixed 标签）、#26784-1（#26785，2026-02-18 合入，issue 在合入后 2 秒关闭，Resolution-Fixed 标签；#21387 是此前相关修复，同样已合入）、#27906-1（#27919，2026-09-01 合入，kilasuit 点名）、#27995-1（#27919 已合入；且本记录 resolved 的依据是报告者本人确认“resolved now”，#27919 只是引用的既往同类案例）、#28249-1（#26692，2026-01-21 合入，jborean93 点名，Resolution-Fixed 标签）、#25362-1（被 flag 的 #25421 确未合入，但真正修复是 #25438，body “Fixes: #25362”，2025-04-28 合入；记录原文已写明该路径，同 C 组结论）。

### A 标记查错仓库（核对表 404 实为跨仓库引用，共 5 条）

#26061-3（#251326 是 Homebrew/homebrew-cask 的 PR；resolved 依据是 sdwheeler 关闭时的确认“社区已提供新 Homebrew formula”，与该号无关）、#27559-1（#13646 是 warpdotdev/warp 的 PR；resolved 依据是报告者确认 Warp 才是问题方 + Resolution-External 标签，同 A 组 PS-20797-1“问题定位在外部即 resolved”的口径）、#27630-1（#389045 是 microsoft/winget-pkgs 的 manifest PR；redwyre 2026-06-26 实测确认 winget 已列出 7.6.3.0，Resolution-Answered 标签）、#27907-1 与 #27982-1（#113/#115 是 PowerShell-Native 仓库的 PR；daxian-dbw 称 #115 应解决本 issue 并亲自以 Resolution-Fixed 关闭）。此为 pr_merged_check.json 的系统性问题（同号跨仓库误查，A/B/C 组均已指出），详见“值得主审看”第 1 条。

### C 标记维持（报告者或 maintainer 的修复确认在串内，共 19 条）

#25353-1（报告者“-LiteralPath works :-)”+ Resolution-Answered）、#25446-1（jshigetomi “Fixing now”→“Should be up now”+ Resolution-Fixed）、#25447-1（jshigetomi “Fixed. Thanks for catching this.”+ Resolution-Fixed）、#25457-1（报告者确认 7.5.1.0 已上架 winget + Resolution-Fixed）、#25535-1（报告者确认 7.4.10 已公开发布、问题解决 + Resolution-Answered）、#25543-1（iSazonov “It is fixed in PowerShell 7”+ Resolution-External）、#25591-1（StevenBucher98 确认已缓解，7.4.10 不再升级到 7.5.1 + Resolution-Fixed）、#25711-1（StevenBucher98 与 kilasuit 确认 7.5.2 已通过 Windows Update 推送 + Resolution-Fixed）、#25727-1（kilasuit 确认 apt feed 已补发 7.5.2，多名用户确认包已上架 + Resolution-Fixed）、#25751-1（负责人 Jaykul 2025-09-21 回报已重建 matterbridge、Slack 桥恢复 + Resolution-Answered）、#25775-1（SeeminglyScience 指出系 winget-command-not-found 外部组件问题、更新模块可解 + Resolution-External；同 C 组 PS-24044-1/PS-24526-1“上游已修复 + 更新模块”的口径）、#25791-1（mklement0 明确“this issue is resolved now”+ Resolution-Answered）、#25825-1（报告者自查定位到 `[console]::BufferHeight=9001`，daxian-dbw 解释根因与正确做法 + Resolution-Answered）、#25856-1（报告者“its resolved now”+ iSazonov 指出系统未完全打补丁）、#26261-1（anamnavi 确认 7.5.4.0 已合入 winget + Resolution-External）、#26577-1（daxian-dbw 确认修复在 PSReadLine 2.4.5、将随 7.6.0 附带 + Resolution-Answered）、#26674-1（mklement0 确认 typo 在 PowerShell 7 已修复 + Resolution-Answered）、#27066-1（daxian-dbw 亲手删掉 hashes.sha256 两个过期条目 + Resolution-Fixed）、#28220-1（daxian-dbw 确认 v7.6.8 已修复，报告者确认 snap 构建成功并发布 + Resolution-Fixed）。

### B 标记拒绝反向升级（共 3 条）

- **#26049 PS-26049-2（known_limitation）— 维持。** #26054（2025-09-16 合入）修的是 metadata.json 的内容（PS-26049-1 已 resolved），不改变本记录的结论“无自动化、靠手动更新”；该记录的 known_limitation 恰由 #26054 这一手动更新所证实。kilasuit 2025-09-20 原话：“not that I know of atm”。
- **#27969 PS-27969-2（workaround，workaround_available）— 维持。** 绕法记录：`[string[]]` 绕法本身仍有效，修复不改变绕法的可用性；bug 的解决由 PS-27969-1 的 status 承载（本次已改为 resolved）。
- **#27994 PS-27994-2（workaround，workaround_available）— 维持。** 同理：降级到 7.6.5、改 CurrentUICulture、删本地化 DLL 等绕法在 7.6.6 上仍有效；bug 的解决由已 resolved 的 PS-27994-1 承载（修复 PR #28020 正文 `Fix #27994`，2026-09-17 合入；backport #28097 于 2026-09-24 合入）。

## 需协调员定夺的 case

### PS-25615-2（#25615，troubleshooting，resolved）

- **记录内容**：双引号字符串内 `W=($bounds.Width)` 会把 `$bounds` 整体展开、把 `.Width` 当字面量；应写 `W=$($bounds.Width)`。来源为 mklement0（CONTRIBUTOR，高权重）2025-05-29 的评论。
- **维持的理由**：该语法纠正本身正确、无人反驳，出自高权重 contributor；issue 以 Resolution-External 关闭，主结论（屏幕尺寸系缩放/.NET API 所致、非 PowerShell 问题）由 sibling 记录 PS-25615-1（by_design）承载，本记录只是其中的排错要点。
- **降级的理由**：四项 C.3 resolved 证据（已合入 PR、报告者确认已修复、Resolution-Fixed 标签、maintainer 点名已审 PR）**全部缺席**；报告者收到该提示后未确认、未采纳，继续追问缩放问题，随后 mklement0 把问题指向 dotnet/winforms 仓库；按 C 标记规则“串内完全无修复证据时才降级”，本条符合字面降级条件。
- **难点**：降级目标只能是 `known_limitation`，但把一条正确的语法纠正标为“已知限制”会歪曲记录含义——它既不是限制，也不是未修复的 bug，而是未被验证的排错提示。维持与降级各有代价，请协调员定夺：维持 / 改为 known_limitation / 另定口径（如 troubleshooting 记录的 resolved 是否只要求“要点已解答”）。

## 逐条裁决表

| issue | 标记 | 记录 | 结论 | 依据一句话 |
|---|---|---|---|---|
| 25353 | C | PS-25353-1 | 维持 | 报告者亲口确认“-LiteralPath works :-)”；Resolution-Answered 标签 |
| 25362 | A | PS-25362-1 | 维持 | #25421 确未合入，但真正修复 #25438（Fixes: #25362）2025-04-28 已合入，记录原文已写明 |
| 25439 | A | PS-25439-2 | 维持 | #25177 已合入（2025-03-17），daxian-dbw 点名；Resolution-Fixed 标签 |
| 25446 | C | PS-25446-1 | 维持 | jshigetomi “Fixing now”→“Should be up now”；Resolution-Fixed 标签 |
| 25447 | C | PS-25447-1 | 维持 | jshigetomi “Fixed. Thanks for catching this.”；Resolution-Fixed 标签 |
| 25457 | C | PS-25457-1 | 维持 | 报告者确认 7.5.1.0 已上架 winget；Resolution-Fixed 标签 |
| 25535 | C | PS-25535-1 | 维持 | 报告者确认 7.4.10 已公开发布、问题解决；Resolution-Answered 标签 |
| 25543 | C | PS-25543-1 | 维持 | iSazonov “It is fixed in PowerShell 7”；Resolution-External 标签 |
| 25591 | C | PS-25591-1 | 维持 | StevenBucher98 确认已缓解（7.4.10 不再升级到 7.5.1）；Resolution-Fixed 标签 |
| 25615 | C | PS-25615-2 | **需定夺** | 见定夺节：语法纠正正确但从未被确认，四项 resolved 证据全缺 |
| 25624 | A | PS-25624-1 | 维持 | #25346（修复 PR）2025-04-12 已合入，jborean93 点名 |
| 25711 | C | PS-25711-1 | 维持 | 两位 maintainer 确认 7.5.2 已通过 Windows Update 推送；Resolution-Fixed 标签 |
| 25727 | C | PS-25727-1 | 维持 | kilasuit 确认 apt feed 已补发 7.5.2，多名用户确认；Resolution-Fixed 标签 |
| 25744 | A | PS-25744-1 | 维持 | #25186 已合入（2025-05-12），mklement0 点名 |
| 25751 | C | PS-25751-1 | 维持 | 负责人 Jaykul 2025-09-21 回报已重建 matterbridge、Slack 桥恢复 |
| 25752 | A | PS-25752-1 | 维持 | #25497 已合入（2025-05-13），SeeminglyScience 点名 |
| 25775 | C | PS-25775-1 | 维持 | SeeminglyScience 指明系 winget 外部组件问题、更新模块可解；Resolution-External 标签 |
| 25791 | C | PS-25791-1 | 维持 | mklement0 明确“this issue is resolved now”；Resolution-Answered 标签 |
| 25825 | C | PS-25825-1 | 维持 | 报告者自查定位到 BufferHeight=9001，daxian-dbw 解释根因；Resolution-Answered 标签 |
| 25856 | C | PS-25856-1 | 维持 | 报告者“its resolved now”；iSazonov 指出系统未完全打补丁 |
| 26049 | B | PS-26049-2 | 维持 | #26054 修的是文件内容，不改变“无自动化、靠手动更新”的结论 |
| 26061 | A | PS-26061-3 | 维持 | #251326 是 homebrew-cask 的 PR（核对表查错仓库）；resolved 依据是 sdwheeler 关闭时的确认 |
| 26261 | C | PS-26261-1 | 维持 | anamnavi 确认 7.5.4.0 已合入 winget；Resolution-External 标签 |
| 26277 | A | PS-26277-1 | 维持（先例） | #26291（Fix #26277）2025-10-23 已合入，backport #26487 2025-12-05 合入 |
| 26458 | A | PS-26458-1 | 维持（先例） | #26457 已合入（2025-11-17） |
| 26497 | A | PS-26497-1 | 维持 | #25866 已合入（2025-09-10），daxian-dbw 承诺 backport 并以 duplicate 关闭 |
| 26577 | C | PS-26577-1 | 维持 | daxian-dbw 确认修复在 PSReadLine 2.4.5、将随 7.6.0 附带；Resolution-Answered 标签 |
| 26579 | A | PS-26579-1 | 维持 | #24591 已合入（2025-06-03），jborean93 点名；Resolution-Fixed 标签 |
| 26665 | B | PS-26665-2 | 维持（先例） | #26669 修的是崩溃，不改变“须用 WindowsDesktop SDK、GraphicalHost 不在 SDK 包内”的限制 |
| 26674 | C | PS-26674-1 | 维持 | mklement0 确认 typo 在 PowerShell 7 已修复；Resolution-Answered 标签 |
| 26713 | A | PS-26713-1 | 维持（先例） | #25571 已合入（2026-01-21）；daxian-dbw 亲手修复并获报告者确认 |
| 26784 | A | PS-26784-1 | 维持 | #26785 已合入（2026-02-18），issue 在合入后 2 秒关闭；Resolution-Fixed 标签 |
| 27066 | C | PS-27066-1 | 维持 | daxian-dbw 亲手删掉 hashes.sha256 两个过期条目；Resolution-Fixed 标签 |
| 27346 | A | PS-27346-1 | **变更 resolved → known_limitation** | #26565 是回归来源而非修复 PR；串内无修复 PR、无标签、无确认，搜索无 Fix PR |
| 27559 | A | PS-27559-1 | 维持 | #13646 是 warpdotdev/warp 的 PR（核对表查错仓库）；报告者确认 Warp 才是问题方 |
| 27630 | A | PS-27630-1 | 维持 | #389045 是 winget-pkgs 的 PR（核对表查错仓库）；redwyre 实测确认 winget 已列出 7.6.3.0 |
| 27906 | A | PS-27906-1 | 维持 | #27919 已合入（2026-09-01），kilasuit 点名“fixed by #27919” |
| 27907 | A | PS-27907-1 | 维持 | #113/#115 是 PowerShell-Native 的 PR（核对表查错仓库）；daxian-dbw 称 #115 应解决并亲自以 Resolution-Fixed 关闭 |
| 27969 | B | PS-27969-1 | **变更 known_limitation → resolved** | #28141 正文 Fix #27969，2026-10-09 合入，合入后 1 秒关闭；Resolution-Fixed 标签 |
| 27969 | B | PS-27969-2 | 维持 | 绕法记录：[string[]] 绕法仍有效，修复不改变绕法可用性 |
| 27982 | A | PS-27982-1 | 维持 | #115 是 PowerShell-Native 的 PR；daxian-dbw 两次表态 + Resolution-Fixed 标签 + 亲自关闭 |
| 27994 | B | PS-27994-2 | 维持 | 绕法记录：各绕法在 7.6.6 上仍有效；bug 的解决由已 resolved 的 PS-27994-1 承载 |
| 27995 | A | PS-27995-1 | 维持 | #27919 已合入；resolved 依据是报告者本人确认“resolved now”，#27919 只是既往同类案例 |
| 28220 | C | PS-28220-1 | 维持 | daxian-dbw 确认 v7.6.8 已修复，报告者确认 snap 构建成功并发布；Resolution-Fixed 标签 |
| 28249 | A | PS-28249-1 | 维持 | #26692 已合入（2026-01-21），jborean93 点名；Resolution-Fixed 标签 |

## 值得主审看的 3 条（不改之中）

1. **pr_merged_check.json 的跨仓库同号误查在本组出现 5 次**：#251326（Homebrew/homebrew-cask）、#13646（warpdotdev/warp）、#389045（microsoft/winget-pkgs）、#113/#115（PowerShell/PowerShell-Native，涉及 #27907、#27982 两条记录）。核对表一律按 PowerShell/PowerShell 仓库查询，返回 404 即被标成“不存在/未合入”，flag 本身因此失真。本组 5 条裁决均不受影响（各有独立的 resolved 证据），但建议主审对全量 candidates 做一次“引用仓库 vs 查询仓库”的一致性复核（A/B/C 组均已指出同类问题）。
2. **#27907-1 / #27982-1 的 PowerShell-Native PR #115 合入状态未在本次 sweep 数据中核实**：两记录的 summary 均写“fixed by PowerShell-Native PR #115”，而串内 daxian-dbw 原话是“should resolve this issue. We will release a new version of the PowerShell-Native package.”（将来时）。维持的依据是 Resolution-Fixed 标签 + daxian-dbw 亲自关闭（C.3 明文列标签为 resolved 证据）。若主审想把“引用 PR 已合入”这一环闭合，需单独核实 PowerShell-Native#115 的合入状态；若未合入，summary 的“fixed by”措辞需同步修正。
3. **先例记录的 summary/detail 仍留有修正前的表述，confidence_reason 已载明更正**：PS-26277-1 的 summary 仍写“with a fix promised”、detail 仍写“#26286 的合入状态在串内未确认”；PS-26458-1 的 detail 仍写“#26457 的合入状态在串内未确认”；PS-27994-1（未标记）的 detail 仍写“（the PR number is not named in-thread）”，而搜索已确认修复 PR 为 #28020（2026-09-17 合入）。三处表述按字面均为真（描述的是串内状态），且按任务要求先例维持原状，本次未动；主审如认为应在 summary/detail 层补入已合入的 PR 号，可另行处理。

## 统计

- 裁决 issue 数：44 个
- 裁决标记数：45 条（A 20、B 5、C 20）
- 维持：42 条
- status 变更：2 条（PS-27346-1：resolved → known_limitation；PS-27969-1：known_limitation → resolved）
- 措辞修正：0 条
- 需协调员定夺：1 条（PS-25615-2）

改动清单文件：`data/timeline_pr_changes_group_D.json`（2 项，只含需要改动的记录；维持的记录未列入）。
