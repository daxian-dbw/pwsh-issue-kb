# PR 状态横扫 — B 组裁决报告

- 裁决员：B 组
- 日期：2026-11-27
- 范围：`data/knowledge_full_batch_12.json`、 `data/knowledge_full_batch_13.json`
- 依据：`docs/DESIGN.md` 附录 C.3（resolved 分档线；引用到的 PR 只核对事实性状态）；`data/pr_status_check.json`（candidates 125 条、prs 121 个引用）；原始讨论串 `data/api_slices/slice_12.json`、`slice_13.json`
- 备份：`/tmp/pr_sweep_before_12.json`、`/tmp/pr_sweep_before_13.json`（已验证：裁决后两个 batch 文件与备份 diff 为空，未作任何修改）
- 结果：**9 条中改 0 条，不改 9 条**

## 逐条裁决

| # | 记录 | 现 status | 裁决 | 一句话依据 |
|---|------|-----------|------|-----------|
| 1 | PS-21284-1（#21284） | resolved | 不改 | resolved 依据是 maintainer theJasonHelmick 在串内确认“AZL 3 x64 已发布到 PMC 和 MCR”，#829 只是 Docker 镜像请求的附带提及，并非修复证据本身 |
| 2 | PS-21285-1（#21285） | resolved | 不改 | 同上，maintainer 确认“AZL 3 arm64 已发布到 PMC 和 MCR”；串内 harryzcy 亦称 PowerShell-Docker PR #829 is merged |
| 3 | PS-21308-2（#21308） | known_limitation | 不改（反向不成立） | 记录原文即称修复 PR #21328“was not accepted”，API 证实 #21310 与 #21328 均为 closed 未合入，issue 以 Resolution-Won't Fix 关闭；反向改回 resolved 的条件不成立 |
| 4 | PS-21327-1（#21327） | resolved | 不改 | MicrosoftDocs/PowerShell-Docs#10944 只是 mklement0 贴出的文档 issue 链接，从来不是修复证据；resolved 依据是 mklement0 与 sdwheeler 的解答 |
| 5 | PS-21347-1（#21347） | resolved | 不改 | #10957 只是后续文档 issue；resolved 依据是报告者亲测确认（“I've tested that, and it does seem to work as desired”）+ Resolution-Answered 标签；PR #19715（API 证实已合入）是导致行为变化的背景，不是修复证据 |
| 6 | PS-21357-1（#21357） | resolved | 不改 | dotnet/runtime#99735 是 .NET 侧的 issue 本身（根因引用），记录从未称它是 PR；resolved 依据是 maintainer StevenBucher98 确认 .NET 已修复及 servicing 版本号 + Resolution-External 标签 |
| 7 | PS-21367-1（#21367） | resolved | 不改 | #2014 只是背景（当年加 -AdditionalChildPath 的旧 PR）；resolved 依据是 maintainer SteveL-MSFT 转述的 WG 决定（bucket-3 改动） |
| 8 | PS-21372-1（#21372） | resolved | 不改 | dotnet/runtime#100322 只是 jborean93 提的 .NET issue（.NET 称行为符合预期）；真正的修复 PR #21387 经 API 证实已合入（2024-07-01T22:46:39Z），issue 在合入后 1 秒自动关闭 |
| 9 | PS-21453-1（#21453） | resolved | 不改 | 被 flag 的是 PowerShell/PowerShell#11184（同号 issue），但记录引用的实际是 MicrosoftDocs/PowerShell-Docs PR #11184；串内 sdwheeler 2025-12-01 确认文档已补，且 issue 带 Resolution-Fixed 标签（C.3 本身即 resolved 证据） |

## 核查细节

- PS-21284-1 / PS-21285-1：`pr_status_check.json` 把 #829 查成了 PowerShell/PowerShell#829（同号 issue “Fail to catch the exception in Pester Test…”），但记录与串内原文引用的都是 **PowerShell-Docker PR #829**（串内链接 `github.com/PowerShell/PowerShell-Docker/pull/829`）。该条的“不是 PR”结论是查错仓库所致，不适用于实际引用。串内 harryzcy 2024-10-10 称其 is merged；即便不采信该说法，maintainer 的发布确认已独立满足 C.3 的 resolved 证据。
- PS-21453-1：同类查错仓库。`pr_status_check.json` 查的是 PowerShell/PowerShell#11184（Out-GridView issue），实际引用是 **MicrosoftDocs/PowerShell-Docs PR #11184**（串内 sdwheeler 原文链接）。本次尝试用匿名 GitHub API 复核正确仓库的两条引用时遇 403 rate limit（X-RateLimit-Remaining: 0，reset 1795831134），未能直接取到合入状态；但两条记录的 resolved 均不依赖该引用（见上表），故不影响裁决。另以公开搜索佐证：TabExpansion2 的 Learn 参考页现已上线（含完整语法与说明）。
- PS-21308-2：逐字核对记录文本——summary 与 detail 均明说修复 PR 未被接受（“was not accepted”、“could not fully resolve the resurrection-table edge cases”），没有任何“某 PR 修掉了本 issue”的表述；known_limitation 的依据是 Resolution-Won't Fix 标签 + 关闭记录，充分。API：#21310、#21328 均为 closed、merged=false，标题均为 “Prevent Select-Object with ExpandProperty from updating source PSObjects”。
- PS-21367-1：#2014 经 API 证实是 closed 未合入的 PR（“Join multiple paths in one call to Join-Path”），但它在串内只出现在 MartinGC94 回顾历史的评论里（“they decided to add that new parameter…”），与本 issue 的 resolved 判定无关。

## 最值得主审看的 2 条（均为“不改但有后续隐患”）

1. **PS-21453-1 / PS-21284-1 / PS-21285-1 —— `pr_status_check.json` 存在系统性的跨仓库同号误查**：本组 9 条里有 3 条的 flag 建立在“在 PowerShell/PowerShell 仓库里查同号”之上，而实际引用分属 PowerShell-Docker（#829）与 MicrosoftDocs/PowerShell-Docs（#11184）。建议主审对全量 125 条 candidates 做一次“引用仓库 vs 查询仓库”的一致性复核，并对这两条用正确仓库重查一次（本次匿名 API 已触顶，需等 reset 或用认证请求）。三条裁决本身不受影响，但若其他组也有同类误查，可能出现“应改未改”或“误改”。
2. **PS-21367-1 —— resolved 仅凭 WG 决定，串内无已合入的实现 PR**：记录的 resolved 依据是 SteveL-MSFT 2024-06-05 转述的 WG 决定，issue 2025-03-18 关闭时标签含 In-PR，但 slice 里除一条 bot 反馈评论外无关闭说明、无实现 PR 链接。本组裁决“不改”是正确的（被 flag 的 #2014 与此无关），但该 issue 的 ChildPath-array 改动是否真的已合入发布，本次横扫未验证（API 触顶也未及查）；建议主审单独追踪一次实现 PR 的存在与合入状态，再决定是否维持 resolved。
