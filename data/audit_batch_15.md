# batch_15 全量内容复核报告（第二遍核查，2026-11-27）

## 范围与方法
- 对象：`data/knowledge_full_batch_15.json`，63 条记录（44 个 issue），复核前 high 47 / medium 16 / low 0。
- 唯一事实来源：`data/api_slices/slice_15.json`（50 个 issue，含 6 个零记录 issue）。63 条记录逐条对照原文讨论串核对：type/status、summary/detail 忠实度、引用存在性与作者身份、置信度依据、同一 issue 内 high 记录是否矛盾；并抽查 6 个零记录 issue。
- 前置工作：已读 `data/reaudit_batch_15.md`（作者权重复核，17 条 medium→high，17 条刻意未升级各有书面理由）。本次复核以文件当前状态为准，未推翻任何已记录的复核结论；可疑 high 逐条重核，未发现应降级的。
- 点赞复核：查 `data/comment_reactions.json`。16 条 medium 记录的全部来源评论中最高 +1 仅为 4（PS-23968-2 的 scott-brady 来源），未达 +1 ≥ 5 门槛；全批讨论串中唯一 +1 ≥ 5 的评论是 PS-23974-1 已收录的 daxian-dbw 来源（+1=7）。故无点赞依据的升级。
- 程序校验（改后重跑）：63 条、record_id 唯一、14 字段齐全、sources 非空、全部 source URL 在 slice 中存在且 author/author_association 与原文一致、无 bot 来源、type/status/confidence 枚举合法。全部通过。

## 专项核实：PS-23899-2（主审已补来源，本次核实）
- 报告建议补的评论核实无误：`https://github.com/PowerShell/PowerShell/issues/23899#issuecomment-2161231102` 确为 SeeminglyScience（CONTRIBUTOR）所发，原文 "I totally agree that it's still what I would recommend even if `+=` becomes comparable"，确实确认了该记录"用 foreach 赋值代替 +=" 的结论。主审已将其补进 sources 并升为 high，处理正确，本次未再改动。
- 另发现两处小问题并修正（见改动清单第 9、10 项）：confidence_reason 首句"no maintainer confirmation in the thread"与随后的升级说明自相矛盾，已改写；detail 中"0 GB"是 GB 取整假象，SeeminglyScience 在同一讨论串后文实测为约 4 MB，已补注。

## 改动清单（共 10 条记录；置信度升降 0 条）

### 内容修正（5 条）

**1. PS-23996-1（#23996，root_cause，medium）——删除推断的版本号**
- 改前 summary："In PowerShell 7.4.3, `mv .\src1\` with no destination silently deletes an empty folder instead of erroring…"
- 改后 summary："In PowerShell 7, `mv .\src1\` with no destination silently deletes an empty folder instead of erroring…"
- 为什么：讨论串全文没有任何版本信息（正文无 environment 数据、无评论提及版本）。按 DESIGN.md §3.5"不补全、不推断版本"，7.4.3 属编造。依据：issue 正文全文（`https://github.com/PowerShell/PowerShell/issues/23996`）及全部 6 条评论均无版本表述；5.1 对照行为有来源（shishini，`https://github.com/PowerShell/PowerShell/issues/23996#issuecomment-2198240724`），未动。

**2. PS-23868-1（#23868，root_cause，high）——"已提交 PR"改为"表示将提交 PR"**
- 改前 detail："…He submitted a fix PR; the PR number is not stated in the thread (Resolution-Fixed label)."
- 改后 detail："…He said he would submit a fix PR; the PR number is not stated in the thread (Resolution-Fixed label)."
- 为什么：原文只说 "I've got a fix so will submit a PR"（将来时），串内无 PR 链接。依据：`https://github.com/PowerShell/PowerShell/issues/23868#issuecomment-2137069586`。

**3. PS-23968-1（#23968，root_cause，high）——弱化未经证实的因果表述**
- 改前 summary："…lost the executable bit on pwsh (a regression from 7.4.2) because of the release-pipeline migration…"
- 改后 summary："…lost the executable bit on pwsh (a regression from 7.4.2) following the release-pipeline migration…"
- 为什么：因果只来自 adamdriscoll 的推测措辞 "may be causing this"，串内无确证。依据：`https://github.com/PowerShell/PowerShell/issues/23968#issuecomment-2248965598`。

**4. PS-23899-2（#23899，workaround，high）——补"0 GB"取整假象的注脚**
- 改前 detail（末句前）："…(iRon7 measured 0 GB with [GC]::GetTotalAllocatedBytes), versus about 1.5 GB with +=."
- 改后 detail：同上，末尾追加 "SeeminglyScience later measured the same idiom at about 4 MB — the '0 GB' figure is a GB-rounding artifact."
- 为什么：同一讨论串后文 SeeminglyScience 实测同一写法约 4 MB（"`0..10000` just isn't enough to reach GBs. It allocates around 4mb in total"），"0 GB"是 GB 取整所致；不注脚会误导读者以为零分配。依据：`https://github.com/PowerShell/PowerShell/issues/23899#issuecomment-2161231102`。

**5. PS-23899-2（#23899，workaround，high）——confidence_reason 去除自相矛盾的首句**
- 改前："Measured by community members and endorsed by top WG voice SeeminglyScience; no maintainer confirmation in the thread. Re-audit batch_15 follow-up (2026-11-27,主审): …"
- 改后："Measured by community members and endorsed by top WG voice SeeminglyScience (CONTRIBUTOR). Re-audit batch_15 follow-up (2026-11-27,主审): …"（后半句原文不动）
- 为什么：前句"无 maintainer 确认"与后句"已按 all-contributors 规则升 high"并列造成自相矛盾；SeeminglyScience 为 CONTRIBUTOR，其确认即升级依据。

### 来源修正（7 条记录，补 11 条来源；置信度均不变）

系统性问题见"系统性观察"。以下每条均为：detail 或 confidence_reason 中点名引用了某条评论，但该评论不在 sources 中。补进后逐条重验 URL、作者、association 均与原文一致。

**6. PS-23968-2（#23968，workaround，medium）——补 3 条来源**
- 增补：MrFly72 `https://github.com/PowerShell/PowerShell/issues/23968#issuecomment-2179093177`（"The major problem was so far only the pwsh having no +x"，对应 detail"仅 pwsh 严格需要 +x"）；dkaszews `https://github.com/PowerShell/PowerShell/issues/23968#issuecomment-2216657990`（"`chmod +x *.dll` to get tab completion to work"，对应 detail".dll 部分有争议"）；pamelafox `https://github.com/PowerShell/PowerShell/issues/23968#issuecomment-2278770078`（pin 到 7.4.2 的 devcontainer 绕法，对应 detail"Alternatively, pin to 7.4.2"）。
- 置信度不变（仍 medium：来源全为 NONE/CONTRIBUTOR 报告者，.dll 部分有争议、无 maintainer 验证）。

**7. PS-23975-1（#23975，root_cause，high）——补 2 条来源**
- 增补：sliekens `https://github.com/PowerShell/PowerShell/issues/23975#issuecomment-2198629619`（detail 所引哈希值出处：正确值 `5cfcc228afd3ffce536ec4541abafe97c629afcd6dc85c9a20712894bbf65adb`、错发值 `3ae8f3a556fd7e14fecefaacf15f5cfb0afab520b6f1aeae796d2eeafc9b6422`）；iSazonov `https://github.com/PowerShell/PowerShell/issues/23975#issuecomment-2208046059`（"Why not add tests in release process to check the hashes before publish?"，对应 detail 末句）。
- 置信度不变（仍 high：maintainer 修好 + 报告者确认）。

**8. PS-23978-2（#23978，design_decision，high）——补 1 条来源**
- 增补：MartinGC94 `https://github.com/PowerShell/PowerShell/issues/23978#issuecomment-2184175876`（"You are right that the issue shouldn't have been posted here in the first place"）。confidence_reason 明确以他的赞同作为升级依据之一，但 sources 原先只有 mklement0 一条。
- 置信度不变（仍 high）。

**9. PS-23880-1（#23880，design_decision，high）——补 1 条来源**
- 增补：mklement0 `https://github.com/PowerShell/PowerShell/issues/23880#issuecomment-2144019618`（detail 所引"URL Living Standard 仍规定 urlencoded 序列化空格为 '+'"的出处）。
- 置信度不变（仍 high）。

**10. PS-23899-1（#23899，known_limitation，high）——补 1 条来源**
- 增补：SeeminglyScience `https://github.com/PowerShell/PowerShell/issues/23899#issuecomment-2153944269`（"it'll still be slower… that slow just won't be arbitrarily many times worse"，对应 detail"修复后 += 仍比惯用写法慢"）。
- 置信度不变（仍 high）。

**11. PS-23993-2（#23993，root_cause，high）——补 1 条来源**
- 增补：mklement0 `https://github.com/PowerShell/PowerShell/issues/23993#issuecomment-2195645115`（confidence_reason 称"Failure mode described by the reporter and community expert mklement0"，原 sources 只有 reporter kborowinski）。
- 置信度不变（仍 high）。

**12. PS-23968-1（#23968，root_cause，high）——补 2 条来源（与第 3 项同记录）**
- 增补：adamdriscoll `https://github.com/PowerShell/PowerShell/issues/23968#issuecomment-2248965598`（"Changes to release pipelines and new engineering system may be causing this"，detail 因果说法的唯一出处）；dkaszews `https://github.com/PowerShell/PowerShell/issues/23968#issuecomment-2613997944`（"build system is on Windows which does not do permission bits"，detail"社区假说"的出处）。
- 置信度不变（仍 high）。

## 未改动的结论
- **置信度**：无升降。17 条刻意未升级的 medium（见 `data/reaudit_batch_15.md`）逐条重核，理由均成立：PS-23877-1（MartinGC94 建议为试探性、提问者未确认有效）、PS-23896-1（确认的是 xunit 例子而非 consolehost 建议，且相关留言不在语料中）、PS-23909-2（方案无人验证）、PS-23950-1/2（正文内分析、串内零评论、无独立验证）、PS-23964-2（确认对象不是记录结论）、PS-23968-2（.dll 部分有争议）、PS-23996-1（maintainer 留言为试探性分类）、PS-24005-1/2（仅 NONE 提问者验证）等，全部维持。
- **29 条原 high 与 17 条复核升级 high**：逐条重核来源与结论对应关系，未发现依据明显有问题者。特别复核了 reaudit 报告点名的 3 条最值得抽查的升级：PS-23944-1（升级依据确为 bosesubham2011 的明确确认"it is certain that there is no support for Microsoft Azure Linux"及所开 PR #23955，`https://github.com/PowerShell/PowerShell/issues/23944#issuecomment-2168003196`；记录已如实注明 PR 经提问者测试未生效、maintainer 未确认根因）、PS-23969-1（提问者明确报告自行解决且有第二位用户佐证）、PS-23979-2（提问者明确陈述"I'm not experiencing PowerShell randomly crashing in Terminal"），均维持 high。
- **type/status**：63 条中除上述文字修正外无类型或状态错误。抽查确认：Enhancement 标签 issue 的 13 条记录均为 design_decision / known_limitation / workaround，符合规则；status 均按"问题本身是否已修复"判定（如 PS-23983-1 为 not_planned 而非 resolved）。
- **同一 issue 内 high 记录矛盾**：无。逐对检查 9 个多 high 记录 issue（23826、23827、23868、23880、23899、23979、23993、24014、24018），结论互补、无矛盾。
- **引用**：程序核验全部 source URL 真实存在、作者与 association 与原文一致、无 bot 来源。另核查：PS-23896-1 的 detail 已如实说明 rhubarb-geek-nz 相关留言不在抓取语料中（slice 共 5 条评论，确无其留言），处理诚实，无需改动。
- **未采纳的改动（判断说明，供主审参考）**：
  - PS-23827-2（workaround，high）：唯一来源是 issue 正文（报告者自述加 `-ContentType` 后可用）。按"提问者明确确认有效可升 high"的尺度维持 high，但注意这是正文内自述、无跟帖确认，是本批 high 中依据最单薄的一条之一。
  - PS-23974-1（root_cause，high）：status 为 resolved，但 issue 实际以 duplicate 关闭、修复完成未在串内证实，仅有 maintainer 2026-04-28 的"This is getting fixed!"。confidence_reason 已如实注明，维持现状。
  - PS-24018-1（design_decision，high）：summary 称非十进制字面量"被包在 [psobject] 里，所以 -f 把它当字符串"，该机制在串内未逐字写出，仅由 mklement0 引用的 #5579（incidental [psobject] wrappers）支撑；detail 表述已留有余地，维持现状。

## 零记录 issue 抽查结果（6 个，问题 0 个需补录；2 个疑似漏记见下节）
- #23835：合理——正文仅一句话功能请求（"same as #16679"），唯一评论只贴了一个 issue 链接，无结论、无绕法、无设计表态。
- #23840：合理——正文只有"LICENSE.txt"加一个 PR 讨论链接，maintainer 回复"请具体说明"，无任何知识内容。
- #23854：合理（但见疑似漏记）——正文描述详尽、无评论；零记录可接受，见下节。
- #23859：合理（但见疑似漏记）——正文诊断详尽、无评论；零记录可接受，见下节。
- #23883：合理——社区 Power BI 仪表盘颜色小问题，maintainer 一句"Fixed"关闭，无 PowerShell 知识价值。
- #23972：合理——报告者自认是 #23970 的重复并自行关闭，相关知识已由 PS-23970-1 覆盖，零记录避免重复。

## 疑似漏掉的知识清单（未补录，供主审/规则层定夺）
1. **#23854（devcontainer 打包路径）——疑似漏记 1 条 root_cause（medium 候选）**。正文给出精确、可验证的诊断：打包要求仓库位于文件系统根目录且名为 `PowerShell`（`/PowerShell`），而 devcontainer 挂载在 `/workspaces/PowerShell`，`Start-PSPackage` 报错 "Please ensure your repo is at the root of the file system and named 'PowerShell'…当 building and packaging for release!"。串内零评论、无验证。与已入库的 PS-23950-1（正文内分析、零评论、medium） profile 相同，却零记录——抽取口径不一致。未补录（任务要求只记入报告）。
2. **#23859（JEA `-NoServiceRestart` 未级联）——疑似漏记 1 条 root_cause（medium 候选）**。正文给出精确诊断并附 dump/TTD 证据：`RegisterPSSessionConfigurationCommand` 的 `noRestart=1`，而其自动调用的 `SetPSSessionConfigurationCommand` 的 `noRestart=0`，导致 WinRM 服务实际重启（ProcessId 7352→8491）。串内零评论、无验证。同样与 PS-23950-1 profile 相同。未补录。
3. **#23993 末尾 lpdcunha 评论（2025-04-07）**：报告 `Import-Module WindowsCompatibility` 时因路径含撇号报错，属另一症状、单人未验证报告，未立为记录；如后续有人复现可再议。
4. **#23970 rhubarb-geek-nz 建议**：给 WinGet 清单加 `POWERSHELL_UPDATECHECK=Off` 以避免过早升级提示，属未经验证的随口建议，未立为记录。

## 系统性观察（供规则层修正）
1. **来源覆盖缺口是本批最普遍的瑕疵**：7 条记录（PS-23968-2、PS-23975-1、PS-23978-2、PS-23880-1、PS-23899-1、PS-23993-2、PS-23968-1）的 detail 或 confidence_reason 点名引用了某条评论，但该评论不在 sources 中。本次已全部补齐。建议抽取/复核流程加一条机械检查：正文提及的作者名必须出现在 sources 中（除非明确注明"相关留言不在语料中"，如 PS-23896-1 的处理）。
2. **版本号推断**：PS-23996-1 的"7.4.3"在串内无任何依据，属按时间推断版本。DESIGN.md §3.5 已有"不推断版本"规则，本次是个案违反，非系统性。
3. **正文内自证的 high**：PS-23827-2（正文自述绕法有效）与 PS-24018-2（正文复现演示绕法有效）均以正文自述为 high 依据，与"提问者明确回复解决了"的跟帖确认在证据强度上不同；规则可考虑区分"正文自述"与"跟帖确认"，或维持现状。本次未改动。

## 改动前后计数
- 改动前：high 47 / medium 16 / low 0，共 63 条。
- 改动后：high 47 / medium 16 / low 0，共 63 条。
- 改动条数：10 条记录（内容修正 5 条，来源修正 7 条，其中 PS-23968-1 与 PS-23899-2 各兼两类；按类型计：内容修正 5、来源修正 7、置信度升降 0）。无增删记录，record_id / issue_number / issue_url / labels / closed_at 未动。
