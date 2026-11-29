# Batch 12 复核报告（第二遍核查）

- 批次文件：`data/knowledge_full_batch_12.json`（74 条记录，42 个有记录 issue + 8 个零记录 issue）
- 唯一事实来源：`data/api_slices/slice_12.json`（50 个 issue）
- 复核日期：2026-11-27
- 复核方式：74 条记录逐条对照讨论串原文；全部来源 URL / 作者 / author_association / labels 程序化校验；`data/comment_reactions.json` 按评论 URL 核查点赞；8 个零记录 issue 逐个通读讨论串。

## 改动前后计数

| 置信度 | 改前 | 改后 |
|---|---|---|
| high | 63 | 62 |
| medium | 11 | 12 |
| low | 0 | 0 |

| status | 改前 | 改后 |
|---|---|---|
| resolved | 13 | 12 |
| known_limitation | 21 | 22 |
| workaround_available | 18 | 18 |
| by_design | 16 | 16 |
| not_planned | 6 | 6 |

- 复核记录数：74；改动记录数：15（内容修正 5 条、置信度降级 1 条、状态修正 1 条、来源补全 9 条，其中 PS-21262-3 内容与来源各算一次，合计改动条数按记录计为 15）。
- 未改动记录数：59。

## 改动清单

### 1. PS-21293-1（#21293，root_cause）——置信度 high → medium
- 改了什么：`confidence` high → medium；`confidence_reason` 重写。
- 改前：`Maintainer SteveL-MSFT identified the root cause.`
- 改后：`Maintainer SteveL-MSFT's root-cause identification is tentative ('Seems like double-wide characters aren't being taken into account when calculating width'); no maintainer confirmed the mechanism definitively, so medium, not high.`
- 为什么：唯一的根因依据是 SteveL-MSFT 的一句话评论，措辞为试探性的 "Seems like…"；按校准尺度，措辞试探的留言一律不升 high。本批内已有同类先例：PS-21312-2 因 iSazonov 的 "I guess that's why we're getting weird results" 而评 medium。summary/detail 不变（detail 已原样引用 "Seems like"）。
- 依据：https://github.com/PowerShell/PowerShell/issues/21293#issuecomment-1977111132

### 2. PS-21267-1（#21267，root_cause）——状态 resolved → known_limitation，detail 措辞修正
- 改了什么：`status` resolved → known_limitation；detail 两处。
- 改前 detail 句 1：`Reporter 237dmitry noted the regression returned in preview.2 (it had appeared in preview.1).`
- 改后 detail 句 1：`Reporter 237dmitry noted the regression had returned in the preview builds.`
- 改前 detail 末尾：无；改后追加：`No fix was confirmed in the thread, and the issue was closed as external, so this is recorded as a known limitation rather than resolved.`
- 为什么：(a) 状态：WG 只是 "believe that this is being fixed in the current .NET preview"，线程内无任何修复确认，issue 是 bot 以 external 为由 housekeeping 关闭的；按"状态看问题本身是否已修复"，resolved 言过其实。(b) 措辞：报告者原评论只有一句 "Returned on preview.1"，原 detail 把它解读为"在 preview.2 回归（曾出现在 preview.1）"属于过度解读，改为中性表述。
- 依据：https://github.com/PowerShell/PowerShell/issues/21267#issuecomment-2010564472（WG 表态）；https://github.com/PowerShell/PowerShell/issues/21267#issuecomment-1960888432（报告者原评论）

### 3. PS-21316-1（#21316，design_decision）——日期笔误
- 改了什么：detail 中一处日期。
- 改前：`the November 2026-11-06 decision supersedes that expectation.`
- 改后：`the 2024-11-06 decision supersedes that expectation.`
- 为什么："November 2026-11-06" 是拼贴错误；该 maintainer 评论发表于 2024-11-06，issue closed_at 亦为 2024-11-06。
- 依据：https://github.com/PowerShell/PowerShell/issues/21316#issuecomment-2460288546

### 4. PS-21314-1（#21314，workaround）——跨 issue 事实串位
- 改了什么：detail 中一句。
- 改前：`Note the issue itself was closed as a duplicate of #21315, and mklement0 could not reproduce the reported "listbox doesn't show" problem in either Windows PowerShell or PowerShell 7.4.1/7.5.0-preview.2; the reporter never confirmed whether the activation workaround helped.`
- 改后：`Note the issue itself was closed as a duplicate of #21315, where mklement0 ran the reporter's code in Windows PowerShell and PowerShell 7.4.1/7.5.0-preview.2 and could not reproduce the problem; the reporter never confirmed whether the activation workaround helped.`
- 为什么：在 #21314 的讨论串里 mklement0 只说过"所贴代码永远不会显示 listbox"并要求提供最小复现；"在 WinPS 与 7.4.1/7.5.0-preview.2 均无法复现"这句话实际出自重复 issue #21315。原 detail 把 #21315 的事实安到了 #21314 头上。
- 依据：https://github.com/PowerShell/PowerShell/issues/21315#issuecomment-1984169575（#21315 中无法复现）；https://github.com/PowerShell/PowerShell/issues/21314#issuecomment-1983734240（#21314 中仅有 activation 提示）

### 5. PS-21369-2（#21369，workaround）——代码引用失真
- 改了什么：summary 与 detail 中的同一行代码，分隔符 `"-"` → `"@"`。
- 改前：`[string]::Join("-", [string[]] $s, [int] ($s.Length - $x), [int] $x)`
- 改后：`[string]::Join("@", [string[]] $s, [int] ($s.Length - $x), [int] $x)`
- 为什么：所引 mklement0 评论原文就是 `"@"` 分隔符；记录把它换成了报告者复现代码里的 `"-"`，属于对引用代码的无声改写。分隔符虽不影响"逐个强转参数"的要点，但代码须保留原文。
- 依据：https://github.com/PowerShell/PowerShell/issues/21369#issuecomment-2018332008

### 6. PS-21347-1（#21347，answer）——未经证实的版本说法弱化
- 改了什么：summary 一处。
- 改前：`negative values were rejected starting in 7.4 (PR #19715)`
- 改后：`negative values were rejected after the change in PR #19715`
- 为什么："starting in 7.4" 在所引评论与正文中均无直接依据（MartinGC94 只说改动在 PR #19715，报告者环境是 7.4.1）；按"不编造版本号"改为仅陈述有来源支撑的说法。
- 依据：https://github.com/PowerShell/PowerShell/issues/21347#issuecomment-2000418545

### 7. PS-21262-3（#21262，troubleshooting）——补记遗漏的诊断建议
- 改了什么：detail 追加一句，并补 2 条来源。
- 追加：`rhubarb-geek-nz also suggested trying the equivalent PowerShell on Linux (docker/WSL); jborean93 confirmed .NET links against OpenSSL on non-Windows.`
- 为什么：该诊断建议在讨论串末尾，原记录只收了 Test-Tls 与 openssl/keytool 两条，漏了这一条。
- 依据：https://github.com/PowerShell/PowerShell/issues/21262#issuecomment-1968790908；https://github.com/PowerShell/PowerShell/issues/21262#issuecomment-1969612305

### 8. 来源补全（8 条记录，各补 1 条来源；内容未动）
抽取时引用了正文或某条评论的内容，但 sources 里没有对应的 URL，按"正文来源用 issue URL"补齐（全库已有 175 条裸 issue URL 来源，此做法符合既往惯例）：

| 记录 | 补的来源 | 补的原因 |
|---|---|---|
| PS-21286-2 | issue URL（NathanJepson, NONE）https://github.com/PowerShell/PowerShell/issues/21286 | summary/detail 中 "XmlConvert.ToBoolean 只接受小写"与报错文本出自正文 Get-Error 输出 |
| PS-21295-2 | issue URL（farag2, NONE）https://github.com/PowerShell/PowerShell/issues/21295 | `Import-Module -Name DISM -UseWindowsPowerShell` 绕法出自正文 |
| PS-21319-1 | issue URL（jalkire, NONE）https://github.com/PowerShell/PowerShell/issues/21319 | detail 中"报告者在正文中提到的 workaround（先设 $env:PSModulePath）"出自正文 |
| PS-21300-1 | issue URL（mklement0, CONTRIBUTOR）https://github.com/PowerShell/PowerShell/issues/21300 | 复现细节（fontdrvhost、7.4.1/7.5.0-preview.2、WinPS 对照输出）出自正文 |
| PS-21312-3 | issue URL（AaronMargosis, NONE）https://github.com/PowerShell/PowerShell/issues/21312 | `Get-Service -Name Browser \| Set-Service -StartupType Disabled` 会误禁 bowser.sys 驱动的警示出自正文 |
| PS-21322-3 | https://github.com/PowerShell/PowerShell/issues/21322#issuecomment-1986961818（mklement0, CONTRIBUTOR） | summary 中 "#9348（附 RFC PowerShell-RFC#167）"的 RFC 部分只出现在这条评论里，原只引了 1993349157 |
| PS-21338-2 | https://github.com/PowerShell/PowerShell/issues/21338#issuecomment-2042227611（kartonrad, NONE） | summary 中"trailing commas 亦被拒绝"出自该评论（Windows Terminal 输出的带尾随逗号 JSON），原两条来源均未提及 |
| PS-21370-2 | https://github.com/PowerShell/PowerShell/issues/21370#issuecomment-2020266352（jhoneill, NONE） | detail 转述了 jhoneill 关于"gap 由代码另一部分管理、Format-Table 通用改进工作量更大"的评论，原只引了 237dmitry 的评论 |

## 未改动的结论（59 条）

- 全部 74 条记录的来源 URL、作者、author_association、labels 已程序化校验：无失效 URL、无作者/身份错配、无 bot 来源、无跨 issue 引用；`record_id` 唯一、14 字段齐全、`sources` 非空。
- 其余 59 条逐条对照原文后确认无误，包括：PS-21262-1/2（jborean93 的 ECDSA 复现与 CipherSuitesPolicy 限制）、PS-21284-1/21285-1（AZL 3.0 发布确认）、PS-21286-1/3（报告者验证的 `'true'` 绕法与 ConfigCI 路由）、PS-21289-1/2、PS-21290-1/2/3（报告者的适用性质疑已如实记入）、PS-21291-1/2/3（WG by design 决定与 splatting 机理）、PS-21292-1/2、PS-21293-2（iSazonov 的"近期无修复计划"+ 社区 PR #26185 状态）、PS-21295-1、PS-21296-1/21317-1/21318-1（Alpine 3.18/3.19 决定；#21318 的"4/5 条评论"备注经 `total_comments=5` 核实属实）、PS-21299-1/2（jhoneill 的 switch 解释，medium 恰当）、PS-21300-1（PR #21302）、PS-21301-1/2、PS-21307-1、PS-21308-1/2（Won't Fix 闭环，-2 的 medium 理由与"线程内无 maintainer 表态"相符）、PS-21312-1/2/3、PS-21319-1（In-PR 标签下 resolved 保留，见下）、PS-21322-1/2、PS-21324-1/2、PS-21327-1（sdwheeler 确认）、PS-21329-1/2（Get-CommandOrigin 代码与原文逐字一致）、PS-21338-1/2/3、PS-21339-1、PS-21340-1、PS-21341-1/2/3、PS-21342-1、PS-21345-1/2、PS-21346-1/2、PS-21347-1（除第 6 项外）、PS-21351-1（SteveL "probably makes sense" 的试探性表述评 medium 恰当）、PS-21354-1/2、PS-21357-1、PS-21362-1、PS-21367-1/2（In-PR 标签下 resolved 保留，见下）、PS-21369-1、PS-21370-1。
- 同一 issue 内两条 high 记录结论矛盾：未发现。逐一核对的多记录 issue（21262、21267、21286、21289、21290、21291、21293、21295、21299、21301、21308、21312、21322、21324、21327、21329、21338、21341、21345、21346、21354、21367、21369、21370）内部结论一致；有分歧处（#21290 报告者质疑、#21291/#21341 报告者反对 WG 决定、#21308 的 PR 未被接受）均已在 detail 中注明。
- 点赞复核：本批全部来源评论在 `data/comment_reactions.json` 中 +1 均 < 3，无一达到 +1 ≥ 5 的升级门槛，故无 reactions 驱动的置信度升级；11 条 medium 记录亦无一满足"单一来源 +1 ≥ 5 + 内容实质 + 有确认"三条。
- 状态备注（未改动、提请主审注意）：PS-21319-1 与 PS-21367-1 的 resolved 均无线程内合并/修复确认，仅凭 In-PR 标签 + 闭环推断。PS-21267-1 同类情形已改为 known_limitation；这两条因有 In-PR 标签（修复 PR 存在过的信号）而保留 resolved，但规则层宜明确"In-PR 标签 + 关闭是否等于 resolved"，否则下一批仍会摇摆。

## 零记录 issue 抽查结果（8 个，问题数 1 个存疑）

| issue | verdict |
|---|---|
| #21273 右数字键盘无法输入 | 合理：仅 bot 反馈帖 + 报告者贴出 microsoft/terminal#16654 链接，无任何知识内容。 |
| #21275 并行 Test-Connection Ctrl-C 报 NullReferenceException | 合理：除 bot stale 通知外零人类评论，只有未验证的复现报告。 |
| #21287 hashtable 行为不一致 | 合理：rhubarb-geek-nz（NONE）复现失败、报告者自查确认确为 Hashtable，无结论；仅为个案排查请求。 |
| #21315 ListBox 在 7.4.1 不显示 | 合理：mklement0 在 WinPS 与 7.4.1/7.5.0-preview.2 均无法复现，报告者未提供可用信息，无可抽取结论。（其间关于首个 `.Add()` 疑似 UTF-8 无 BOM 的随口备注过于附带，不构成记录。） |
| #21359 申请加入 Engine WG | 合理：WG 成员申请，除 bot 外零评论，无 PowerShell 知识。 |
| #21360 申请加入 Cmdlets WG | 合理：SteveL-MSFT 仅回复 WG 欢迎加入，属流程性内容，无 PowerShell 知识。 |
| #21365 Windows Terminal 渲染问题 | 合理：报告者自认非 bug、属终端设置问题，无人回答，无结论。 |
| #21366 New-LocalUser 应支持 -GeneratePassword | 存疑（见"疑似漏掉的知识"第 1 条）：mklement0 的路由指引与已入库的 PS-21329-1/PS-21362-1 完全同款，但该 issue 带 Issue-Enhancement 标签，按规则 answer 类型禁抽；是否改以 known_limitation 抽取，提请主审定夺。 |

## 疑似漏掉的知识清单（均未自行补录）

1. **#21366（零记录，存疑）**：mklement0 指出 `New-LocalUser` 来自 `Microsoft.PowerShell.LocalAccounts` 模块、不在本仓库维护，应走 Windows Feedback Hub（https://github.com/PowerShell/PowerShell/issues/21366#issuecomment-2016596633）。与 PS-21286-3、PS-21329-1、PS-21362-1 的路由指引同款。唯一障碍是该 issue 带 `Issue-Enhancement` 标签，answer 类型禁抽；可考虑以 known_limitation 形式抽取（"该功能无法在本仓库实现，因模块属外部"），或维持零记录。请主审定夺。
2. **#21322（已有 3 条记录，边缘）**：mklement0 给出了一段检测本机 ICU 库版本的 Add-Type 代码（`GetICUVersion`），可作 troubleshooting 记录；但属小众诊断片段，且同一 issue 已有 3 条记录，是否值得单立一条请主审定夺。来源：https://github.com/PowerShell/PowerShell/issues/21322#issuecomment-1989774729
3. **#21338（已有 3 条记录，边缘）**：237dmitry 建议"换引号字符"（用双引号包裹 JSON），报告者回复"最终也得出了同样结论"，属已确认的直接绕法；但内容过于琐碎，且主线知识（Test-Json 严格化）已覆盖，未立独立记录。来源：https://github.com/PowerShell/PowerShell/issues/21338#issuecomment-1994392910
4. **#21319（已有 1 条记录，说明）**：报告者在正文中给出的 `$env:PSModulePath` workaround 已在 PS-21319-1 的 detail 中提及，但因线程内无人验证其有效，未立独立 workaround 记录，处理恰当。
5. **#21370（已有 2 条记录，说明）**：trackd（CONTRIBUTOR）提供的 ConvertTo-TableFormat gist / Format-Table 对象解析方案未经验证，属备选思路，未立记录，处理恰当。
6. **#21367（已有 2 条记录，说明）**：mklement0 的 Join-PathBetter 概念验证函数是修复方案原型而非用户绕法，未立记录，处理恰当。

## 系统性错误（供规则层修正，不要只改单条）

1. **正文内容常被引用却不列为来源**：8 条记录的 detail/summary 引用了 issue 正文（报错输出、复现细节、绕法、警示）却只列评论来源。本批已逐条补上 issue URL 来源；抽取层应规定：凡 detail 叙述了正文事实，必须把 issue URL 列入 sources。
2. **"resolved" 的判定口径不统一**：PS-21267-1 凭 WG"相信正在修"就标 resolved（已改）；PS-21319-1/PS-21367-1 凭 In-PR 标签 + 关闭标 resolved（保留）。建议规则层明确：resolved 须有线程内修复确认（PR 合并/报告者确认/maintainer 确认修复版本），In-PR 标签本身不等于已修复；或明确 In-PR + 关闭即可算 resolved。
3. **试探性措辞的 maintainer 结论被标 high**：PS-21293-1 的 "Seems like…"（已改）。同批 PS-21312-2 的 "I guess…" 正确评了 medium，说明规则本身是清楚的，是抽取执行不一致；建议在校验层加一条：confidence_reason 含 "Seems like / I guess / probably" 等试探词时自动提示复核。
4. **跨 issue 事实串位**：PS-21314-1 把重复 issue #21315 中的无法复现写进了 #21314（已改）。抽取时引用"另一 issue 的讨论"须注明出处 issue 号，不得默认归属本 issue。
5. **代码引用被无声改写**：PS-21369-2 把 mklement0 代码中的 `"@"` 换成报告者代码中的 `"-"`（已改）。代码/命令必须逐字保留原文，改写分隔符、变量名亦属失真。

## 程序校验

跑程序校验通过：`record_id` 唯一（74 条）、每条 14 字段齐全、`sources` 均非空、无 bot 来源、全部来源 URL 在 slice_12 中存在且作者/身份一致；`record_id`、`issue_number`、`issue_url`、`labels`、`closed_at` 五字段未动。改动记录 15 条（见上）。
