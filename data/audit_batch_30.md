# batch_30 第二遍复核报告（2026-11-27）

## 范围与方法
- 对象：`data/knowledge_full_batch_30.json`，**60 条记录**（37 个 issue 有记录；slice 共 50 个 issue）。
- 唯一事实来源：`data/api_slices/slice_30.json`（全部 50 个 issue 的标题、正文、全部评论，含 author 与 author_association），已逐条通读原文。
- 标准：`docs/DESIGN.md` §3.5、§4.3–§4.6、附录 C；`data/author_weights.json`（maintainer/CONTRIBUTOR/sdwheeler 权重规则）；`data/reactions_review.md`（点赞规则）；校准参照 batch_15 复核报告（`data/reaudit_batch_15.md`）对"仅报告者单方说法"与"正文内分析"的处理口径。
- 点赞核对：本批全部来源评论中，+1 ≥ 3 的仅 2 条（PS-26937-1 的 jborean93 评论 +1=4；PS-26950-2 的 SeeminglyScience 评论 +1=3），均未达 +1 ≥ 5 门槛；无 -1 争议来源。点赞规则不触发任何升降级。
- 同一 issue 内两条 high 记录结论矛盾：**未发现**（逐 issue 核对：#26947、#26950、#27098、#27128、#27129、#27199、#27207、#27208、#27251、#27295 的多 high 记录均为互补的不同侧面，无矛盾）。
- 操作：仅原位修正 8 条记录的 summary/detail/sources/confidence_reason；**不增删记录；不改 record_id、issue_number、issue_url、labels、closed_at；不改 data/knowledge_base.json**。

## 改动清单（8 条；内容修正 6 条、来源修正 2 条、置信度升降 0 条）

| 记录 | 改了什么 | 为什么 / 依据原文 |
|---|---|---|
| PS-26950-3 | detail：把合成的 `New-Variable -Name PSProcessPath -Value ([Environment]::ProcessPath) -Option Constant -Force` 改为 kilasuit 原文 `New-Variable -Name RYPSPath -Value $PSProcessPath -Description 'Current PowerShell Process Path' -Option Constant -Force`；sources 补 MartinGC94 评论；confidence_reason 追加 $PSHOME 来源说明 | 原 detail 的命令是拼合产物，kilasuit 原文（#26950#issuecomment-4064189670）名字是 RYPSPath、值是 $PSProcessPath，从未写过 `[Environment]::ProcessPath` 作值；"代码保留原文"规则。另 detail 中 "$PSHOME gives the directory of the launched process" 出自 MartinGC94（#26950#issuecomment-4026206306），原 sources 未收，补进。置信度 high 不变（mklement0 + kilasuit 确认）。 |
| PS-27058-3 | detail：补入修正后的一行命令原文（garlin-cant-code 的 Get-SecureBootUEFI dbx 正则解析 one-liner，cjee21 认可 "The edited one-liner above should be correct"） | workaround 记录的 detail 只描述了做法、没有给出可执行的命令原文；DESIGN.md 要求 detail 保留关键命令原文。来源：#27058#issuecomment-4316430734（命令）与 #27058#issuecomment-4318181872（cjee21 的 little-endian/排序纠正）。置信度 medium 不变。 |
| PS-27088-1 | detail："Displaying each item apparently requires a per-file network request" 改为 "rhubarb-geek-nz suggested displaying each item may require a per-file network request" | 该说法是 rhubarb-geek-nz 的推测（"It may be that displaying each item on the console requires a network request…"，#27088#issuecomment-4116117817），原文用 "apparently" 表述为近乎事实。WG 结论（rkeithhill "perhaps in the formatting system"）本身未动。置信度 high 不变。 |
| PS-27199-1 | summary："fixed upstream by PowerShell-Native#115" 改为 "expected to be fixed upstream by PowerShell-Native#115" | daxian-dbw 原文是 "#115 should resolve this issue"（#27199#issuecomment-5722744318），且后续评论证实 7.6.6 仍受影响、修复未随包发布；"fixed" 言过其实。detail 已准确引用，此处只改 summary措辞。置信度 high、status workaround_available 不变。 |
| PS-27251-1 | summary/detail：机制表述加 "most likely" 限定；detail "jborean93 verified:" 改为 "jborean93 explains the most likely cause: …; he then verified the .NET-delegate workaround works"；confidence_reason 同步 | jborean93 原文是 "it's most likely that the thread triggering the event delegate is not the same as where the ScriptBlock is bound to"（#27251#issuecomment-4227071061），他验证的是 .NET delegate 绕法有效，而非机制本身。原记录把推测写成已验证的事实。置信度 high 不变（maintainer 的机制解释仍为 high 权重依据）。 |
| PS-27260-2 | detail："The .Trim() variant works for…" 改为 "mklement0 expects the .Trim() variant to handle…" | mklement0 原文是 "I would expect something like the following to work robustly"（#27260#issuecomment-4231894694），未经验证；confidence_reason 本就写明未验证，detail 的 "works" 与之矛盾。置信度 medium 不变。 |
| PS-27295-2 | sources 补 SeeminglyScience 评论 #27295#issuecomment-4299378270 | detail 末句 "winget also lags releases by a bit: it pointed at 7.6.0.0 for a while after 7.6.1 shipped" 出自该评论（"Yep there's a bit of time between when a release occurs and when winget updates. It does now point to 7.6.1"），原 sources 只收了 PATH 顺序那条评论。置信度 high 不变。 |
| PS-27342-1 | summary/detail：把 "The Hyper-V PowerShell module … is not maintained" 改为条件式表述——mklement0 是在**提问**该建议是否属于 Hyper-V 模块（"Does your suggestion pertain to the Hyper-V PowerShell module?"，#27342#issuecomment-4305950630），报告者从未回复确认 | 原记录把 mklement0 的试探性归属写成了既定事实。改后保留路由结论（Feedback Hub、#24299 指引），并注明"报告者从未回复确认该归属"。置信度 high 不变。 |

## 未改动的抽查结论（逐条通读后认为无误，含边界判定）
- **40 条 high 全部核对**：每条的 high 依据均在 sources 内——maintainer（MEMBER/COLLABORATOR）确认、非 bot CONTRIBUTOR 确认、sdwheeler 确认、提问者明确回复"解决了"（PS-27092-1、PS-27207-2、PS-27337-1）、或 WG 结论经 SeeminglyScience/rkeithhill 转述。无一条 high 仅凭点赞、无验证的猜测或 bot 来源。
- **17 条 medium 全部核对**：理由与事实相符。重点边界项：
  - PS-26926-2、PS-26977-2（报告者正文内自行演示的绕法、无他人确认）：按 batch_15 口径（PS-23839-2、PS-23950-1/2 维持 medium 的先例），报告者有演示的单方说法评 medium、不降 low；low 留给无验证的随口建议（如本批 PS-27208-2）与明确不可复现项（PS-27153-1）。保持 medium。
  - PS-27091-1、PS-27343-1/2/3、PS-27344-1/2（jshigetomi/SufficientDaikon 两位 COLLABORATOR 的正文内详细分析、零评论）：**未升 high**。报告者本人正文内的分析是"主张本身"而非独立确认；且 PS-27343-2 的机制在正文内明确标注待验证（"Verify the mechanism" 为第一步）、#27344 的 108309 在 rc.1 是否通过亦为 open verification item。batch_15 的 PS-23993-2（CONTRIBUTOR 提问者正文内精确描述 + 版本对照后升 high）是相反方向的先例，提请主审定夺是否对这 5 条适用同一尺度——若适用，high 40→45、medium 17→12。
  - PS-26977-3（PSTypeConverter/op_Implicit 均失效的阴性结果）：报告者按 SeeminglyScience 建议实测，SeeminglyScience 事先猜中结果；medium 恰当。
  - PS-27058-1（cjee21 + 报告者两位 NONE 用户一致的根因分析）：medium 恰当，无 maintainer 背书。
  - PS-27112-1（mklement0 自我纠正后关闭）：medium 恰当，无独立确认。
  - PS-27251-3（报告者自述的 WPF ConcurrentQueue + DispatcherTimer 方案）：medium 恰当，无他人确认。
- **3 条 low 全部核对**：PS-27153-1（maintainer 无法复现 + 报告者自认非复现，low 正确）；PS-27208-2（两位 NONE 用户的未验证格式文件建议，low 正确）；PS-27253-1（报告者正文内详细分析、零评论，low；其 confidence_reason 已如实说明无确认——与 PS-27343 系列同为正文内分析却一 low 一 medium，属本批内部口径不一致，见"系统性问题"）。
- **类型/status 抽查**：PS-27066-1（hashes.sha256  stale 条目被 maintainer 删除）type=root_cause 偏宽——实为"已修复的发布事故"而非根因分析，但六类中无更贴切者，保留；PS-26994-1（#26994 作为 #14484 的重复项）status=not_planned——#14484 已重开、请求本身未被否决，但枚举中无"duplicate/另处跟踪"值，保留；PS-27094-1 type=troubleshooting（实为 GLIBC 诊断 + 升级 OS 的结论）与 root_cause 之间可两可，保留；PS-27129-2 捆绑 mklement0 已确认的核心机制与 rhubarb-geek-nz（NONE）补充的 trap 作用域解释——后者未被证实也未被反驳，confidence_reason 已明示来源分工，保留 high；PS-27199-2 捆绑 Tadas 的 startup-script 绕法（无人确认）与 anthonyherring 已确认的 .pssc 绕法——核心机制（预加载该 DLL）已确认，保留 high；PS-26947-1 捆绑 SeeminglyScience 已确认的 `-View Base` 与 rhubarb-geek-nz（NONE）建议的 `$adsi.psbase`——后者未被明确确认，confidence_reason 已明示，保留 high。
- **来源校验**：全部 60 条的 sources URL 均在 slice 内真实存在，author 与 author_association 与原文一致；无 bot 来源；`is_maintainer` 标记与 association 一致（MEMBER/COLLABORATOR→True，其余→False，全批 0 处不符）。

## 零记录 issue 抽查（13 个，逐个读过讨论串）
| issue | 结论 |
|---|---|
| #26940 pwsh -c 崩溃 | 合理。237dmitry 无法复现；报告者只说换了个版本、无版本号；mklement0 仅说明该 DLL 通常无问题。无可确认知识。 |
| #26945 export_prioritized_word.php | 合理。信息不足的误报；mklement0 要求按模板重报，doctordns 认为非 PS 问题。 |
| #26965 dnceng-bot 分支合并冲突 | 合理。内部发布流程通知，无知识。 |
| #26976 Copilot instructions | 合理。模板式请求（疑似 bot 生成），无讨论、无知识。 |
| #27065 SDK 7.6.0 $PSVersionTable 错误 | 合理。maintainer 无法复现，报告者自认误报并关闭。 |
| #27067 rc.1 win-x86 zip 哈希不符 | 合理。报告者自认是自己的 Scoop manifest 问题。 |
| #27075 aka.ms pwsh-buildinfo-7-6 无 JSON | 合理。仅报告者一句 "Related to #26713"，无诊断、无确认。 |
| #27262 macOS arm64 PKG 未签名 | 合理。仅 MEMBER 一句 "This is getting fixed!"，无诊断细节。 |
| #27284 Microsoft Update issue report | 合理。低质量模板（2+2=5），doctordns 无法复现，kilasuit 以低于标准关闭。237dmitry 的零宽字符函数猜测未获证实，不成知识。 |
| #27296 "m" | 合理。Spam（ImageMagick 链接），doctordns 问 "Spam?" 后关闭。 |
| #27297 "T" | 合理。Spam（同作者 ImageMagick 链接），无实质内容。 |
| #27325 7.6.1 winget 升级不可用 | 合理。仅 237dmitry 一句质疑前提，无回答。 |
| #27345 模块路径测试失败 | 合理。**与 #27344 正文逐字相同的重复 issue**（同作者、同日），知识已由 #27344 的 PS-27344-1/2 覆盖，不应重复建记录。 |

抽查 13 个，问题 0 个；疑似漏掉的知识：**无**（见下节"疑似漏掉的知识清单"，仅列出两处经判断不构成记录的边缘内容）。

## 疑似漏掉的知识清单
- #26940：报告者称"换了个版本"绕过崩溃，但未说明换到哪个版本、也无人确认——不构成可检索的绕法，未补录。
- #27262：MEMBER 称 PKG 签名问题 "getting fixed"，但无修复细节、版本号或确认——不构成记录，未补录。
- #27345：与 #27344 完全重复，知识已覆盖——未补录（见上表）。
- 其余 37 个有记录 issue 均已覆盖讨论串主要结论；未发现其他应有而没有的记录。

## 系统性问题（请主审注意）
1. **"推测写成事实"的措辞漂移在本批反复出现**（4 条：PS-27088-1、PS-27251-1、PS-27260-2、PS-27342-1，外加 PS-27199-1 的 "fixed" 言过其实）：抽取时把 "It may be"、"most likely"、"I would expect"、"Does your suggestion pertain to…?" 等限定表述去掉了限定词。建议后续批次抽取时对推测性措辞做一次专项检查。
2. **命令/代码未保留原文**（PS-26950-3 合成命令、PS-27058-3 缺 one-liner 原文）：workaround 记录的 detail 应逐字核对代码与原文。
3. **detail 引用了 sources 之外的评论内容**（PS-26950-3 的 $PSHOME、PS-27295-2 的 winget 滞后）：detail 每句话都应能在 sources 内找到出处，否则补 source 或删句。
4. **正文内分析的置信度口径不统一**：同为"报告者正文内详细分析、零评论"，PS-27253-1 评 low，PS-27343-1/2/3 与 PS-27344-1/2 评 medium；且 batch_15 的 PS-23993-2（CONTRIBUTOR 提问者正文内精确描述）曾升 high。本批维持原评级未动，但建议主审统一口径：若按"COLLABORATOR 正文内精确分析可升 high"，则 PS-27343-1/3、PS-27344-1/2（PS-27343-2 因机制待验证除外）应升 high；若按"正文内分析无独立确认一律 medium/low"，则 PS-23993-2 的先例需复核。

## 改动前后计数
- 改前：high 40 / medium 17 / low 3，共 60 条。
- 改后：high 40 / medium 17 / low 3，共 60 条（无置信度变动；type/status 计数亦不变：root_cause 17、workaround 15、answer 14、design_decision 9、known_limitation 3、troubleshooting 2；status：known_limitation 21、workaround_available 17、by_design 12、not_planned 7、resolved 3）。
- 程序校验：record_id 唯一、14 字段齐全、sources 非空、无 bot 来源、全部 source URL 在 slice 内存在且 author/association 一致——**通过（OK, 60 records）**。
