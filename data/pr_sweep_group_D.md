# PR 状态核查 D 组裁决报告（2026-11-27）

裁决员：D 组；分管 batch：25、26、27、29、31、32。
依据：`docs/DESIGN.md` 附录 C.3（resolved 分档线）、`data/pr_status_check.json`（主审 API 核对，125 条候选、121 个引用）、各记录原文、各 slice 原文（`data/api_slices/slice_NN.json`，batch 号 = slice 号）。
备份：改前已备份 6 个 batch 文件至 `/tmp/pr_sweep_before_{25,26,27,29,31,32}.json`。只改了其中 2 条记录的 `status` + `confidence_reason`，未改 type / confidence / record_id / 其他字段，未增删记录，未合并知识库、未重建 MVP、未上传。

## 裁决总览（10 条）

| # | 记录 | 原 status | 裁决 | 一句话依据 |
|---|------|-----------|------|-----------|
| 1 | PS-25775-1 | resolved | **不动** | winget#7 只是 SeeminglyScience 贴的上游 issue 链接（`/issues/7`），从来不是修复证据；resolved 依据是外部归因 + 更新模块的解法 + `Resolution-External` 标签 |
| 2 | PS-25825-1 | resolved | **不动** | PSReadLine#4875 只是"同一问题在 PSReadLine 串里也讨论过"的交叉链接；resolved 依据是 maintainer 解释 + 报告者自找原因 + `Resolution-Answered` 标签 |
| 3 | PS-26061-3 | resolved | **不动** | ⚠️ 仓库归属错：文本写的是 **Homebrew/homebrew-cask PR #251326**（slice 里贴了完整 URL），JSON 却按 PowerShell#251326 查出"不存在"；resolved 依据是 cask 已删、社区 formula 已提供、sdwheeler 据此关闭 + `Resolution-External` |
| 4 | PS-26277-1 | resolved | **改 → known_limitation** | 唯一修复 PR #26286（Copilot，"Fixes #26277"）经 API 核对 closed 未合入；串内无替代合入 PR、无 `Resolution-Fixed` 标签、无报告者确认（详见下节） |
| 5 | PS-26665-1 | known_limitation | **改 → resolved**（反向） | PR #26669 已合入（2026-01-12T18:44:55Z），标题与本串完全对应，daxian-dbw 在串内说明已更新该 PR 以加载正确版本、把致命崩溃改为可捕获的 terminating error；issue 于合入后 1 秒关闭 |
| 6 | PS-27559-1 | resolved | **不动** | warp#13646（open 未合入）在记录里只起"证明 Warp 是问题方"的作用，报告者原话是"demonstrates that Warp was the problem"，并不声称它修掉了问题；resolved 依据是报告者确认 + `Resolution-External`。另：JSON 里 PowerShell#13646 是正则误抓，slice/记录里从未出现 |
| 7 | PS-27630-1 | resolved | **不动** | ⚠️ 仓库归属错：文本写的是 **microsoft/winget-pkgs PR #389045**（slice 里贴了完整 URL），JSON 却按 PowerShell#389045 查出"不存在"；resolved 依据是 redwyre 2026-06-26 直接用 `winget show` 验证 7.6.3.0 已上架 + `Resolution-Answered`/`Resolution-External` |
| 8 | PS-27907-1 | resolved | **不动** | ⚠️ 仓库归属错：文本写的是 **PowerShell-Native PR #115**（daxian-dbw 贴了完整 URL），JSON 却按 PowerShell#115 查（那是 2015 年的旧 issue "Implement NonWindowsGetDomainName"）；且本串带 `Resolution-Fixed` 标签 + maintainer 点名 PR，独立满足 C.3 的 resolved 线 |
| 9 | PS-27982-1 | resolved | **不动** | 同上：文本是 **PowerShell-Native PR #115**（daxian-dbw 两次贴完整 URL），JSON 按 PowerShell#115 查错了仓库；`Resolution-Fixed` 标签 + maintainer 点名，独立满足 resolved 线 |
| 10 | PS-28115-2 | by_design | **不动**（反向） | PR #28116 确实已合入且确实修了本 issue，但修复已由同 issue 的 PS-28115-1（root_cause，resolved）记录；-2 是 design_decision，结论是"远端应继续发 PSRP host call、由客户端解释"的设计立场，by_design 才是其恰当状态（详见下节） |

**改动合计：2 条**（1 条降级、1 条反向升级）；**不动：8 条**。

## 改动明细

### PS-26277-1（batch_27）：resolved → known_limitation
- 记录原文已自认："The merge status of fix PR #26286 is not confirmed anywhere in-thread."
- Slice 27（timeline 完整）：iSazonov 确认并定位到 #20017，提到 Copilot 做的修复在 #26286；daxian-dbw 回复 "I will submit a fix soon."；此后再无任何评论（除 bot 的反馈调查），issue 于 2025-10-23 当天关闭，无 `Resolution-Fixed` 标签。
- PR #26286 核对：API（pr_status_check.json）为 closed、未合入；另行抓取 PR 页面正文确认它是 Copilot 提交的修复 PR，正文写明 "Fixes PowerShell/PowerShell#26277"，标题 "Fix NullReferenceException in CompleteFilename when called with empty string"。
- 替代 PR 排查：slice 全串无任何其他 PR 提及；121 个已核 PR 中无其他 CompleteFilename 相关 PR；网页检索 "CompleteFilename RelatedAsts" 未发现替代修复 PR。未发现 #26286"只是被另一个已合入 PR 取代"的证据。
- 残留不确定性：不能 100% 排除存在一个未在串内引用、也未进入本次 sweep 的合入 PR；主审如有 PAT 可对 `26277` 做一次 GitHub 全库 PR 搜索最终确认。
- ⚠️ **与 C.3 的冲突，请主审定夺**：C.3 现行文字明确把本案（daxian-dbw 在 #26277 的 "I will submit a fix soon"）列为"maintainer 本人第一人称修复承诺 → 维持 resolved"的先例。本次裁决是按 sweep 任务的明确指令执行的——承诺的唯一具名修复载体（#26286）已证实未合入、且无其他已修复证据，按分档线改回。若主审坚持 C.3 的承诺先例，则应 revert 本条并修订 C.3（例如：承诺维持 resolved 的前提是具名 PR 未被证实死亡）；若接受本次裁决，则 C.3 应补一条：承诺先例不适用于具名修复 PR 已核实未合入的情形。
- 新 `confidence_reason`（已写入 batch_27）："Maintainer iSazonov (COLLABORATOR) confirmed and traced the regression to #20017; maintainer daxian-dbw (MEMBER) committed to submitting a fix. 2026-11-27 PR 状态核对：串内唯一提到的修复 PR #26286（Copilot 提交，'Fix NullReferenceException in CompleteFilename when called with empty string'，正文写明 Fixes #26277）经 API 核对为 closed、未合入；串内无替代已合入 PR、无 Resolution-Fixed 标签、无报告者确认，daxian-dbw 的修复承诺未见兑现，故按 resolved 分档线改回 known_limitation。"（confidence 保持 high，未动）

### PS-26665-1（batch_29）：known_limitation → resolved（反向）
- Slice 29：daxian-dbw 先说 "The null ref exception is a small bug, which will be fixed by #26669"，随后补充 "I've updated the PR #26669 to make sure it loads the expected version. With this change, when the correct `Microsoft.PowerShell.GraphicalHost` assembly is not available, you will see a terminating error … which can be handled by your application."——即 #26669 不只修 null-ref，也覆盖了本串报告的核心问题（GAC 回退加载 .NET Framework 程序集导致 CLR 内部错误、进程崩溃），把"不可恢复的崩溃"变成了"可捕获的 terminating error"，正对报告者 "it completely crashes the entire process … instead of giving the possibility to recover" 的诉求。
- PR #26669 核对：API 为 closed、已合入（merged_at 2026-01-12T18:44:55Z），标题 "Fix the CLR internal error and null ref exception when running `show-command` with PowerShell API" 与本串标题/内容完全对应；issue closed_at 为 2026-01-12T18:44:56Z（合入后 1 秒），即由合入关闭。
- 新 `confidence_reason`（已写入 batch_29）："Maintainer daxian-dbw (MEMBER) diagnosed the GAC fallback mechanism in-thread. 2026-11-27 PR 状态核对：PR #26669（'Fix the CLR internal error and null ref exception when running `show-command` with PowerShell API'）已合入（2026-01-12T18:44:55Z）；daxian-dbw 在串内说明已更新该 PR 以加载正确版本的 GraphicalHost 程序集，使程序集缺失时报可捕获的 terminating error 而非进程崩溃；issue 于合入后 1 秒关闭，故改回 resolved。"（confidence 保持 high，未动）
- 备注（未动、不在本组分工内）：同 issue 的 PS-26665-2（troubleshooting，known_limitation）仍为 known_limitation，其内容是"用 SDK 须配 WindowsDesktop targeting SDK + GraphicalHost 程序集"的使用条件说明；主审可酌情看是否随 -1 联动，但按任务分工我未改它。

## 不动的 8 条：逐条核对要点

- **PS-25775-1（batch_25）**：JSON 仓库无误（microsoft/winget-command-not-found#7，closed issue，非 PR）。Slice 25：SeeminglyScience 原话是 "Updating the module should resolve the issue, if not please open an issue at microsoft/winget-command-not-found"，并贴 `…/issues/7` 作参考。#7 从来不是修复证据，resolved 的依据是外部归因 + 更新模块的解法 + `Resolution-External` 标签。flag 不成立。
- **PS-25825-1（batch_25）**：JSON 仓库无误（PowerShell/PSReadLine#4875，open issue，非 PR）。Slice 25：daxian-dbw 原话 "As we've discussed in https://github.com/PowerShell/PSReadLine/issues/4875…"——只是跨串讨论链接；报告者自己找到了 `[console]::BufferHeight=9001` 的原因。resolved 依据是 maintainer 解释 + 报告者自找原因 + `Resolution-Answered` 标签。flag 不成立。
- **PS-26061-3（batch_26）**：⚠️ 仓库归属错。Slice 26 两处均写 Homebrew/homebrew-cask：xtqqczze 2026-03-07 "(https://github.com/Homebrew/homebrew-cask/pull/251326)"，2026-03-28 "Homebrew deleted the cask with https://github.com/Homebrew/homebrew-cask/pull/251326"。JSON 查 PowerShell#251326 得"不存在"是查错了仓库。记录的 resolved 依据是 cask 已删（chid 的实测 "No Cask with this name exists"）、社区 formula 已提供、文档已更新、sdwheeler 据此关闭 + `Resolution-External` 标签，不依赖该 PR 的合入状态。本次未验证 homebrew-cask#251326 的实际合入状态（无 PAT、匿名 API 已限流），但裁决不依赖它。
- **PS-27559-1（batch_31）**：JSON 对 warp#13646 的核对本身无误（warpdotdev/warp#13646，open 未合入），但结论不可用——记录并不声称它修掉了问题。Slice 31：报告者 2026-07-14 原话是 warp PR "demonstrates that Warp was the problem, in the end"；记录 confidence_reason 与此一致（"shows Warp was the problem"）。resolved 依据是"问题在 Warp 不在 PowerShell"的归因确认 + `Resolution-External` 标签。另：JSON 里的 PowerShell#13646（"Powershell ISE hangs…"）是正则误抓，slice 全串与记录原文均未出现该引用。
- **PS-27630-1（batch_31）**：⚠️ 仓库归属错。Slice 31：lossphilipp 原话 "the newest PR of @anamnavi should fix it … https://github.com/microsoft/winget-pkgs/pull/389045"。JSON 查 PowerShell#389045 得"不存在"是查错了仓库。记录的 resolved 依据是 redwyre 2026-06-26 的直接验证（`winget show Microsoft.PowerShell` 列出 Version 7.6.3.0）+ `Resolution-Answered`/`Resolution-External` 标签，不依赖该 manifest PR 的合入状态。本次未验证 winget-pkgs#389045 的实际合入状态（同上原因），裁决不依赖它。
- **PS-27907-1（batch_32）**：⚠️ 仓库归属错。Slice 32：jborean93 贴的是 `https://github.com/PowerShell/PowerShell-Native/pull/113`，daxian-dbw 贴的是 `https://github.com/PowerShell/PowerShell-Native/pull/115` 并说 "should resolve this issue. We will release a new version of the PowerShell-Native package." JSON 查 PowerShell#113/#115（2015 年旧 issue）完全错了仓库。且本串带 `Resolution-Fixed` 标签，独立满足 C.3 的 resolved 线。本次未验证 PowerShell-Native#115 的实际合入状态，裁决不依赖它（标签 + maintainer 点名已足够）。
- **PS-27982-1（batch_32）**：同上，⚠️ 仓库归属错。Slice 32：daxian-dbw 两次贴 `https://github.com/PowerShell/PowerShell-Native/pull/115`（"This will be fixed by…" / "should resolve this issue…"），另 body 里提的是 PowerShell-Native#114。JSON 查 PowerShell#115 错了仓库。`Resolution-Fixed` 标签 + maintainer 点名，独立满足 resolved 线。
- **PS-28115-2（batch_32）**：JSON 仓库无误（PowerShell#28116，closed 已合入 2026-10-23T22:05:09Z，标题 "Fix Clear-Host for remote Windows PSSession"）。Slice 32：jborean93 明确说 "that is what I called in https://github.com/PowerShell/PowerShell/pull/28116 to fix this specific issue"——PR 确实修了本 issue，issue 于合入后 1 秒关闭。但不改，理由有三：(1) 本 issue 的修复已由同 issue 的 PS-28115-1（root_cause，resolved，"Root cause and fix PR #28116 both from the reporter jborean93"）记录；(2) -2 的类型是 design_decision，结论是"远端应继续发 PSRP host call、由客户端解释清除"的设计立场，by_design 描述的是该设计本身的定性，不是"某个 bug 是否修掉"；(3) 本组 6 个 batch 中 design_decision 记录共 54 条，仅 1 条为 resolved，其余为 by_design（25）/ not_planned（22）/ known_limitation（6）——把 -2 改 resolved 会与 -1 重复并抹掉设计信号。若主审按反向规则的字面意思要求改，我可执行，但建议先明确 design_decision 的 status 语义。

## 仓库归属问题汇总（回应 B 组发现的系统性问题）

本组 10 条中，**4 条的 JSON flag 涉及仓库归属错误**（均已按记录/slice 原文的仓库裁决，见上表 ⚠️ 标注）：
- PS-26061-3：文本 Homebrew/homebrew-cask#251326 → JSON 查 PowerShell#251326（不存在）
- PS-27630-1：文本 microsoft/winget-pkgs#389045 → JSON 查 PowerShell#389045（不存在）
- PS-27907-1：文本 PowerShell-Native#113/#115 → JSON 查 PowerShell#113/#115（无关旧 issue）
- PS-27982-1：文本 PowerShell-Native#115 → JSON 查 PowerShell#115（无关旧 issue）
另有 1 条半相关：PS-27559-1 的 warp#13646 仓库查对了，但 JSON 多抓了一个文本里不存在的 PowerShell#13646。
其余 5 条（25775-1、25825-1、26277-1、26665-1、28115-2）JSON 的仓库与文本一致，结论可用。
模式：凡是正文/评论贴了完整 URL 或写明了仓库名的跨仓库引用，正则抽取都默认当成了 PowerShell/PowerShell#N。建议主审在合并各组报告后，对全部 125 条候选重做一次"文本仓库 vs JSON 仓库"的一致性筛查——D 组的经验是，凡 JSON 结论为"不存在 / 不是 PR"且文本写明了外仓的，flag 几乎都不可信。

## 最值得主审看的 2 条"没改"（按任务要求）

1. **PS-28115-2（反向未改）**：这是本组唯一"PR 确实已合入且确实修了本 issue、但我没改"的一条。分歧点是 design_decision 记录的 status 语义 + 同 issue 已有 PS-28115-1 承担 resolved。若主审认为反向规则应按记录逐条执行（PR 修掉 issue 即 resolved，不论类型），请指示，我即改；若认同"设计立场用 by_design、修复用 -1 的 resolved"，则维持。
2. **PS-27559-1（未改，但引用 PR 确实未合入）**：这是本组唯一"被 flag 的 PR 在正确仓库里也确实未合入、但我没改"的一条。分歧点是记录对 warp#13646 的用法是"证明问题方"而非"修复证据"——报告者原话 "demonstrates that Warp was the problem" + `Resolution-External` 标签。若主审认为"resolved"要求问题本身已被修复（而不仅是归因），则本条应降为 known_limitation；若认同"外部归因已确认即 resolved"（与 PS-25775-1 同口径），则维持。

## 验证

- `diff /tmp/pr_sweep_before_27.json data/knowledge_full_batch_27.json`：仅 PS-26277-1 的 `status` 与 `confidence_reason` 两行。
- `diff /tmp/pr_sweep_before_29.json data/knowledge_full_batch_29.json`：仅 PS-26665-1 的 `status` 与 `confidence_reason` 两行。
- batch 25、26、31、32 与备份 `diff -q` 无差异；6 个 batch 文件均为合法 JSON，记录数不变（25:65、26:49、27:46、29:67、31:41、32:47）。
- 未合并知识库、未重建 MVP、未上传。
