# PR 状态核查裁决报告 — A 组（2026-11-27）

裁决员：A 组；核对依据：`data/pr_status_check.json`（主审 GitHub API 核对，2026-11-27）、各记录原文、`data/api_slices/slice_06/08/09/10/11.json` 原文、DESIGN.md 附录 C.3（resolved 分档线：已合入 PR、报告者确认、`Resolution-Fixed` 标签、maintainer 点名已审 PR，任一即可）。

**结论：9 条中改 0 条，不改 9 条。** 所有被 flag 的引用经逐条核对，要么不是该记录 resolved 的真正依据（只是回归来源、跨仓库跟踪链接、后续 docs issue），要么另有独立的已修复证据（已合入的替代 PR、报告者/maintainer 确认、`Resolution-Fixed` 标签）。

备份：改前已备份 `data/knowledge_full_batch_06/08/09/10/11.json` 至 `/tmp/pr_sweep_before_06/08/09/10/11.json`；本次 0 处修改，diff 核对 5 个文件均与备份一致。未合并知识库、未重建 MVP、未上传。

## 逐条裁决

### 1. PS-19742-1（#19742，answer，resolved）— 不改
- 被 flag 引用：#25352 "Update outdated package references"，closed、未合入。记录原文确实写了"fixed in #25352, 7.6.0-preview.4"，且 slice 里 maintainer kilasuit 2025-09-19 原话也是"This has been fixed for the 7.6.0-preview.4 release in #25352"。
- 但 resolved 不只依赖 #25352：issue 带 `Resolution-Fixed` 标签；kilasuit 2026-06-23 再次确认"This was resolved for 7.6.0 which removed the ThreadJob module & hasn't been backported to the 7.5.x release branch"；bot 以"marked as fixed"关闭。按 C.3，标签 + maintainer 确认已满足 resolved 分档线。
- 遗留疑点（见下"最值得主审看"第 1 条）：#25352 未合入却被称为修复载体，summary 里的"fixed in #25352"说法存疑，但不影响 status。

### 2. PS-18759-1（#18759，root_cause，workaround_available）— 不改（反向核查，拒绝改回 resolved）
- 被 flag 引用：#18763 "Fix TabExpansion2 variable leak when completing variables"，closed、**已合入**（2023-06-19）。只看 API 会以为应改回 resolved。
- 但该 PR 不是修本 issue 的：报告者 MartinGC94 2022-12-13 原话："I have a PR to fix that: #18763 but this issue is about the type inference for `[ref]` not the tabexpansion2 scope issue." 记录 detail 同样写明"#18763 addresses the scope issue; the [ref] type-inference fix itself is not confirmed in this thread"。issue 最终是 2025-03-13 由 stale bot 关闭，串内无任何 [ref] 推断已修复的确认。
- 按反向标准（PR 须确实修本 issue），不动。

### 3. PS-20706-1（#20706，root_cause，resolved）— 不改
- 被 flag 引用：#24568 "Rework PSModulePath path building"，closed、未合入。记录 detail 确实只提到 jborean93 开了 #24568。
- 但 resolved 另有独立证据：ChrisTX 2026-10-28 报告"fixed on master by #26565 (in 7.7.0-preview.1 and later)"；#26565 经 pr_status_check.json 核实已合入（2025-12-12，标题 "Refactor the module path construction code to make it more robust and easier to maintain"，与本串对应）；maintainer kilasuit 2026-11-03 原话"we can close this issue out as it now having been fixed"；issue 带 `Resolution-Fixed` 标签，2026-11-03 关闭。PS-20706-2 的记录与此一致。
- 小注：本记录的 `confidence_reason` 仍写"maintainer (jborean93) opening the fix PR"，理由文本引用的是未合入的 #24568，status 正确但理由已过时；本次按"不改"口径未动，留主审决定是否把理由改为引用 #26565 / kilasuit 确认。

### 4. PS-20797-1（#20797，answer，resolved）— 不改
- 被 flag 引用：dotnet/runtime#77945，不是 PR，是 **open** 的 .NET issue（"Stopwatch.GetTimestamp() doesn't take into account sleep time on Unix"）。
- 该引用只是跨仓库跟踪链接，从来不是修复证据：记录是 answer 类型，内容是"duplicate of #18469 and #20783"；maintainer kilasuit 2023-12-02 原话"Dup of both #18469 & #20783 & is caused by .NET and being tracked with [dotnet/runtime#77945]"；issue 带 `Resolution-Duplicate` + `Resolution-External` 标签。此处的 resolved = 问题已作为重复指向 .NET 侧，而非 .NET 缺陷已修复。.NET issue 仍 open 不影响本记录。

### 5. PS-20895-1（#20895，root_cause，resolved）— 不改
- 被 flag 引用：#19903，不是 PR，是 closed 的 issue（"Get-PSDrive doesn't correctly report the DisplayRoot…"）。
- #19903 只是 mklement0 指出的**回归来源**（"Looks like a regression from #19903"），不是修复证据。真正修复证据：maintainer SteveL-MSFT 2023-12-11 "Fixed via PR #20793"；#20793 已合入（2023-11-29，"Fix rendering of DisplayRoot for network PSDrive"），backport #20863 已合入（2023-12-08）；issue 带 `Resolution-Fixed` 标签。（修复本身另有 PS-20895-2 记录。）

### 6. PS-20920-1（#20920，answer，resolved）— 不改
- 被 flag 引用：MicrosoftDocs/PowerShell-Docs#10738，不是 PR，是 closed 的 docs issue。
- #10738 只是本 issue 关闭时转交的后续文档问题（mklement0 2023-12-15："I'm closing this in favor of: A documentation bug report … #10738; A feature request to rename the parameter: #20937"），不是修复证据。本记录是 answer：行为是刻意设计，MartinGC94（功能实现者）说明改动来自已合入的 PR #19755（2023-07-24，"Change how relative paths in `Resolve-Path` are handled…"），报告者 mklement0 接受解释并自行关闭。resolved = 问题已解答，无标签但有报告者确认。

### 7. PS-20945-2（#20945，answer，resolved）— 不改
- 被 flag 引用：dotnet/core#9013 与 dotnet/runtime#96155，均不是 PR（分别是 closed 的 "Add support for Alpine 3.19" 与 "Add RIDs for Alpine 3.19"）。
- 两者只是报告者 lbussell 向 .NET 侧提交的跟踪 issue（且他本人 2024-01-09 已指出"adding the RID to .NET isn't the fix"）。resolved 的依据是报告者本人的明确确认：2024-05-14 "Confirmed this is fixed now." 附 7.2.19 在 `mcr.microsoft.com/dotnet/sdk:6.0-alpine3.19` 镜像中正常启动的 transcript。按 C.3，报告者确认即满足分档线。

### 8. PS-21064-1（#21064，root_cause，resolved）— 不改
- 被 flag 引用：#21068 "Fix up buffer management getting network roots"，closed、未合入。记录 detail 已如实写明"PR #21068 was not merged; re-opened as PR #24600"。
- 替代修复证据齐全：jborean93 2024-11-17 "I've reopened a new PR based on the original one #24600"；#24600 已合入（2024-11-26，同标题）；报告者 sba923 2025-01-16 "I confirm this is fixed in 7.6.0-preview.2"；backport 被拒（无 customer impact statement）不影响 7.6+ 已修复的结论。resolved 不依赖 #21068。

### 9. PS-21186-1（#21186，known_limitation，resolved）— 不改
- 被 flag 引用：#103551 与 dotnet/runtime#50554。
- **先澄清 #103551 不是正则误抓**：记录原文写的是 dotnet/runtime PR #103551，slice 原文证实 mklement0 2024-06-18 明确链接 https://github.com/dotnet/runtime/pull/103551（".NET runtime PR #103551 … will land in .NET 9 (preview 6)"），2025-08-16 又写"https://github.com/dotnet/runtime/pull/103551 fixed the issue on the .NET side in .NET 9"。
- 但 **pr_status_check.json 查错了仓库**：它只含 PowerShell/PowerShell#103551（不存在，404），没有 dotnet/runtime#103551 条目——真正的 .NET PR 在本次 sweep 数据里从未被核实（见下"最值得主审看"第 2 条）。
- 即便如此 resolved 仍有独立证据：issue 带 `Resolution-Fixed` + `Resolution-External` 标签；WG 结论（JamesWTruher 2024-08-05："the fundamental issue is being addressed within the dotnet framework"）；EliahKagan 2025-02-09 在 PowerShell 7.5.0 实测确认 `$null` 与 `''` 行为如预测区分；mklement0 2025-08-16 "this issue is effectively resolved"。dotnet/runtime#50554 只是 jborean93 引用的 .NET 跟踪 issue（blocker 说明），不是修复证据。

## 最值得主审看的 2 条

1. **PS-19742-1**：唯一一条记录正文把修复归于一个**未合入** PR（#25352）却仍维持 resolved 的。维持的理由是 `Resolution-Fixed` 标签 + kilasuit 两次 maintainer 确认（含 2026-06-23 "This was resolved for 7.6.0"），按 C.3 足够；但"fixed in #25352"的说法本身与 API 状态矛盾——7.6.0 移除 ThreadJob 的实际改动可能来自另一 PR，或 kilasuit 误标。建议主审确认真正移除 ThreadJob 的 PR 后，再决定是否修正记录 summary/detail 里的 #25352 表述（本次未动任何字段）。
2. **PS-21186-1**：`pr_status_check.json` 对 #103551 查错了仓库——核实的是不存在的 PowerShell/PowerShell#103551，而记录与 slice 指的都是 dotnet/runtime#103551，该条目在 sweep 数据里缺失。resolved 本身有标签 + WG 结论 + 7.5.0 实测确认，不受影响；但若主审想把"引用 PR 已合入"这一环闭合，需要单独核实 dotnet/runtime#103551（slice 中 mklement0 称其已在 .NET 9 preview 6 落地）。

## 附：核查覆盖
- 逐条读过 9 条记录原文、对应 slice 评论原文（含 kilasuit / ChrisTX / MartinGC94 / SteveL-MSFT / lbussell / sba923 / jborean93 / JamesWTruher / EliahKagan / mklement0 的关键留言逐字核对）及 pr_status_check.json 中相关条目：#25352（closed 未合入）、#18763（closed 已合入 2023-06-19）、#24568（closed 未合入）、#26565（closed 已合入 2025-12-12）、dotnet/runtime#77945（open issue）、#19903（closed issue）、#20793/#20863（已合入）、MicrosoftDocs/PowerShell-Docs#10738（closed issue）、#19755（已合入 2023-07-24）、dotnet/core#9013 / dotnet/runtime#96155（closed issue）、#21068（closed 未合入）、#24600（closed 已合入 2024-11-26）、PowerShell/PowerShell#103551（不存在）、dotnet/runtime#50554（closed issue）。
- 另核实：PS-20706-2 的 kilasuit 确认引文与 PS-20706-1 的维持理由一致；PS-20895-2 的修复 PR（#20793/#20863）与 PS-20895-1 的维持理由一致。
