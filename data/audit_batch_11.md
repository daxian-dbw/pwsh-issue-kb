# Batch 11 第二遍复核报告

- 批次：`data/knowledge_full_batch_11.json`（55 条记录，38 个 issue）
- 唯一事实来源：`data/api_slices/slice_11.json`（50 个 issue，339 条评论，全部 `timeline_fully_covered: true`，`total_comments == comments_extracted`）
- 复核方式：55 条记录逐条对照讨论串原文核对（type / status / summary / detail 忠实度 / 来源 URL 与作者身份 / 置信度依据）；12 个零记录 issue 逐个浏览讨论串。
- 程序校验：改后已跑校验——55 条 record_id 唯一、14 字段齐全、sources 非空、无 bot 来源、全部来源 URL 在切片中真实存在且 author/author_association 与原文一致、issue_title/issue_url/labels/closed_at 与切片一致。

## 改动清单（共 3 条，均为内容修正；无置信度升降、无来源修正）

### 1. PS-21254-1 — confidence_reason 修正（kilasuit 被误写为"确认"）
- **改了什么**：`confidence_reason`
- **改前**："Two maintainers (StevenBucher98 and kilasuit, both COLLABORATOR) confirmed the endpoints can be depended on, and the reporter accepted the confirmation."
- **改后**："Maintainer StevenBucher98 (COLLABORATOR) confirmed the endpoints can be depended on, and the reporter accepted the confirmation. kilasuit (COLLABORATOR) only offered a tentative opinion ('I think you should be able to rely on these... but I'm not on the team so can't confirm this for sure') and is not counted as a confirmation."
- **为什么**：kilasuit 原文明确表示自己不是团队成员、无法确认（"I think you should be able to rely on these as I can't see why these would change at all, but I'm not on the team so can't confirm this for sure"），属于试探性表态，不能算作 maintainer 确认。high 置信度本身仍成立（StevenBucher98 明确确认 + 提问者接受），故只改理由、不降级。
- **依据**：https://github.com/PowerShell/PowerShell/issues/21254#issuecomment-1957480149 （kilasuit）、https://github.com/PowerShell/PowerShell/issues/21254#issuecomment-1992350927 （StevenBucher98: "Yes those links can be depended on!"）

### 2. PS-21200-1 — summary 修正（"was rejected" 言过其实）
- **改了什么**：`summary`
- **改前**："…making them decimal via a preference variable was rejected because identical code would then behave differently on different machines…"
- **改后**："…making them decimal via a preference variable was argued against because identical code would then behave differently on different machines…"
- **为什么**：讨论串里没有任何 maintainer 或 WG 的否决决定；issue 在 mklement0 发表反对意见之前（2024-02-08 22:10 关闭，mklement0 评论为 2024-02-09 00:18）就已关闭，标签也只有 Issue-Enhancement、无 Resolution 标签。实际情形是 mklement0 与 jhoneill 各自论证反对（preference variable 会让同一份代码在不同机器上行为不同），"rejected" 把个人论证写成了团队决定。detail 本身已准确写为 "argued"，只改 summary。
- **依据**：https://github.com/PowerShell/PowerShell/issues/21200#issuecomment-1935133565 （mklement0）、https://github.com/PowerShell/PowerShell/issues/21200#issuecomment-1934800907 （jhoneill）

### 3. PS-21221-1 — summary/detail 修正（"identified as a regression" 言过其实）
- **改了什么**：`summary` 与 `detail` 各一处措辞
- **改前**：summary "…a regression from PR #17716"；detail "MartinGC94 identified it as a regression added in PR #17716 and said he was running tests for a fix."
- **改后**：summary "…a likely regression from PR #17716"；detail "MartinGC94 said it seems to have been a regression added in PR #17716 and that he was running tests for a fix."
- **为什么**：MartinGC94 原文是 "seems to have been a regression added here"，是试探性判断而非确证。high 置信度仍成立（CONTRIBUTOR 的诊断 + issue 带 In-PR 标签并已关闭完成），只改措辞。
- **依据**：https://github.com/PowerShell/PowerShell/issues/21221#issuecomment-1943887265

## 未改动的结论（逐批核查要点）

- **来源全部真实**：55 条记录的所有 sources URL 均在切片中真实存在，author 与 author_association 与原文一致，无 bot 来源，无编造 URL。`is_maintainer` 与 association 一致。
- **高置信度抽查**：44 条 high 逐条核对后均有据——maintainer（MEMBER/COLLABORATOR）确认、非 bot CONTRIBUTOR（mklement0、MartinGC94、ArmaanMcleod 等）确认、提问者明确回复"解决了/确认有效"、或关闭该 issue 的 PR 佐证（如 PS-21161-1 daxian-dbw "Resolved by #21169"）。其中几处边界情形经核查后维持 high：
  - PS-21110-1：来源 rhubarb-geek-nz 为 NONE，但提问者明确回复 "that answers my question"，符合"提问者明确回复解决了可升 high"。
  - PS-21152-1：来源 jhoneill 为 NONE，但提问者明确回复 "That seems to work just fine"，同上。
  - PS-21233-1：提问者未回复，但 mklement0（CONTRIBUTOR）给出了带 C# 示例的权威答案且 issue 以 Resolution-Answered 关闭，维持 high。
  - PS-21186-2：P/Invoke workaround 未获他人独立验证，但由 mklement0 本人以完整演示代码给出，属 CONTRIBUTOR 确认，维持 high。
  - PS-21254-1：见改动清单第 1 条，high 本身维持。
- **medium/low 均恰当**：PS-21107-2（AnyPackage 建议未被提问者试用）、PS-21128-1（无 maintainer 背书特定工具、无提问者确认）、PS-21163-2（maintainer 只点了 Gallery 模块名、无推荐确认）、PS-21197-1（单人 NONE 回答、无提问者确认、bot 以 answered 关闭）、PS-21232-1（jborean93 明确说 "I could be wrong" 的试探性诊断）、PS-21232-3（仅提问者自认有效）、PS-21253-1（仅凭一次 WDAC 启用的关联确认、无修复 PR）均为 medium；PS-21135-2 与 PS-21252-2（单人未验证建议，后者还是 issue 关闭一年多后的追加留言）均为 low。
- **同一 issue 内无矛盾 high**：#21232 的两条记录有时效分工——PS-21232-1（7.4.1 时代的根因，medium）与 PS-21232-2（2025-11-10 daxian-dbw 用新版 SDK 验证已不可复现，high，detail 明确写了 "supersedes the earlier 7.4.1-era reports"），不构成矛盾。
- **Enhancement 规则遵守**：带 Issue-Enhancement 标签的 issue（#21116、#21128、#21152、#21155、#21163、#21180、#21181、#21186、#21200、#21225、#21252、#21254）只抽了 design_decision / known_limitation / workaround 三类。注意 PS-21186-1 的 conf_reason 里已写明其 type 取 known_limitation 而非 root_cause 的原因，符合规则；PS-21200-1 与 PS-21181-1 同理为 known_limitation。
- **status 判定**：按"问题本身是否已修复"核对，如 PS-21107-1（PackageManagement 不再维护 → known_limitation）、PS-21205-1（Resolution-By Design → by_design）、PS-21186-1（.NET 9 修复并在 PS 7.5 落地、标签 Resolution-Fixed → resolved），均无误。
- **其余记录**（PS-21106-1、PS-21107-1/2、PS-21111-1/2、PS-21114-1/2、PS-21116-1、PS-21129-1、PS-21135-1、PS-21139-1、PS-21149-1/2、PS-21151-1、PS-21155-1、PS-21160-1/2/3、PS-21161-1、PS-21163-1、PS-21168-1、PS-21180-1/2、PS-21181-1、PS-21186-1/2、PS-21194-1、PS-21204-1、PS-21205-1/2、PS-21212-1、PS-21214-1/2、PS-21215-1、PS-21225-1/2、PS-21226-1、PS-21249-1、PS-21252-1）：summary/detail 与原文逐句比对无编造、无曲解、无编造版本号，代码/命令保留原文，引用正确，未改动。

## 零记录 issue 抽查结果（12 个，0 个有问题）

| Issue | Verdict（一句话） |
|---|---|
| #21122 | 合理：纯重复 issue（#19121），仅 mklement0 一条交叉引用留言 + bot 关闭，无可抽知识。 |
| #21147 | 合理：讨论串只有提问者一条"何时发布"的追问，无任何诊断、答案或结论。 |
| #21172 | 合理：Alpine 支持请求被标记为重复、转由 #21316 跟踪，仅 reporter 说明 + theJasonHelmick 指路，无结论性知识。 |
| #21185 | 合理：通篇无意义乱码（"jn k,l jmjnj"），无评论、无可抽内容。 |
| #21209 | 合理：SteveL-MSFT 判定为 az 专属问题并指路 Azure/azure-powershell，提问者已转投，无 PowerShell 知识。 |
| #21211 | 合理：仅 mklement0 要求规范发帖格式并提供 MCVE，无实际答案；bot 以 answered 关闭属误标（与 DESIGN.md 附录 C 的既有判断一致）。 |
| #21228 | 合理：仓库内部构建任务（SourceGenerator 换 IIncrementalGenerator），零评论、无面向用户的知识。 |
| #21240 | 合理：curl/git clone 连不上 github.com，最终确认是提问者 VPN 配置阻断，属一次性环境问题、无可复用知识。 |
| #21242 | 见"疑似漏掉的知识"第 1 条；除该条外零记录可接受——讨论串零评论、无人确认。 |
| #21250 | 合理（有保留）：讨论串仅有 issue 正文 + bot + 提问者一句 "Thanks for the answer"（致谢对象 rhubarb-geek-nz 的留言在切片中不存在，疑似已被删除）；按唯一事实来源切片，无可引用的答案，故零记录。 |
| #21251 | 合理：仅提问者本人对 Move-Item 报错机制的推测（delete→rename、是否超出 PowerShell 范围），无结论、无答案；2025 年追加的两条留言亦无新结论。 |
| #21261 | 合理：提问者自己发现应属 PSScriptAnalyzer 仓库并自行关闭，无知识。 |

## 疑似漏掉的知识清单（未自行补录，供规则层/主审定夺）

1. **#21242 — 可能漏了一条 root_cause（低/中置信度）**：MartinGC94（CONTRIBUTOR）在 issue 正文里给出了具体根因分析——ConsoleHost 每次新建 input loop 都在 ConsoleHost.cs L2474 注册 runspace pushed/popped 事件、且从不注销，嵌套 prompt 多次进出后事件会重复触发；并提出把注册移到构造函数即可修复。但全串零评论、无人确认、无修复，措辞本身也是 "I guess"。按 #21226 的先例（提问者自诊 medium 已入库），此条可抽为 medium/low 的 root_cause；按"无人验证的单人说法"也可不抽。建议主审决定是否补录。
2. **#21160 — 237dmitry 的 monochrome 配置脚本未抽取（低价值）**：237dmitry 在串中多次给出 `$PSStyle.OutputRendering = "PlainText"` + `Set-PSReadlineOption -Colors` 全白配置及 mono.ps1 脚本，但属个人环境调优、未经他人验证，且提问者明确表示"不想要 workaround"。不建议补录，仅记录。
3. **#21250 / #21251 — 切片外疑似存在已删留言**：两串中提问者均致谢/引用了 rhubarb-geek-nz 的留言，但切片（`timeline_fully_covered: true`）中不存在该留言，疑似原作者已删除。按"唯一事实来源"规则无法引用、无法补录；如未来重新抓取后留言重现，需重审这两 issue。

## 系统性观察（供规则层参考，非单条错误）

- **"was rejected / identified" 类措辞漂移**：本批 3 处改动中有 2 处是把论证/试探写成了定论（PS-21200-1、PS-21221-1），另 1 处是把试探性表态写成了 maintainer 确认（PS-21254-1）。抽取时对 "seems"、"I think"、"can't confirm for sure"、无 maintainer 背书的关闭等措辞需更敏感；建议在抽取 prompt 中加一条：结论性动词（rejected / confirmed / identified）必须与原文措辞强度一致。
- **"bot 以 answered 关闭"不等于有答案**：#21197 与 #21211 均被 bot 标为 answered，但前者只有一个未验证的单人答案（medium 已正确处理），后者根本没有答案（零记录正确）。抽取/复核时不能以 Resolution-Answered 标签反推答案存在。

## 置信度计数（改动前后相同）

| | high | medium | low | 合计 |
|---|---|---|---|---|
| 改动前 | 44 | 9 | 2 | 55 |
| 改动后 | 44 | 9 | 2 | 55 |

本次 3 处改动均为措辞/理由修正，无置信度升降。
