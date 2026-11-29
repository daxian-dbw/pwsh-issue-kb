# batch_14 复核报告（第二遍核查，2026-11-27）

- 范围：`data/knowledge_full_batch_14.json`，75 条记录；唯一事实来源 `data/api_slices/slice_14.json`（50 个 issue）。
- 方法：75 条记录逐条对照讨论串原文核对（type / status / summary / detail 忠实度 / 来源 URL 与作者身份 / 置信度依据）；来源 URL、作者、author_association 全部程序复核；reactions 数据（`data/comment_reactions.json`，按评论 ID 查）复核 medium/low 记录的升级可能；6 个零记录 issue 逐个读串。
- 改动：6 条记录（不增删记录；未改 record_id、issue_number、issue_url、labels、closed_at）。

## 1. 改动清单

### PS-21548-1（#21548，root_cause）——内容修正：跨 issue 事实改写为"另见"引用
- 改前 detail：`... The dependency was updated to include libicu74 in 7.4.6, after which installation works (confirmed in the #23197 thread in this same slice).`
- 改后 detail：`... See also #23197: from 7.4.6 the dependency list includes libicu74 and installation works cleanly.`
- 为什么：7.4.6 修复的事实在本 issue（#21548）的讨论串里根本没有出现，它来自 #23197 的讨论串（TK1987 的 dpkg  listing，`#issuecomment-2435383746`）。按 DESIGN §4.5，跨 issue 引用只能出现在 detail 的"另见"中，不能作为本记录的事实主张写进正文。记录核心（7.4.2 依赖 libicu72、Ubuntu 24.04 只带 libicu74）本身有据，不动。
- 依据：#21548 rhubarb-geek-nz 的 dpkg 报错输出 https://github.com/PowerShell/PowerShell/issues/21548#issuecomment-2081924078；7.4.6 的事实来源 https://github.com/PowerShell/PowerShell/issues/23197#issuecomment-2435383746。

### PS-21548-2（#21548，workaround）——内容修正：删除跨 issue 混入的细节 + 版本号纠正
- 改前 summary：`Manually download and install the libicu72 .deb from Ubuntu Mantic (or Debian bookworm) so the 7.4.2 package's dependency is satisfied`
- 改后 summary：`Manually download and install the libicu72 .deb from Ubuntu Mantic so the 7.4.2 package's dependency is satisfied`
- 改前 detail：`... after which the PowerShell 7.4.2 deb installs.`
- 改后 detail：`... after which the PowerShell 7.4.3 deb installs (the same process applies to 7.4.2).`
- 为什么："Debian bookworm" 出自 #23197 里 anttiah 的评论，#21548 串里无人提及；JAMIL8051 的命令实际安装的是 7.4.3（"These commands will install Pwsh 7.4.3. A similar process can be followed to install 7.4.2."），写 7.4.2 是不准确的复述。
- 依据：https://github.com/PowerShell/PowerShell/issues/21548#issuecomment-2197880793（JAMIL8051）；Debian bookworm 来源 https://github.com/PowerShell/PowerShell/issues/23197#issuecomment-2210626640（antiah，属 #23197）。

### PS-21553-3（#21553，workaround）——置信度 low → medium + 内容修正（"从未验证"与原文不符）
- 改前 confidence：low；confidence_reason：`Reporter self-proposed workaround (NONE association), never verified.`
- 改后 confidence：medium；confidence_reason：`Reporter self-proposed the workaround (NONE association) and reported it functions in his own use; no maintainer confirmation and no independent verification, so medium rather than high.`
- 改前 detail 尾句：`It was self-proposed and never verified by anyone else in the thread.`
- 改后 detail 尾句：`The reporter later confirmed it functions in his own use ('Using $_.Name.Substring($_.BaseName.length) in place of $_.Extension does function though'), but no one else verified it.`
- 来源新增：Hashbrown777（NONE）https://github.com/PowerShell/PowerShell/issues/21553#issuecomment-2084602395（即"does function"这句的出处）。
- 为什么：提问者本人在同一串里明确说过该写法可用，属"单人自报验证"，按置信度表既非 low（"未经验证的说法"）也够不上 high（无 maintainer/CONTRIBUTOR 确认、无他人独立验证），medium 最贴切。原"never verified"与原文直接矛盾。
- 依据：提案 https://github.com/PowerShell/PowerShell/issues/21553#issuecomment-2084404722；自报可用 https://github.com/PowerShell/PowerShell/issues/21553#issuecomment-2084602395。

### PS-21558-2（#21558，root_cause）——status 修正：resolved → by_design
- 改前 status：resolved；改后 status：by_design。
- 为什么：同一 issue 内 PS-21558-1（design_decision）已是 by_design，且 Engine WG 明确裁定该行为是 by design（daxian-dbw："The Engine WG reviewed this issue in the meeting of 5/13 and agreed that this is by design"）。产品行为未被修复，root_cause 记录的 status 与同 issue 的 design_decision 记录不一致，统一为 by_design。
- 依据：https://github.com/PowerShell/PowerShell/issues/21558#issuecomment-2159314793（daxian-dbw，MEMBER）。

### PS-21540-2（#21540，workaround）——status 修正：resolved → workaround_available
- 改前 status：resolved；改后 status：workaround_available。
- 为什么：本批 28 条 workaround 记录中唯一 status 为 resolved 的一条。Import-Module 只是让提问者的问题得以解决的用户侧做法，产品本身的行为（ETS 成员随模块加载）并未被修改；按"status 看问题本身是否已修复"应为 workaround_available。同类用户侧做法记录（如 PS-21557-2）均为 workaround_available。
- 依据：https://github.com/PowerShell/PowerShell/issues/21540#issuecomment-2080330448（jborean93 的诊断）与提问者确认 https://github.com/PowerShell/PowerShell/issues/21540#issuecomment-2095338361（内容本身无改动）。

### PS-21513-1（#21513，design_decision）——来源修正：补引 jborean93 + 细节补 "-Force"
- 改前 sources：仅 SteveL-MSFT（MEMBER）https://github.com/PowerShell/PowerShell/issues/21513#issuecomment-2179112693。
- 改后 sources：新增 jborean93（COLLABORATOR，maintainer）https://github.com/PowerShell/PowerShell/issues/21513#issuecomment-2070618091，置于首位；confidence_reason 同步补充。
- 改前 detail：`... concluded the behavior already exists via the generic *-Event cmdlets (Get-Event, Remove-Event, Get-EventSubscriber), so it recommended updating the documentation with examples of using them for engine events rather than adding new cmdlets.`
- 改后 detail：`jborean93 noted the generic *-Event cmdlets (Get-Event, Remove-Event, Get-EventSubscriber) already cover the scenario. The Cmdlet working group discussed the request for dedicated Get-/Remove-EngineEvent cmdlets and concluded the behavior already exists, so it recommended updating the documentation with examples (when using -Force) rather than adding new cmdlets.`
- 为什么：SteveL-MSFT 转述 WG 决定的那条评论只写了"as the behavior already exists, we recommend updating the docs with some example when using `-Force`"，并未列举三个 cmdlet；"Get-Event / Remove-Event / Get-EventSubscriber 已覆盖场景"出自 jborean93 的评论，原记录把该列举归于 WG 评论是来源归属错误；同时原 detail 漏掉了 SteveL 原文里的 "-Force" 这一具体信息。

## 2. 未改动的结论（69 条记录逐条核对无误）

- 全部 75 条的 type/status（除上列 2 条 status 外）、summary/detail 忠实度、来源 URL/作者/身份均已逐条对照原文；程序复核：record_id 唯一、14 字段齐全、sources 全部非空、无 bot 来源、全部来源 URL 均指向本 issue 讨论串内真实存在的评论或 issue 正文、作者与 author_association 与原文一致。
- 置信度：62 条 high 中，可疑 high 已重点核查——均有 maintainer（MEMBER/COLLABORATOR/OWNER）/非 bot CONTRIBUTOR/sdwheeler 的确认、提问者明确回复"解决了/确认有效"、关闭 issue 的 PR 佐证，或 reactions 复核依据（PS-21548-1、PS-21548-2、PS-23197-1 三条的 reactions 升级依据已于 2026-11-27 复核确认，未动）；medium/low 的理由与事实相符。
- Reactions 再核查：medium/low 记录的来源评论最高 +1 为 4（PS-23197-4 的 notNullThen 来源，+1=4；PS-23197-2 的 anttiah 来源 +1=3），均未达 +1 ≥ 5 的升级门槛，无漏升；high 记录的点赞不影响结论。
- Enhancement 标签 issue（#21499、#21513、#21530、#21544、#21563、#21564、#21569、#21607、#21610）只含 design_decision / known_limitation / workaround 三类，符合附录 C 规则。
- 同一 issue 内两条 high 记录结论矛盾：未发现（逐对检查 #21500、#21510、#21514、#21525、#21526、#21527、#21540、#21548、#21553、#21555、#21557、#21558、#21564、#21566、#21568、#21604、#21645、#21784、#21808、#23197、#23792、#23814 等多记录 issue，均一致）。
- 边界判断记录（未改动，留档备查）：
  - PS-21784-3（workaround，high）：捆绑 `& {}` 绕法与直接传字符串两种做法，提问者只明确采用了后者；保留 high，因两部分均出自同一 CONTRIBUTOR（mklement0）的具体论述，且后者有提问者确认——与 PS-16941-2（两作者、未验证部分混绑）情形不同。
  - PS-21557-1（root_cause，resolved）与 PS-21540-1（root_cause，resolved）：根因是用户侧配置/缺模块，属"已解释并结案"，与本批其他 root_cause+resolved 记录（#21521、#21645、#23069、#23197 为真实产品修复）口径上略有张力，但为保持与既往批次一致未动；建议规则层明确 root_cause 的 resolved 语义。
  - PS-21530-1（workaround，high）：实为问答性质，但该 issue 带 Issue-Enhancement 标签，按规则不能用 answer 类型，workaround 是允许类型中最贴切的，保留。

## 3. 零记录 issue 抽查结果（6 个，问题数：0 个需补录；1 个数据缺口见下）

- #21509（Set-Location 与 Win32 短路径）：合理。诊断未闭合——maintainer（SteveL-MSFT）无法复现，提问者纠正了复现步骤后 bot 以 external 关闭，提问者要求 reopen；无确认的根因、无 workaround、无设计结论。仅有的诊断观察（Environment.CurrentDirectory 与原生 Win32 SetCurrentDirectory 可行而 PowerShell 不行）未经确认，不足以成记录。
- #21511（AMSI logging implemented on Linux）：合理。本串只有一句话（原 issue #21492 的跟进）加 SteveL-MSFT "已重开原 issue"，无任何知识内容。
- #21524（静默安装选项无效）：合理。提问者未按要求补充 expected/actual，maintainer 追问后无回复，bot 以 Waiting on Author 关闭；无答案、无结论。
- #21602（Invoke-WebRequest POST 致 pwsh malloc 崩溃）：合理。maintainer 无法用简单场景复现并要求更具体的复现步骤，提问者未回复，bot 关闭；无根因、无 workaround。
- #21606（Import-Csv 布尔值导入错误）：零记录合理但存在数据缺口——见第 4 节首条。串内现有的 4 条评论（total_comments=4，timeline_fully_covered=True）只有提问者的致谢与关闭确认，解答内容本身不在语料中。
- #23784（7.4.2 未进 Ubuntu 22.04 仓库）：合理。仅一条"疑似 #21493 的重复"评论后 bot 以 duplicate 关闭，无知识内容。

## 4. 疑似漏掉的知识清单（未自行补录，供主审定夺）

1. **#21606：Resolution-Answered 标签的 issue，但解答评论缺失。** 提问者（yotsuda，CONTRIBUTOR）2024-05-04 回复"Thank you for your prompt response... I will refer to the information you provided"并致谢 rhubarb-geek-nz，kilasuit 随后确认以 Resolution-Answered 关闭。但 slice 里该 issue total_comments=4、extracted=4，rhubarb-geek-nz 的解答评论不在其中（应为抓取后被作者删除）。语料内无从得知解答内容（应为 Import-Csv 全是字符串、需自行转换布尔值的解释），无法补录。这是语料缺口，不是抽取遗漏；如需补，需从 GitHub 另行取回该评论。
2. **#23197：rhubarb-geek-nz 的重打包 .deb 绕法。** 他发布了修改 Depends 行为 libicu74 的重打包版本（7.4.3-ubuntu、7.4.4-ubuntu）并给出 Depends 行原文；与已录的 PS-23197-2（手动装 libicu72）、PS-23197-3（equivs 假包）是不同的第三条路线，未被记录。来源：https://github.com/PowerShell/PowerShell/issues/23197#issuecomment-2226289584 及 https://github.com/PowerShell/PowerShell/issues/23197#issuecomment-2294632274。
3. **#23197：bbarry 的 GitHub Actions 绕法。** 将 runner 镜像由 ubuntu-latest 钉到 ubuntu-22.04，面向 CI 场景，与已录三条均不同，未被记录。来源：https://github.com/PowerShell/PowerShell/issues/23197#issuecomment-2402934692。
4. **#23280：MartinGC94 的 volume-path 绕法。** 除已录的 mountvol.exe（提问者确认）外，MartinGC94（CONTRIBUTOR）还演示了 `-NoDriveLetter` + `Get-Volume | Select -ExpandProperty Path` 直接用卷路径的绕法，未被记录；提问者未验证该条（他采用了 mountvol），置信度至多 medium。来源：https://github.com/PowerShell/PowerShell/issues/23280#issuecomment-2104919788。
5. **#23197：JAMIL8051 的 Mantic libicu72 绕法**——已由 PS-23197-2 的"手动安装 libicu72 包"实质覆盖（仅包来源不同），不建议另立记录，列此仅说明已考虑。

## 5. 系统性问题（供规则层修正，不只改单条）

1. **跨 issue 事实串味（本批 2 处，均在 #21548）。** #21548 与 #23197 是重复/关联 issue，抽取时把 #23197 串里的事实（Debian bookworm 包源、7.4.6 修复）写进了 #21548 的记录。建议：抽取与复核时对 duplicate/关联 issue 的记录做"事实只许出自本串"的专项检查；detail 里跨 issue 引用必须标明"另见 #xxx"。
2. **workaround 记录的 status 口径。** 本批 28 条 workaround 中 27 条为 workaround_available，仅 PS-21540-2 写成 resolved（已改）。建议复核清单加一项：workaround 类型记录 status 原则上为 workaround_available，除非产品行为本身已被修复。
3. **root_cause 记录的 resolved 语义不明。** #21540-1、#21557-1 的"resolved"指"已解释并结案"，而 #21521-1、#21645-1、#23069-1、#23197-1 的"resolved"指"产品已修复"，同一枚举值两种含义。建议规则层明确：root_cause/answer 类记录的 resolved 仅用于"问题本身已修复/已回答"，或另立口径。
4. **#21606 类"已删除评论"导致 Resolution-Answered issue 零记录。** 抓取时 total_comments 与 extracted 一致仍可能丢内容（评论事后被删）。建议：零记录抽查时对带 Resolution-Answered 标签的 issue 额外标注"解答评论是否在语料中"，缺失的记入数据缺口清单而非视为抽取遗漏。

## 6. 改动前后计数

| 置信度 | 改前 | 改后 |
|---|---|---|
| high | 62 | 62 |
| medium | 6 | 7 |
| low | 7 | 6 |
| 合计 | 75 | 75 |

| status | 改前 | 改后 |
|---|---|---|
| resolved | 20 | 18 |
| workaround_available | 27 | 28 |
| by_design | 13 | 14 |
| known_limitation | 9 | 9 |
| not_planned | 6 | 6 |

## 7. 校验

改后程序校验通过：record_id 唯一（75 条）、14 字段齐全、sources 全部非空、无 bot 来源、全部来源 URL 指向本 issue 讨论串内真实评论或 issue 正文、作者与 author_association 与原文一致、枚举值合法。未改动 record_id、issue_number、issue_url、labels、closed_at。
