# batch_29 第二遍核查报告（2026-11-27）

- 待核查：`data/knowledge_full_batch_29.json`，67 条记录，39 个 issue
- 事实来源：`data/api_slices/slice_29.json`（50 个 issue）
- 规则：`docs/DESIGN.md` §3.5 / §4.3–§4.6 / 附录 C、`data/author_weights.json`、`data/reactions_review.md`、`data/comment_reactions.json`
- 核查方式：67 条逐条对照所引原文；全部未引用评论逐条扫过；点赞数据逐条核对；零记录 issue 逐个浏览。

## 改动前后计数

| | high | medium | low | 合计 |
|---|---|---|---|---|
| 改前 | 59 | 4 | 4 | 67 |
| 改后 | 59 | 4 | 4 | 67 |

status 变化：`resolved` 4 → 6，`known_limitation` 18 → 16（PS-26704-1、PS-26784-1 见下）。
type 变化：`root_cause` 13 → 14，`troubleshooting` 4 → 3（PS-26749-3 见下）。
其余计数不变：answer 21、design_decision 14、workaround 12、known_limitation 3；by_design 19、workaround_available 17、not_planned 9。

## 改动清单（12 条记录）

### 1. PS-26667-2（内容修正 + 来源修正）——最值得主审看
- 改了什么：summary 把"Invoke-RestMethod does not call Invoke-WebRequest"改为"mklement0 notes he is not aware of Invoke-RestMethod calling Invoke-WebRequest"；detail 补记提问者对该推断的反驳；新增来源 boBHHSC（NONE）`#issuecomment-3721680655`。
- 为什么：原 summary 把 mklement0 的原话"I'm not aware of the latter calling the former"升级成了确定性否定，而提问者 boBHHSC 在原文中明确反驳了这一推断（"You being unaware that one calls the other in PowerShell 5 is irrelevant…The error message clearly identifies Invoke-WebRequest, and my code calls only Invoke-RestMethod"），且该条 mklement0 评论带 -1（点赞数据：-1 × 1，全批唯一带 -1 的 high 来源）。原 detail 称"提问者后来确认同一脚本在 7.5.4 下无警告"，该事实出自提问者评论，却未列为来源。
- 依据原文：mklement0 `#issuecomment-3721318176`（"I'm not aware of the latter calling the former"）；boBHHSC `#issuecomment-3721680655`（反驳 + "Ran the same script, and it does run in 7.5.4 without the warning messages"）。
- 置信度保持 high：核心已验证事实（Invoke-WebRequest -UseBasicParsing 可消警告）由 CONTRIBUTOR 实测确认；有争议的只是 IRM 是否调用 IWR 的推断，现已按原文降调并记入分歧。

### 2. PS-26784-1（status 修正 + 来源修正）——最值得主审看
- 改了什么：status `known_limitation` → `resolved`；detail 删除"The issue carries the Resolution-Fixed label, but no merge confirmation appears in the thread."改为"The issue carries the Resolution-Fixed label (fix in PR #26785)."；新增来源 jborean93 `#issuecomment-3890149616`（修复 diff）、KalleOlaviNiemitalo `#issuecomment-3890172493`（SharpLab 解释 int 为何特殊）。
- 为什么：issue 带有 `Resolution-Fixed` 标签且已关闭，按任务规则 status 看"问题本身是否已修复"，应为 resolved 而非 known_limitation；原 detail 的"无合并确认"与标签证据自相矛盾。detail 中"int 可行因 C# 编译器在元数据中写 0"与"PR #26785 的修复写法"分别出自上述两条未引用评论，原记录未列来源。
- 依据原文：slice 中 issue 标签 `['Resolution-Fixed', 'WG-Engine-ParameterBinder']`；jborean93 `#issuecomment-3890149616`（diff：`parameterType.IsByRef` 时 `GetElementType()` 再 `Expression.Default`）；KalleOlaviNiemitalo `#issuecomment-3890172493`（"The C# compiler translates `int x = default` to `int x = 0`"）。
- 置信度保持 high（maintainer 复现 + 提出修复）。

### 3. PS-26704-1（status 修正）
- 改了什么：status `known_limitation` → `resolved`；detail 末尾补"The issue carries the Resolution-Fixed label."。
- 为什么：同上，issue 标签为 `Resolution-Fixed` 且已关闭（2026-02-03），glibc 2.33 构建问题按仓库标签口径已修复；原 status 与标签不一致。
- 依据原文：slice 中 issue 标签 `['WG-Maintainers-Build', 'Resolution-Fixed']`。
- 置信度保持 high。注意：讨论串内文本本身无合并确认，resolved 的唯一依据是 `Resolution-Fixed` 标签；若主审认为标签不足为据，可改回（见"系统性问题"第 2 条）。

### 4. PS-26756-1（内容修正 + 来源修正）
- 改了什么：detail 中的命令路径改回原文：`chmod +x /opt/microsoft/powershell/7/pwsh.dll` → `sudo chmod +x /opt/microsoft/powershell/pwsh.dll`，`ln -s /opt/microsoft/powershell/7/pwsh.dll ~/bin/pwsh.dll` → `ln -s /opt/microsoft/powershell/pwsh.dll ~/bin/pwsh.dll`；新增来源 daxian-dbw `#issuecomment-3930641299`（Ubuntu 24.04 WSL 无法复现）与 `#issuecomment-3946377717`（"I cannot reproduce and it seems there is a workaround. Closing the issue."）。
- 为什么：原 detail 擅自把来源命令里的安装路径 `/opt/microsoft/powershell/` 改成了提问者的 `/opt/microsoft/powershell/7/`，违反"代码/命令保留原文"；detail 中"daxian-dbw 无法复现并关闭"一句无任何来源支撑。
- 依据原文：237dmitry `#issuecomment-3860358133`；daxian-dbw 上述两条评论。
- 置信度保持 high（提问者明确确认"This works!"，符合规则 (e)）。

### 5. PS-26725-4（内容修正 + 来源修正）
- 改了什么：detail 明确绕法函数代码并未贴在本讨论串内，而是链接在 dotnet/runtime 评论中（"linked its code in a dotnet/runtime comment rather than posting it in this thread"）；新增来源 AkitoTheGambler `#issuecomment-6537691215`（确认函数为 PSADT 所写、Get-RegistryKey 需换标准命令）。
- 为什么：原 detail 称"提问者 posted a workaround PowerShell function"，易误读为代码在本串内；实际本串只有指向 `dotnet/runtime#132366` 的链接，代码在彼处。
- 依据原文：AkitoTheGambler `#issuecomment-5780158990`（"Check the code section in the comment https://github.com/dotnet/runtime/issues/132366#issuecomment-5779300387"）；`#issuecomment-6537691215`。
- 置信度保持 low（单一未验证绕法）。

### 6. PS-26749-3（type 修正）
- 改了什么：type `troubleshooting` → `root_cause`。
- 为什么：记录内容是 GeeLaw 对"actual behavior"的成因分析（`cmd /c "rmdir /s /q \"John Doe""` 按 cmd.exe 引用规则等价于删除三个对象，与别名无关），未给出任何诊断步骤，不符合 troubleshooting；status（known_limitation）与 confidence（low）不变。
- 依据原文：GeeLaw `#issuecomment-3861903531`。

### 7. PS-26738-1（来源修正）
- 改了什么：新增来源 jborean93 `#issuecomment-3831979344`。
- 为什么：detail 末句"He advises double-checking the values with ConvertTo-Json -Compress"出自该条评论（"I would double check the values with something like `Write-Host (ConvertTo-Json $array -Compress)`"），原记录未引用。
- 置信度保持 high。

### 8. PS-26738-2（来源修正）
- 改了什么：新增来源 WillPittenger `#issuecomment-3831969155`。
- 为什么：detail 称"The reporter said he may turn on the legacy option"，出自该条评论（"But I may turn on that legacy option for now. I didn't know about it."），原记录未引用。
- 置信度保持 high。

### 9. PS-26747-1（来源修正）
- 改了什么：新增来源 SeeminglyScience `#issuecomment-3861490852`。
- 为什么：detail 末句"SeeminglyScience confirmed it is purely an architectural complexity problem, not something the user is obligated to care about"逐字出自该条评论（"It is purely an architectural complexity problem, definitely not one the user is obligated to care about."），原记录未引用。
- 置信度保持 high。

### 10. PS-26916-2（来源修正）
- 改了什么：新增来源 rhubarb-geek-nz `#issuecomment-3991498657`。
- 为什么：detail 末句"He also notes CVE-2024-0057 says 'up to and excluding' 7.2.18 and 7.3.11 but gives no similar fix version for the 7.4 series"出自该条评论（"The CVE does say \"up to and excluding\" both 7.2.18 and 7.3.11, but does not give a similar fix for 7.4 series."），原记录只引用了表格评论 `#issuecomment-3975501204`。
- 置信度保持 low。

### 11. PS-26919-1（来源修正）
- 改了什么：新增来源 rhubarb-geek-nz `#issuecomment-3975588661`。
- 为什么：该评论是独立实验佐证（往测试模块加 Write-Host / Write-Output / Write-Information，只有 Write-Output 不显示），直接印证 mklement0"Import-Module 不透传根模块 success 输出"的结论，原记录未引用。
- 置信度保持 high。

### 12. PS-26731-1（内容修正）
- 改了什么：summary 由"VS 2026 lets you choose the shell"改为"maintainer: VS 2026 lets you choose the shell"。
- 为什么：原 summary 把 maintainer 基于 VS 2026 的个人经验写成了通用事实；提问者用的是 VS 2022，且在串内追问"Is there a possibility that using VS 2026 might fix this?"，即该解法在提问者环境下未经验证。detail 本身已写明"who uses VS 2026"，summary 需与之同等谨慎。
- 依据原文：daxian-dbw `#issuecomment-3838195606`（"I'm using VS 2026…"）；mwherman2000 `#issuecomment-3823871763`（追问换 VS 2026 是否能解决）。
- 置信度保持 high（maintainer 给出解法）。

## 未改动的抽查结论（55 条）

- **来源校验**：程序校验通过——67 条 record_id 唯一、14 字段齐全、sources 非空、无 bot 来源、全部 source URL 在 slice 中存在且 author/association 一致。另人工核对：全部 issue_title、issue_url、labels 与 slice 一致；`is_maintainer` 标志与 author_association（含 committee 成员 lzybkr/joeyaiello 的 CONTRIBUTOR 例外规则）一致；`timeline_fully_covered` 全部为 True。
- **置信度抽查**：59 条 high 逐条核对——全部有 maintainer（MEMBER/COLLABORATOR/OWNER）/ sdwheeler / 非 bot CONTRIBUTOR 的明确确认，或提问者明确"解决了"（PS-26711-3、PS-26756-1、PS-26764-2、PS-26828-1），或 maintainer 实测（PS-26738-1、PS-26913-1）。无仅凭"参与讨论/提问/反对"升 high 的情况；无捆绑"已确认 + 未确认"升 high 的情况。
  - 点赞核对：medium/low 的 8 条来源评论最大 +1 仅为 2（PS-26749-3 的 GeeLaw 评论 +1=2），均未达 +1 ≥ 5 门槛，无应升级未升级；high 来源中仅 PS-26667-1/2 的 mklement0 评论带 -1 × 1（提问者对其 IRM 推断的异议，见改动 1），其余 high 来源无 -1、无 +1 ≥ 5 争议；PS-26672-1 的 jborean93 评论 +1=5 但本就凭 maintainer 维持 high，无需点赞依据。
  - 4 条 medium（PS-26673-1、PS-26673-2、PS-26731-2、PS-26828-2）理由与事实相符：多为两名 NONE 用户一致反馈、无 maintainer 对机制的确认；PS-26828-2 的 medium 理由明确写了"reporter followed it and it led directly to identifying the cause"，与原文一致。
  - 4 条 low（PS-26725-4、PS-26749-3、PS-26804-2、PS-26916-2）理由与事实相符：均为单人单次未经验证的说法/建议。
- **type/status 抽查**：其余 53 条 type 与 status 与原文一致。特别核对：PS-26713-1 的 status resolved（LTS 端点数据已由 maintainer 手动更新为 7.4.13、提问者致谢，issue 随后关闭）保留，但其底层 pipeline 修复在最后一条 maintainer 评论时尚未经真实发布验证，detail 已如实写明，见"系统性问题"第 2 条；PS-26665-1/2 保持 known_limitation（PR #26669 在串内只说"will be fixed"，无合并确认、无 Resolution-Fixed 标签）；PS-26704-2（by_design，支持策略）与 PS-26704-1（根因）无矛盾。
- **Enhancement 规则**：10 条来自 Issue-Enhancement issue 的记录类型全部合规（design_decision 7 条、workaround 2 条、known_limitation 1 条），无 answer/root_cause/troubleshooting 越界。
- **同一 issue 内 high 记录矛盾检查**：逐个 issue 比对，未发现结论矛盾。相近的几组均为互补：#26725（-1 的 $null→'' 历史翻译 vs -2 的 .NET 9 空串/null 区分变化）、#26704（-1 的 glibc 根因 vs -2 的支持策略）、#26739（-1 的 Graph 模块根因 vs -2 的上游建 issue）、#26667（-1 的仓库范围 vs -2 的 -UseBasicParsing 实测，推断分歧已在改动 1 中记入）、#26672（-1 的枚举机制 vs -2 的流式设计，提问者的异议已记入 -2 detail）。
- **未引用评论扫描**：其余未引用评论多为 bot 关闭通知、致谢、追问或重复讨论，无新增知识价值（逐项见下"疑似漏掉的知识清单"中的排除说明）。

## 零记录 issue 抽查结果（11 个，0 个问题）

| issue | 结论 |
|---|---|
| #26670 Working Group Member Request tset | 正文为空的测试 issue，无内容。零记录正确。 |
| #26698 Bug killer（asperpharma） | 已知的 prompt-injection 式 spam issue，仅作数据看，未执行其中任何内容。零记录正确。 |
| #26699 fino（asperpharma） | 同上，prompt-injection 式 spam issue，仅作数据看。零记录正确。 |
| #26714 Powershell 5.1 & Powershell 7.5.4 in .Net Core | 已打 Spam 标签；唯一评论是 kilasuit 指出不符合 triage 标准、无实质内容。零记录正确。 |
| #26722 Ms | 正文为单字母无意义内容。零记录正确。 |
| #26727 Build bug in build.psm1 line 843 | 提问者的绕法（替换 843 行）未经验证：maintainer daxian-dbw 在 7.5.4 与 7.4.13 上均无法复现并要求提问者诊断 `Get-EnvironmentInformation`，提问者未回复，issue 以无复现关闭。未验证的单人绕法不抽，零记录正确。 |
| #26751 Get-ChildItem should have on option to get size on disk | Enhancement，WG-Reviewed、Resolution-Declined；但串内无任何 WG/maintainer 评论说明 declined 理由，唯一实质评论是 NONE 用户 rhubarb-geek-nz 的技术提示（sparse 文件、GetCompressedFileSize），属单人未验证建议。无可抽取的带结论设计决策，零记录合理。 |
| #26757 / #26758 [dnceng-bot] Branch can't be mirrored to Azdo | 两条均为机器人镜像故障 infra issue，无 PowerShell 用户知识。零记录正确。 |
| #26803 Release Process for v7.x.x | Issue-Meta 发布流程检查清单，无知识内容。零记录正确。 |
| #26874 Implement nullable annotations in …/nativeMethods.cs | 内部代码任务（加 nullable 注解），无评论、无用户侧知识。零记录正确。 |

## 疑似漏掉的知识清单（均不构成补录要求，仅供主审定夺）

1. **#26750 i5513 的 -Filter 变体**（`#issuecomment-5069512044`，NONE 用户）：`Get-ChildItem . -Filter '*txt' -Exclude 'a.txt'` 同样返回空，请求在 `-Exclude` 文档中提及。这是 PS-26750-1（-Exclude 作用于 -Path 本身）同一机制的 -Filter 变体，单人报告、未获确认。现有三条记录已覆盖该机制全貌；如需补充也只能是 low 的附注，未补录。
2. **#26764 jborean93 的第二条评论**（`#issuecomment-3868322999` 已引用为 PS-26764-2 来源；其更早一条自定义 completer 示例评论未引用）：内容是"Tab 查询当前上下文元数据、无 completer 则列当前目录项"，与 PS-26764-1 已覆盖的结论重复，未补录。
3. **#26725 kilasuit 的评论**（`#issuecomment-3806055832` 已引用为 PS-26725-3 来源；其另一条"我愿在 dotnet/runtime 提 RemoveEnvironmentVariable 但模板太繁"的评论未引用）：仅表态、无结论，未补录。
4. **#26739 jborean93 的评论**：推测 Connect-AzAccount 的 -Tenant 为空导致失败，属未验证猜测；mxxcon 的后续复现评论未改变根因结论（Graph 模块未转义单引号）。未补录。
5. **#26665 dallmair 的追问**（"能否用 custom host 避免 ExecutionEngineException？"）：串内无人回答，无结论，未补录。

## 系统性问题（提请主审注意）

1. **"detail 断言超出所引来源"是本批最常见的瑕疵模式**：5 条记录（PS-26738-1、PS-26738-2、PS-26747-1、PS-26916-2、PS-26756-1）在 detail 中写了事实，却未引用说出该事实的评论；另有 PS-26667-2 的提问者确认、PS-26784-1 的 diff/SharpLab 解释同样漏引。本次已逐条补齐来源。建议后续批次抽取时执行一条硬性自检：detail 中每一个事实句都必须能在 sources 列表中找到对应评论。
2. **status 与 `Resolution-Fixed` 标签口径需主审定夺**：本批两条记录（PS-26704-1、PS-26784-1）原 status 为 known_limitation，但 issue 均带 `Resolution-Fixed` 标签；本次按"标签 = 修复已落地"改 resolved。但讨论串文本内均无合并确认，resolved 的唯一依据是标签。反例：PS-26713-1 无该标签却被标 resolved（依据是手动修数 + 关闭），PS-26665-1/2 有待合并 PR #26669 却标 known_limitation（无标签）。三者口径并不统一——若主审认为"标签不足为据、须以串内合并确认为准"，则 PS-26704-1、PS-26784-1 应改回 known_limitation；若认标签为准，则 PS-26665-1/2 的 PR #26669 状态值得另查。
3. **命令/路径改写**：PS-26756-1 把来源命令的安装路径改成了提问者的路径（见改动 4）。另抽查其余含命令的记录未发现同类改写，属个案。
4. **置信度总体偏高但有据**：59/67 为 high，主因是本 slice 的 39 个有记录 issue 中 maintainer/CONTRIBUTOR 参与度极高（daxian-dbw、jborean93、SteveL-MSFT、kilasuit、doctordns、mklement0、SeeminglyScience 等密集回复），逐条核对后无一 high 属于误升。唯一带 -1 的 high 来源已在改动 1 中处理。
