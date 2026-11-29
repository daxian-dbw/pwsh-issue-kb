# PR 状态横扫总报告（2026-11-27）

## 背景

用户指出 PS-26458-1 确实被 PR #26457 修掉了（已核对 merged，2025-11-17），而抽取与核查只读本串、从不跟引用到的 issue/PR——这是方法缺口。主审用 GitHub API 核对了所有靠 PR 定 status 的记录引用的 PR，数据在 `data/pr_status_check.json`；本轮由 4 名裁决员分 19 个 batch 文件逐条裁决，主审抽查核实后汇总。

## API 数据摘要

- 候选记录 125 条，引用的 PR/issue 共 121 个：**84 个已合入**，10 个未合入（8 个 closed 未合入 + 2 个 open 未合入），21 个"不是 PR 而是同号 issue"，6 个 404 不存在。
- 主审从 `pr_status_check.json` 重新算出的裁决范围：凡引用满足 merged=false、is_pr=false 或 exists=false 的记录，共 **33 条记录、39 个引用**；另有 4 条反向候选（status 非 resolved 但文本称 PR 修掉它：PS-18759-1、PS-21308-2、PS-26665-1、PS-28115-2），其中 PS-21308-2 与 flagged 重合，实际待裁决 **36 条记录**。

## 裁决结果总览

- **改 3 条**：PS-24257-1（resolved → known_limitation）、PS-26277-1（resolved → known_limitation）、PS-26665-1（known_limitation → resolved，反向）。
- **不改 33 条**（见下表）。
- 改动均只动 status 与 confidence_reason；分批报告在 `data/pr_sweep_group_A.md` 至 `data/pr_sweep_group_D.md`；改前备份在 `/tmp/pr_sweep_before_NN.json`。
- 程序校验（主审重跑）：33 个 batch 文件共 2,027 条记录，record_id 全局唯一、每条 14 字段齐全、sources 非空、无 bot 来源，错误 0 项。diff 核对：仅 batch_17、27、29 各改 1 条记录，其余 16 个 batch 与备份逐字节一致。

## 改动清单

| 记录 | 改动 | 依据 |
|---|---|---|
| PS-24257-1（batch_17） | resolved → known_limitation | 记录的 resolved 完全依赖 #20041（summary 称"$IsFreeBSD variable was added in PR #20041"，iSazonov 原话只是"Will be in #20041"），而 #20041 为 open 未合入；串内无 Resolution-Fixed 标签、无报告者确认 |
| PS-26277-1（batch_27） | resolved → known_limitation | 唯一修复 PR #26286（Copilot 提交，正文写明 Fixes #26277）经 API 核对 closed 未合入；串内无替代合入 PR、无 Resolution-Fixed 标签、无报告者确认；daxian-dbw 的修复承诺未见兑现。**与 C.3 现行文字冲突，已处理，见下** |
| PS-26665-1（batch_29） | known_limitation → resolved（反向） | PR #26669 已合入（2026-01-12T18:44:55Z），标题与本串完全对应；daxian-dbw 在串内说明已更新该 PR 以加载正确版本、把致命崩溃改为可捕获的 terminating error；issue 于合入后 1 秒关闭 |

## 逐条裁决表（不改的 33 条）

### A 组（batch 06/08/09/10/11，0 改）
| 记录 | 一句话依据 |
|---|---|
| PS-19742-1 | #25352 确实未合入，但 resolved 有独立证据：Resolution-Fixed 标签 + maintainer kilasuit 两次确认 7.6.0 已解决（含 2026-06-23 原话） |
| PS-18759-1（反向拒绝） | #18763 虽已合入（2023-06-19），但报告者 MartinGC94 明确说它修的是 TabExpansion2 作用域问题，"this issue is about the type inference for `[ref]` not the tabexpansion2 scope issue"；issue 系 stale bot 关闭，无修复确认 |
| PS-20706-1 | #24568 未合入，但 #26565 已合入（2025-12-12，标题与本串对应）+ ChrisTX 报告 + kilasuit 2026-11-03 "we can close this issue out as it now having been fixed" + Resolution-Fixed 标签 |
| PS-20797-1 | dotnet/runtime#77945 只是 open 的跨仓库跟踪链接；记录是 answer（重复指向 #18469/#20783），带 Resolution-Duplicate + Resolution-External 标签 |
| PS-20895-1 | #19903 只是 mklement0 指出的回归来源（closed issue）；修复证据是 SteveL-MSFT "Fixed via PR #20793"（已合入）+ backport #20863（已合入）+ Resolution-Fixed 标签 |
| PS-20920-1 | #10738 只是关闭时转交的 docs 后续问题；记录是 answer，行为系刻意设计（已合入 PR #19755），报告者接受解释后自行关闭 |
| PS-20945-2 | 两个 dotnet 引用均非 PR；resolved 靠报告者 lbussell 2024-05-14 "Confirmed this is fixed now." 附 7.2.19 实测 transcript |
| PS-21064-1 | #21068 未合入，但 jborean93 以 #24600 重开并已合入（2024-11-26），报告者 sba923 确认 7.6.0-preview.2 已修复；记录原文已如实写明此经过 |
| PS-21186-1 | #103551 不是正则误抓，是真实存在的 dotnet/runtime#103551（mklement0 两次贴了链接），JSON 查错了仓库；resolved 另有 Resolution-Fixed + WG + 报告者 7.5.0 实测确认 |

### B 组（batch 12/13，0 改）
| 记录 | 一句话依据 |
|---|---|
| PS-21284-1 | resolved 靠 theJasonHelmick 确认 AZL 3 x64 已发布；#829 是 PowerShell-Docker PR（已合入），JSON 查错仓库 |
| PS-21285-1 | 同上（arm64）；harryzcy 亦称 PowerShell-Docker PR #829 is merged |
| PS-21308-2（反向不成立） | 记录原文即称修复 PR #21328"was not accepted"，API 证实 #21310 与 #21328 均为 closed 未合入，issue 以 Resolution-Won't Fix 关闭；known_limitation 依据充分 |
| PS-21327-1 | #10944 只是 mklement0 贴出的文档 issue 链接，从不是修复证据；resolved 靠 mklement0 + sdwheeler 的解答 |
| PS-21347-1 | #10957 只是后续文档 issue；resolved 靠报告者亲测确认 + Resolution-Answered 标签；PR #19715（已合入）是导致行为变化的背景 |
| PS-21357-1 | dotnet/runtime#99735 是 .NET 侧 issue 本身（根因引用），记录从未称它是 PR；resolved 靠 maintainer StevenBucher98 确认 .NET 已修复及 servicing 版本号 |
| PS-21367-1 | #2014 只是背景（当年加 -AdditionalChildPath 的旧 PR）；resolved 靠 SteveL-MSFT 转述的 WG 决定 |
| PS-21372-1 | dotnet/runtime#100322 只是背景 .NET issue；真正修复 PR #21387 经 API 证实已合入（2024-07-01T22:46:39Z），issue 在合入后 1 秒自动关闭 |
| PS-21453-1 | 串内 sdwheeler 确认文档已补于 MicrosoftDocs/PowerShell-Docs PR #11184（JSON 查错仓库），且 issue 带 Resolution-Fixed 标签 |

### C 组（batch 16/17/18/20/21/23，改 1 条）
| 记录 | 一句话依据 |
|---|---|
| PS-24044-1 | #9 是上游已关闭 issue 链接而非 PR，resolved 依据是 maintainer daxian-dbw 明确说上游已修复 + Resolution-External 标签 |
| PS-24054-1 | #2014 是报告者另开的 PSScriptAnalyzer 规则请求（open issue），resolved 依据是 Resolution-Answered 标签 + 报告者接受解释 |
| PS-24485-1 | resolved 有 Resolution-Answered + Resolution-Fixed 双标签及 maintainer 确认 7.4.6 已上 winget；#186064 是 winget-pkgs 的 PR（JSON 查错仓库），只是 arm64 补充细节 |
| PS-24526-1 | #12 是上游已关闭 issue 链接，resolved 依据是 SeeminglyScience 明确说上游"fix was released" + Resolution-External 标签 |
| PS-24749-1 | 真正修复证据 #25497 已合入（2025-05-13，与本 issue 关闭同日），标题即 Out-GridView 的 BinaryFormatter 修复；#14054 只是早期"可能修复方向" |
| PS-25068-1 | 修复证据 winget-pkgs#232947 已合入（2025-02-25），maintainer 确认 + Resolution-Fixed 标签；#231998 是致病 PR 而非修复证据 |
| PS-25362-1 | 被 flag 的 #25421（未合入）不是修复证据，真正修复路径是 #25438——核对表漏了它，C 组员另行抓取 PR 页面核实已合入（Fixes: #25362，2025-04-28 合入 master，commit 7ef4249） |

### D 组（batch 25/26/27/29/31/32，改 2 条）
| 记录 | 一句话依据 |
|---|---|
| PS-25775-1 | winget-command-not-found#7 只是跨串/上游 issue 链接，从来不是修复证据 |
| PS-25825-1 | PowerShell/PSReadLine#4875 只是跨串 issue 链接，从来不是修复证据 |
| PS-26061-3 | #251326 是 Homebrew/homebrew-cask 的引用（JSON 查错仓库），非修复证据 |
| PS-27559-1 | warp#13646 open 未合入，但记录用它只为"证明 Warp 是问题方"（报告者原话 "demonstrates that Warp was the problem"），并不声称它修掉了问题；resolved 依据是归因确认 + Resolution-External |
| PS-27630-1 | #389045 是 microsoft/winget-pkgs 的引用（JSON 查错仓库），非修复证据 |
| PS-27907-1 | #113/#115 是 PowerShell-Native 的 issue（JSON 查错仓库），非修复证据；另有 Resolution-Fixed 标签独立支撑 resolved |
| PS-27982-1 | #115 是 PowerShell-Native 的 issue（JSON 查错仓库），非修复证据；另有 Resolution-Fixed 标签 |
| PS-28115-2（反向未改） | #28116 确实已合入且确实修了本 issue，但修复已由同 issue 的 PS-28115-1（root_cause，resolved）记录；-2 是 design_decision，结论是"远端继续发 PSRP host call"的设计立场，by_design 才是其恰当状态 |

## 系统性问题（供主审 / 规则层）

1. **pr_status_check.json 存在跨仓库同号误查（最严重的数据问题）**。候选提取把正文里的裸 `#N` 一律按 PowerShell/PowerShell 去查，但多处引用实际属于别的仓库，JSON 查了一个无关的同号对象并据此打 flag。本轮核实到的误查：#829（实为 PowerShell-Docker PR，已合入）、#11184（实为 MicrosoftDocs/PowerShell-Docs PR）、#103551（实为 dotnet/runtime#103551）、#186064 与 #231998/#232947（实为 microsoft/winget-pkgs）、#251326（实为 Homebrew/homebrew-cask）、#389045（实为 microsoft/winget-pkgs）、#113/#115（实为 PowerShell-Native 的 issue）。另 PS-27559-1：JSON 多抓了一个文本里不存在的 PowerShell#13646。**建议**：对全部 125 条 candidates 做一次"引用仓库 vs 查询仓库"一致性复核再定性；本轮裁决均以记录原文和 slice 原文里写明的仓库为准，不受误查影响。
2. **核对表漏掉了"第二引用"**。PS-25362-1 的真正修复 PR #25438 不在 121 个 PR 和 candidates 里（它只出现在记录 detail / 串内评论中），只看核对表会误判。建议检查候选提取逻辑是否漏掉了只在 confidence_reason 或评论里出现的引用；其他组可能有同类漏检。
3. **PS-26277-1 降级与 C.3 现行文字的冲突（已处理）**。C.3 把本案 daxian-dbw 的 "I will submit a fix soon" 列为"maintainer 承诺维持 resolved"的先例；本次横扫证实唯一修复 PR #26286 已死、无其他已修复证据。主审裁定：维持降级，并在 C.3 的 resolved 分档线后补例外——"承诺先例不适用于具名修复 PR 已核实未合入的情形"。残留不确定性：不能 100% 排除存在未在串内引用、未进入横扫的合入 PR，有 PAT 可对 #26277 做一次全库 PR 搜索最终确认。
4. **两处超范围的措辞问题（本次未改，请主审定夺）**：PS-24257-1 的 summary 仍写"was added in PR #20041"，与刚改的 known_limitation 自相矛盾；PS-19742-1 的 detail 称"fixed for 7.6.0-preview.4 in #25352"，但 #25352 未合入（resolved 本身靠 Resolution-Fixed + kilasuit 两次确认站得住，错的是归因句，需查清真正移除 ThreadJob 的 PR 再改）。本次任务口径只改 status 与 confidence_reason，故未动。
5. **PS-21367-1 的 resolved 仅凭 WG 决定**：串内无已合入的实现 PR（issue 带 In-PR 标签但无实现 PR 链接，除一条 bot 反馈评论外无关闭说明），ChildPath-array 改动是否真的已合入发布，本次横扫未验证，建议主审单独追踪一次实现 PR 的存在与合入状态。
6. **PS-26665-2 无需联动**：同 issue 的 PS-26665-2（troubleshooting，known_limitation）未动；主审已核实其结论是"用 PowerShell SDK 须用 Microsoft.NET.Sdk.WindowsDesktop  targeting SDK"的独立要求，不受 #26669 修掉崩溃的影响。

## 未做的事

未跑 `scripts/merge_batches.py`、未重建 MVP、未上传，等主审统一处理。

## 主审追加裁定（2026-11-27）

- **PS-21367-1（维持 resolved，不改）**：该记录是 design_decision，记载的是 Cmdlets WG 的决定本身（SteveL-MSFT 转述："We agree this is a bucket 3 to simply change `-ChildPath` to accept a string array…"），不是"代码已落地"的断言。resolved 分档线管的是修复证据；WG 决议使设计问题本身尘埃落定，就是本条的 resolution。串内 In-PR 标签只表示实现在途，不否定决议已定。维持 resolved。
- **PS-19742-1（归因修正，status 维持 resolved）**：summary/detail 原写"fixed in #25352"——出处是 kilasuit 本人的评论（"fixed for the 7.6.0-preview.4 release in #25352"），不是抽取编造；但 #25352 经 API 核对是无关的未合入 bot PR（"Update outdated package references"），应是 kilasuit 写错了号。已去掉该归因，保留经核实的事实（7.6.0 移除旧 ThreadJob、未 backport 至 7.5.x）与 Resolution-Fixed 标签 + kilasuit 两次确认，status 维持 resolved。疑似真正移除 PR 为 #26120（"Remove ThreadJob module"，2025-09-30 已合入），但未见其与本 issue 的显式关联，未写入记录。
- **PS-24257-1（措辞修正）**：status 已改 known_limitation 后，summary 仍写"was added in PR #20041"，与新 status 自相矛盾；已改为"was proposed in PR #20041 (open, unmerged)"。detail 本身表述准确（iSazonov 称"will be in"），未动。
- **PS-25362-1（无需改动）**：detail 已正确写明"maintainer kilasuit said the fix would come via #25438"，#25438 虽不在 121 个核对引用里（只出现在 detail 与串内评论中，未出现在 summary/reason 的显式 PR 写法里），但记录本身归因正确，status resolved 成立。

## 主审最终更正（2026-11-27）：PS-26277-1 恢复 resolved

裁决把 PS-26277-1 降为 known_limitation 的依据是"唯一修复 PR #26286 已死"。主审用全仓库 PR 搜索（q=26277 + type:pr）发现 #26291（正文写明 "Fix #26277"，2025-10-23 已合入）与 backport #26487（2025-12-05 已合入）——修复真实存在，只是从未出现在串内。故 PS-26277-1 恢复 resolved，C.3 的例外条文已同步更正。教训：串内提到的 PR 不是全部证据，核查应用全仓库搜索兜底。
