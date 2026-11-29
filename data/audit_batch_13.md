# Batch 13 复核报告（第二遍核查）

- 复核范围：`data/knowledge_full_batch_13.json` 全部 54 条记录（41 个 issue），以及 9 个零记录 issue。
- 唯一事实来源：`data/api_slices/slice_13.json`（另查 `data/comment_reactions.json` 核对 PS-21385-1 的点赞依据）。
- 复核日期：2026-11-27。复核员：第二遍核查（batch_13）。
- 改动：共 6 条记录被修改（内容修正 4 条、置信度降级 1 条、状态修正 1 条与降级同属一条记录，见下）；未增删记录，未改 `record_id`、`issue_number`、`issue_url`、`labels`、`closed_at`。
- 改动后程序校验通过：54 条记录，`record_id` 唯一，14 字段齐全，`sources` 非空，无 bot 来源；全部 source URL 与 author/author_association 均与 slice_13 原文逐一核对无误。

## 改动前后计数

| 置信度 | 改动前 | 改动后 |
|---|---|---|
| high | 45 | 44 |
| medium | 8 | 9 |
| low | 1 | 1 |
| 合计 | 54 | 54 |

| status | 改动前 | 改动后 |
|---|---|---|
| by_design | 18 | 18 |
| resolved | 13 | 12 |
| workaround_available | 12 | 13 |
| not_planned | 8 | 8 |
| known_limitation | 3 | 3 |

类型分布未变：answer 16、design_decision 14、workaround 14、root_cause 10。

## 改动清单

### 1. PS-21386-2（#21386，workaround）——置信度降级 high → medium，status 改为 workaround_available

- **改了什么**：`confidence`: high → medium；`status`: resolved → workaround_available；`confidence_reason` 重写；`detail` 末尾补一句说明；`sources` 增加一条（ reporter 的后续评论）。
- **改前**：confidence_reason 称 "Workaround from maintainer jborean93 (COLLABORATOR), explicitly adopted by the reporter ('I am going to use your first solution')"；detail 称 reporter 采用了 MultipartFormDataContent 方案；status 为 resolved。
- **改后**：confidence_reason 为 "Workaround proposed by maintainer jborean93 (COLLABORATOR) ('I think this should work'), but never verified in-thread: the reporter's 'I am going to use your first solution' referred to jborean93's first-listed option, -InFile — not this multipart approach — and the reporter later reported that re-testing it returned 'No files were received!' from the ShareFile endpoint. Downgraded high -> medium on 2026-11-27 audit: no confirmed verification of the multipart approach in-thread."；detail 末尾补 "Note: the reporter chose jborean93's first-listed option (-InFile) first and later reported it returned 'No files were received!' from the ShareFile endpoint, so the multipart approach remained the untested fallback."；status 改为 workaround_available（问题本身未修复，只有绕过办法）。
- **为什么**：jborean93 的原评论列出两种办法，顺序是 (1) `-InFile`、(2) "Building the multipart object"；reporter 说 "I am going to use your first solution. Way mor robust than building the body myself."——"first solution" 指 -InFile（比"自己拼 body"更稳健的正是 -InFile），不是 multipart 方案。原记录把这句采纳当作 multipart 方案被确认的证据，是误读。且 reporter 随后又报告重测该办法得到 ShareFile 端点返回 "No files were received!"，multipart 方案在串内从未被任何人验证过（jborean93 本人也只说 "I think this should work"）。按校准尺度（仅参与/提议而无人验证不升 high），应降为 medium。
- **依据原文**：
- https://github.com/PowerShell/PowerShell/issues/21386#issuecomment-2023863985（jborean93：两种办法的列表与 "I think this should work"）
- https://github.com/PowerShell/PowerShell/issues/21386#issuecomment-2024692601（reporter："I am going to use your first solution"）
- https://github.com/PowerShell/PowerShell/issues/21386#issuecomment-2024702553（reporter 后续："I just tested again and received: 'ERROR: upload.aspx … No files were received!'"）

### 2. PS-21386-1（#21386，root_cause）——内容修正（detail 与 confidence_reason）

- **改了什么**：`detail` 末句与 `confidence_reason` 重写；`sources` 增加一条（同上 reporter 后续评论）。
- **改前**：detail 称 "The reporter adopted the MultipartFormDataContent solution."；confidence_reason 称 "the reporter confirmed he would use the proposed solution"。
- **改后**：detail 末句为 "The reporter said he would use jborean93's first-listed solution (-InFile), and later reported that re-testing it returned 'No files were received!' from the ShareFile endpoint."；confidence_reason 为 "Root cause diagnosed by maintainer jborean93 (COLLABORATOR); the reporter's 'I am going to use your first solution' referred to the -InFile option, not the multipart approach, so it does not bear on this record."；置信度保持 high（根因诊断本身由 maintainer 做出，不受 reporter 采纳对象影响）。
- **为什么**：同上，"first solution" 是 -InFile，原表述把 reporter 的采纳张冠李戴到 multipart 方案上。
- **依据原文**：同改动 1 的三条 URL。

### 3. PS-21385-1（#21385，workaround）——内容修正（confidence_reason 与 detail）

- **改了什么**：`confidence_reason` 重写；`detail` 末句重写。置信度保持 high。
- **改前**：confidence_reason 称 "confirmed working by multiple reporters … multiple reporters confirmed the workaround works, and the core install sequence carries 6 +1"；detail 末句称 "After the noble repo became available, the advice was to uninstall both packages and reinstall from the noble repository."
- **改后**：confidence_reason 为 "Workaround described and refined by several community users; no maintainer verified it. Reactions review 2026-11-27: upgraded to high per DESIGN.md Appendix C — the core install sequence (dixonwille's comment) carries 6 +1, is substantive, and is self-reported as performed by its author, with corroborating variants by mihailim/alexeikh."；detail 末句为 "After the noble repo became available, the migration advice was to replace jammy/22.04 with noble/24.04 in the sources list, run apt update, then apt upgrade or apt install --reinstall powershell; the older libicu package can then be purged."
- **为什么**：(a) 串内没有多个 reporter 明确说"这个办法对我有效"——briped 只是感谢 dixonwille（且说自己的尝试失败了），mihailim/alexeikh 是各自贴出变体；high 的真实依据是点赞规则：dixonwille 单条评论 +1 = 6（`data/comment_reactions.json` 已核实：`2113021320` total 12，`+1: 6`），内容实质且作者自报已执行（"I just installed libicu72 package before installing powershell"），符合"单一来源评论 +1 ≥ 5、内容实质、自报已验证"。(b) noble 迁移的原话是替换源后 `apt upgrade` 或 `apt install --reinstall powershell`、再 purge 旧 libicu，不是"卸载两个包重装"。
- **依据原文**：
- https://github.com/PowerShell/PowerShell/issues/21385#issuecomment-2113021320（dixonwille 的安装步骤）
- https://github.com/PowerShell/PowerShell/issues/21385#issuecomment-2331282384（mihailim 的变体）
- https://github.com/PowerShell/PowerShell/issues/21385#issuecomment-2435431850（mihailim 的 noble 迁移步骤）
- `data/comment_reactions.json` 中 `2113021320`：`+1: 6`

### 4. PS-21410-1（#21410，answer）——内容修正（summary 去掉无来源的建议）

- **改了什么**：`summary` 删除末句建议。
- **改前**：summary 末句为 "use an explicit check such as [string]::IsNullOrEmpty() if empty strings should also fall through."
- **改后**：summary 在 "This differs from PowerShell's truthiness rules, where '' is falsy in an if condition." 处结束。
- **为什么**：`[string]::IsNullOrEmpty()` 未出现在任何来源中（237dmitry 只给了 `-eq` 演示；reporter 感谢的 rhubarb-geek-nz 的 workaround 评论根本不在抓取到的讨论串里，detail 已如实注明无法核实）。按"summary 只写来源中明确出现的信息"，删除该建议。置信度保持 medium。
- **依据原文**：
- https://github.com/PowerShell/PowerShell/issues/21410#issuecomment-2034113762（237dmitry 的解释）
- https://github.com/PowerShell/PowerShell/issues/21410#issuecomment-2034350318（reporter 感谢 rhubarb-geek-nz 的 workaround，但该评论不在 slice 中）

### 5. PS-21471-1（#21471，root_cause）——内容修正（身份表述收紧）

- **改了什么**：`summary` 与 `confidence_reason` 中对 gregsdennis 的身份表述改写。置信度保持 high。
- **改前**："The JSON Schema library's author (gregsdennis)…" / "author of the JsonSchema.Net library Test-Json uses"。
- **改后**："gregsdennis — who made the change to Test-Json's schema handling, per his own comment —…" / "who made the change to Test-Json's schema handling (per his own comment)"。
- **为什么**："JsonSchema.Net 作者"这一身份在 slice_13 内无法验证（唯一事实来源限定为 slice），串内可验证的只是他本人说 "I brought this up when I was making this change"。改为串内可验证的表述；结论本身（Test-Json 原样输出各分支错误）不受影响，high 依据（CONTRIBUTOR 的实质解释 + 评估输出）不变。
- **依据原文**：
- https://github.com/PowerShell/PowerShell/issues/21471#issuecomment-2471797205（gregsdennis："I brought this up when I was making this change"）
- https://github.com/PowerShell/PowerShell/issues/21471#issuecomment-2054225097（评估输出示例）

### 6. PS-21402-1（#21402，root_cause）——内容修正（去掉串内无法验证的旁注）

- **改了什么**：`detail` 中一句旁注改写。
- **改前**："Related: #4217 (original report, closed for inactivity) and #16480."
- **改后**："Related: #4217 (original report) and #16480."
- **为什么**："closed for inactivity"是 #4217 的关闭状态，在 slice_13 内无法验证（rkeithhill 只写了 "Perhaps related: #4217"）。删除无法验证的部分。
- **依据原文**：
- https://github.com/PowerShell/PowerShell/issues/21402#issuecomment-4194217247（rkeithhill 仅贴出 #4217 链接）

### 7. PS-21403-2（#21403，workaround）——内容修正（summary 措辞与原文对齐）

- **改了什么**：`summary` 一处措辞改写。置信度保持 high。
- **改前**："convert the file to CRLF line endings before signing (and keep a trailing newline)"。
- **改后**："convert the file to CRLF line endings before signing (the reporter also added trailing whitespace at the end)"。
- **为什么**：reporter 原话是 "For now I'll convert to CRLF and add the spaces at the end as a workaround."——"keep a trailing newline"是记录员的意译，与原文不符；改为贴近原文的表述。核心结论（CRLF 下签名正常，reporter 已确认）不变。
- **依据原文**：
- https://github.com/PowerShell/PowerShell/issues/21403#issuecomment-2033114940（reporter："You're right with CRLF this works ok" 及 "add the spaces at the end"）

## 未改动的结论

其余 48 条记录逐条核对原文后无改动，包括：

- 全部 high 记录的置信度依据均已复核：maintainer/COLLABORATOR 确认、sdwheeler 确认、非 bot CONTRIBUTOR 确认、提问者明确回复"解决了/确认有效"、或关闭该 issue 的 PR 佐证；无一例仅凭参与讨论、提问、试探性措辞或反对意见升 high。
- 8 条 medium 与 1 条 low 的理由与事实相符：PS-21381-2（WG 泛指"workarounds like the one detailed above"但未验证该模块本身）、PS-21400-2（mklement0 明确反对 sc.exe 包装为充分替代）、PS-21402-2（NONE 用户建议、未验证）、PS-21403-1（signtool 归因为 reporter 单方结论、maintainer 未能复现）、PS-21410-1（无 maintainer 背书且关键 workaround 评论缺失）、PS-21435-2（MartinGC94 自述多年前学习的函数、无人验证）、PS-21444-2（团队未背书、reporter 质疑可行性）、PS-21493-1（社区建议、无 maintainer 验证）、PS-21471-2 low（单人未测试代码草图）。
- 同一 issue 内无两条 high 记录结论矛盾的情况。PS-21386-1/2 在修正后也不再存在"reporter 采纳了谁"的表述冲突；PS-21471-1/2（根因 high / 绕过 low）结论一致；PS-21403-1/2（根因 medium / 绕过 high）结论一致。
- 引用核查：全部 54 条记录的每条 source URL 均指向 slice_13 内真实存在的评论或 issue 正文，author 与 author_association 与原文一致，无 bot 来源，无编造 URL。抽查中另发现两个"被感谢但评论不在 slice 中"的情况，均已在记录 detail 中如实注明（PS-21410-1 的 rhubarb-geek-nz 评论；PS-21386 的 rhubarb-geek-nz 评论——后者即 reporter 后续评论中感谢的对象），不作改动。
- 逐条抽查未发现版本号、命令/代码被编造或改写（PS-21379-1 的示例命令把 reporter 原文中的笔误 "Text-Exit" 静默修正为 "Test-Exit" 并补全了引号位置，见下"次要观察"，未改动）。

## 零记录 issue 抽查结果（9 个逐个浏览）

| Issue | Verdict |
|---|---|
| #21378 Invoke-RestMethod JSON 大小写 | 合理——reporter 当天自认是 #19378 的重复并自行关闭，无任何可抽取的结论。 |
| #21383 `[semver]` 允许非法版本号 `1.0.0-beta..1` | 合理——除 bot 外零评论，无任何回答、诊断或结论。 |
| #21411 pwsh 在 Ubuntu 上 `-file` 不执行脚本 | 合理但为边界情况——见下"疑似漏掉的知识清单"第 1 条；除该条外无其他可抽取内容（maintainer 未能复现）。 |
| #21436 `Get-ChildItem -File.` 在 Ubuntu 上无输出 | 合理——除 bot 外只有 reporter 2026 年一条语义不明的追加评论，无回答、无诊断。 |
| #21465 winget search 查不到最新版 7.4.2 | 合理——仅 237dmitry（NONE）一句"一般发布后一两周"的经验之谈，无 maintainer 背书、无验证。 |
| #21470 winget upgrade 报错 0x80072EFD | 合理——mklement0（CONTRIBUTOR）仅猜测"可能没网/代理/ThreatLocker 拉黑"，reporter 未确认任一原因，无定论。 |
| #21479 aka.ms/pwsh-buildinfo-lts 指向错误版本 | 合理——reporter 注明是 #20873 的重复，除 bot 外零评论。 |
| #21481 WMI 清除网关不符合预期 | 合理——仅 IsaacTruss-CCCU（NONE）一条未经验证的代码建议，maintainer iSazonov 明确转交 MSFT 支持渠道，无确认。 |
| #21489 支持 ASKPASS 做凭据提示 | 合理——重复 #5782，maintainer SteveL-MSFT 仅写 "reopened original issue" 后以重复关闭，无新结论。 |

零记录抽查：9 个中 9 个合理，明确问题 0 个，边界候选 1 个（#21411）。

## 疑似漏掉的知识清单

1. **#21411（边界候选，可抽 low 置信度 workaround，不强制）**：zincarla 自报一个临时绕法——pwsh 以 root 身份运行时报 "Stack overflow / Aborted (core dumped)"，跑一次 `sudo /usr/bin/pwsh -nol -noni -nop -w hidden`（触发 "Parameter -WindowStyle is not implemented on this platform" 警告）后，pwsh 约 5 天内恢复正常；他称 2–3 周内已用过 3 次。但另一用户 zcla 明确回复测试后"didn't work"，且 zincarla 本人说 "I have no clue what to make of it"，无任何 maintainer 参与、无根因。按"绕过方法须有人反馈有效"本可抽一条 low，但因同一串内已有明确反例且机制完全不明，零记录的选择也可辩护。建议主审定夺是否补一条 low 记录；本次未补录。
- 依据：https://github.com/PowerShell/PowerShell/issues/21411（zincarla 2024-05-19 评论；zcla 2024-05-21 评论）。
2. **#21385（次要候选，非强制）**：snap 安装（`snap install powershell --classic`，notNullThen 称在 24.04 上 "Works well"）未被抽取。未抽取可理解：stephannn 报告 snap 版有 Invoke-WebRequest/证书问题，RouL 明确反对在服务器上用 snap；且已有 libicu 绕法记录。建议不补。
3. 其余已抽记录的 issue 内未发现其他明显遗漏：#21386 的 `-InFile` 选项已在 PS-21386-1 摘要中提及；#21493 的直接下载替代已在 PS-21493-1 末句提及；#21402 的 `/dev/fd` 伪交互行为 mklement0 已明确指出属于另一 issue（#3223），不在本批范围。

## 系统性观察（供规则层参考，不只改单条）

1. **"first solution"类指代误读**：PS-21386-1/2 把 reporter 的 "I am going to use your first solution" 当作对 multipart 方案的采纳，实为列表第一项 -InFile。抽取时凡遇到 "first/second solution"、"your solution" 等指代，必须回查被指代评论中各项的实际顺序再落笔；建议把这一点写入抽取提示词的核对清单。
2. **"多个 reporter 确认"的夸大表述**：PS-21385-1 的 confidence_reason 曾写 "multiple reporters confirmed the workaround works"，实际串内无人明确确认，真实依据是单条评论 +1 = 6 的点赞规则。点赞升级的理由应写清"哪条评论、多少 +1、为何算确认（自报已验证/他人确认）"，不要用"多人确认"一笔带过。
3. **串内无法验证的旁注**：PS-21402-1（#4217 的关闭状态）、PS-21471-1（gregsdennis 的库作者身份）都在 slice 外加了无法验证的事实。抽取时凡写"作者/关闭状态/版本号"类断言，应先确认它是否在讨论串内出现。
4. **次要观察（未改动）**：PS-21379-1 的示例命令把 reporter 原文 `pwsh -Command "Import-Module 'C:\Temp\Test-Exit.psm1; exit (Text-Exit '')? 0: 1'"` 静默整理为 `pwsh -Command "Import-Module 'C:\Temp\Test-Exit.psm1'; exit (Test-Exit '')? 0: 1"`（修正笔误 Text→Test、补全引号）。整理后更符合 reporter 本意，但严格按"代码保留原文"应属改写；因属明显笔误且不影响结论，本次未改动，提请主审注意即可。
