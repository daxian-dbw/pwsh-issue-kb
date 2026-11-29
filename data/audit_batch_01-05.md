# batch_01–05 全量内容复核报告（第二遍核查，2026-11-27）

## 范围与方法

- 对象：`data/knowledge_full_batch_01.json` 至 `data/knowledge_full_batch_05.json`，共 **385 条记录**（batch_01 66、batch_02 69、batch_03 84、batch_04 90、batch_05 76），覆盖 250 个 issue；另含 47 个零记录 issue。
- 唯一事实来源：`data/api_slices/slice_01.json` 至 `slice_05.json`（原始讨论串）。
- 规则依据：`docs/DESIGN.md` §3（§3.5 置信度）、§4、§4.6、附录 C（作者权重）；`data/author_weights.json`；`data/reactions_review.md`（点赞复核标准）。
- 方法：385 条记录逐条对照原文讨论串核对（先由程序生成逐条对照转储全文通读，再对存疑处直接查 slice 原文验证）；47 个零记录 issue 逐个浏览讨论串；点赞数据查 `data/comment_reactions.json`；改后重跑程序校验。
- 改动前后置信度：**high 301 / medium 50 / low 34，改动前后不变**（本次无置信度升降）。类型计数变化：root_cause 78→76，design_decision 107→109（见改动 1–2）。

## 改动清单（共 18 条记录；置信度升降 0 条）

### 类型修正（2 条）

**1. PS-3229-2（#3229，root_cause→design_decision，known_limitation，high）——增强型 issue 只允许 design_decision/known_limitation/workaround**
- 改前 type：`root_cause`；改后 type：`design_decision`。summary/detail/status/confidence 均不动。
- 为什么：#3229 带 `Issue-Enhancement` 标签（另有 `Resolution-Declined`）。记录内容是 powercode 解释 Ctrl+Z 为何不适合 PowerShell 的执行模型（"the price of having rich objects in the pipeline"），即"为什么不做"的论证，不是根因分析。依据：`https://github.com/PowerShell/PowerShell/issues/3229#issuecomment-1477830102`。

**2. PS-3232-2（#3232，root_cause→design_decision，known_limitation，high）——同上**
- 改前 type：`root_cause`；改后 type：`design_decision`。其余不动。
- 为什么：#3232 同样带 `Issue-Enhancement` 标签。记录内容是 SteveL-MSFT 解释任何提权实现都必然经过进程跳变、管道里永远是反序列化对象，即"为什么做不到"的论证。依据：`https://github.com/PowerShell/PowerShell/issues/3232#issuecomment-571782408`。

### 内容修正（2 条）

**3. PS-1912-3（#1912，design_decision，not_planned，high）——vexx32 被误记为赞同不会修复，实际他明确反对**
- 改前 summary："The default Get-Process column widths will not be changed: they already cover the large majority of cases."
- 改后 summary："Maintainer iSazonov proposed keeping the default Get-Process column widths unchanged, arguing they already cover the large majority of cases."
- 改前 detail："Changing the default would only help a fairly small number of users, and the default formats already cover about 80% of cases or more (iSazonov). iSazonov therefore proposed closing the issue as won't fix, and vexx32 agreed that given -AutoSize works, the default should not be changed for edge cases."
- 改后 detail："iSazonov proposed closing the issue as won't fix, arguing the default formats already cover about 80% of cases or more and that Format-Table -AutoSize works well. vexx32 disagreed with that reasoning: he said the 'only a small number of users' assertion lacks supporting data, the change is fairly trivial, and he saw no reason for the opposition."
- 改前 reason："Maintainer (COLLABORATOR iSazonov) proposes won't fix; corroborated by a second maintainer (COLLABORATOR vexx32)."
- 改后 reason："Maintainer (COLLABORATOR iSazonov) proposes won't fix."
- 来源：删除 vexx32 的 source（`https://github.com/PowerShell/PowerShell/issues/1912#issuecomment-1088788374`），仅保留 iSazonov。置信度不变（仍 high，iSazonov 一人已足）。
- 为什么：vexx32 的评论是在引用 iSazonov 的原话之后逐句反驳——"I don't think we can make this assertion without data to back it up. Besides, the change is fairly trivial, so I don't see why the opposition here." 记录把被引用的原话误当成引用者本人的赞同，结论正好颠倒。依据：上述两条评论原文（iSazonov：`#issuecomment-1583885913`，"Since `Format-Table -AutoSize` works well I think we can close the issue as `Won't fix`"）。

**4. PS-8106-2（#8106，workaround，workaround_available，high）——detail 与 confidence_reason 自相矛盾，且 summary 提到的 TabExpansionPlusPlus 无来源**
- 改前 detail："Single-user workaround; not verified by a maintainer."
- 改后 detail："Reporter endowdly confirms his custom completer solution 'works just fine'; he later noted importing the full TabExpansionPlusPlus module alone solves the problem, since it already includes scope completion for every command with a -Scope parameter. No maintainer verified either variant."
- 来源：新增两条（均 endowdly，NONE）：`https://github.com/PowerShell/PowerShell/issues/8106#issuecomment-439273140`（"I just realized the base TabExpansionPlusPlus _already_ includes the Scope parameter expansion… So just importing the full TabExpansionPlusPlus solves this problem"，附 completer 代码）、`https://github.com/PowerShell/PowerShell/issues/8106#issuecomment-439526720`（"Jason Shirk's TabExpansionPlusPlus module adds completer for _every_ command that uses a `-Scope` parameter"）。原有来源（`#issuecomment-432415892`，"A completer is my current solution. It works just fine."）保留。置信度不变（仍 high，提问者确认有效）。
- 为什么：detail 称"未验证"，reason 却称提问者确认"works just fine"，同一事实两种说法；且 summary 的 TabExpansionPlusPlus 主张在原 sources 中无任何依据。

### 置信度理由修正（1 条，置信度不变）

**5. PS-7844-1（#7844，answer，known_limitation，high）——"未反驳"不能作为 high 依据**
- 改前 reason："Contributor kvprasoon explains the missing msi/msu/Programs providers with concrete Get-Package output; maintainer vexx32 does not contradict the explanation."
- 改后 reason："Contributor kvprasoon (CONTRIBUTOR) explains the missing msi/msu/Programs providers with concrete Get-Package output; high per the all-contributors rule."
- 为什么："没有反驳"不是确认。high 的真实依据是 kvprasoon 本人作为 CONTRIBUTOR 给出的权威解释。detail 中"vexx32 could not reproduce the report but did not contradict the provider explanation"一句属实（其评论确为未能复现），保留不动；sources 不动。

### 来源修正（13 条，置信度均不变）

**6–16. SeeminglyScience 的 `is_maintainer` 全部由 true 改为 false（11 条记录）**
- 涉及：PS-14267-1、PS-14267-2、PS-14348-3、PS-14696-2、PS-15004-3、PS-15004-4、PS-15197-2、PS-15279-2、PS-15767-1、PS-15767-2、PS-16306-3。
- 为什么：SeeminglyScience 是 CONTRIBUTOR、WG 顶级声音，但不是 maintainer（Appendix C 的 maintainer 判定以 author_association MEMBER/COLLABORATOR/OWNER + 人名白名单为准，他不在其中）。切片原文的 `is_maintainer` 字段本身是正确的（按 association 判定），错误只出在记录层。11 条记录的 confidence_reason 原本就写的是"(CONTRIBUTOR)"或"top WG voice"，无需改动；置信度全部不变（其 CONTRIBUTOR 身份仍支撑 high；PS-14348-3 仍为 medium，因其 reason 本就写明"no maintainer explicitly confirmed"，改后依然成立）。
- 系统性问题见下文"系统性观察"第 1 条。

**17. PS-15235-1（#15235，root_cause，known_limitation，high）——source[0] 的 URL 指向他人评论**
- 改前 source[0]：author MatejKafka（CONTRIBUTOR），URL `https://github.com/PowerShell/PowerShell/issues/15235#issuecomment-819955446`。
- 改后 source[0]：author 不变，URL 改为 `https://github.com/PowerShell/PowerShell/issues/15235`（issue 正文）。
- 为什么：`#issuecomment-819955446` 是 mklement0 的评论（"Thanks for writing this up…"），不是 MatejKafka 的；而记录的复现结论在 MatejKafka 的 issue 正文里。daxian-dbw 的来源不动。置信度不变。

**18. PS-15279-1（#15279，workaround，workaround_available，high）——同上类错误，并补漏引的确认来源**
- 改前 source[0]：author DanielSSilva（CONTRIBUTOR），URL `https://github.com/PowerShell/PowerShell/issues/15279#issuecomment-823225047`。
- 改后 source[0]：author 不变，URL 改为 `https://github.com/PowerShell/PowerShell/issues/15279`（issue 正文）；并新增 source[1]：mklement0（CONTRIBUTOR）`https://github.com/PowerShell/PowerShell/issues/15279#issuecomment-823225047`。SteveL-MSFT 来源不动。
- 为什么：`#issuecomment-823225047` 是 mklement0 的评论，不是 DanielSSilva 的；而 workaround（双引号 `"$latestTag..HEAD"`）确由 DanielSSilva 在 issue 正文提出（"this can be solved by using double quotes like so"），mklement0 在该评论中确认（"You've already stated the workaround - double-quoting - which is always a way to avoid ambiguity"）。改后 confidence_reason 原文（"Workaround stated by the issue author and confirmed by mklement0 (community expert) and maintainer SteveL-MSFT's trace"）三方来源齐全，无需改动。置信度不变。

## 未改动的抽查结论

- **385 条全量通读**：逐条对照 slice 原文核对 type/status、summary/detail 忠实度、引用、置信度依据。除上述 18 条外未发现内容错误；未发现同一 issue 内两条 high 记录结论矛盾（多记录 issue 如 #13515、#17836、#18708、#13198、#16696 的各条记录分属不同侧面或不同范围，表述一致）。
- **PS-1218-2（#1218，answer，high）——此前标记的问题经核实不成立，未改动**：detail 称"in Windows PowerShell 5.1, $PSHOME\event.format.ps1xml is completely ignored"——初核以为这只是提问者 jszabo98 的问题、无 maintainer 确认。重查原文：jszabo98 确实先提问（`#issuecomment-678797704`，"So in powershell 5.1, $PSHOME\event.format.ps1xml is completely ignored because it's defined in c#?"），但 iSazonov 随后明确回复"Yes, for better startup time all xml files was converted to C#"（`#issuecomment-678804787`），即 maintainer 已确认。记录的表述与 reason（"Confirmed by two maintainers"）成立，撤回该项标记。
- **点赞复核（`data/comment_reactions.json`）**：5 批 medium/low 记录中来源评论 +1 ≥ 3 的共 5 条，逐条重核后无升级：
  - PS-6724-2（low，aolszowka 来源 +1=5）：该评论是转述他人（MartinHBA、mklement0 在 #11860）的绕法并追问路线图（"Is this on the roadmap…?"），+1 更可能指向路线图之问；评论本身未确认该绕法有效，不满足"实质内容 + 确认结论"标准，维持 low。
  - PS-10371-3（low，mniederw 来源 +1=7，另有 2 个 heart）：评论是详尽的复现 + 注册表成因分析，两个绕法均以"can be corrected"提出、未报告实测有效（且自注正确字符串"can only be guessed by research"），不满足"确认结论"标准；且记录捆绑两个绕法、+1 只附于其一，维持 low。
  - PS-3232-4（medium，+1=4）、PS-12784-3（low，+1=3）、PS-14744-2（medium，+1=3）：均未达 +1 ≥ 5 门槛，无升级。
- **刻意保留 medium 的边界判断（与 batch_01–11 复核结论一致，不推翻）**：
  - PS-14264-2（mklement0 提出的绕法，medium）：与 PS-13376-2（mklement0 的 answer，high）的区别在于类型——answer 是专家对既定行为的解释，workaround 是对有效性的主张，需演示或第二方确认；本条三种绕法只有提问者对其中一种的零星确认，未达 high。
  - PS-13433-3、PS-13558-3（mklement0 / SeeminglyScience 的设计分析，medium）：contributor 本人的开放性设计分析（无已定结论、无第二方确认）不自动升 high；与"contributor 确认他人结论"的升级情形不同。
  - PS-14744-2（jborean93 提出的 HKLM 注册表持久化可能，medium）：原文是"Potentially it could…"的推测性表述，未作为推荐做法确认，维持 medium。
  - PS-16941-2 维持 medium（用户 2026-11-27 已明确决定：记录捆绑已验证与未确认两条绕法），本次未动。

## 零记录 issue 抽查（47 个，全部浏览）

- **43 个零记录合理**：无结论的 bug 报告（如 #1430、#2133、#10501、#14867、#17368）、无定论的开放讨论（如 #3911、#4626、#5579 见下、#13129、#8072）、无 WG 决定的纯功能请求（#2676、#8184、#10343、#11219、#11458、#13204、#13534、#16388）、开发流程/内部事务（#3400、#5958、#5960、#6871、#9996、#15602、#18399）、CVE 通告转贴（#8654、#8655、#8657）、无实质跟进的提问（#12905、#17148、#18109）等。#13129（breaking-change 讨论）与既往结论一致：开放式讨论、无结论，零记录合规。
- **疑似漏掉的知识（记入报告，不补录；是否补录由主审决定）**：
  - **较强候选 2 个**：
    - **#2884（Jobs + PSDrive 凭据挂起）**：正文本身给出明确对照观察——凭据对象在 job 内创建则挂起、作为参数传入则正常完成。可候选一条 low `workaround` 记录（"把 PSCredential 作为参数传进 job，不要在 job 内创建"）。未被第二方或 maintainer 确认，且提问者后续未兑现复测承诺。
    - **#5579（对象被无形 [psobject] 包装）**：mklement0 在正文详细列出 5 种无形包装场景并给出复现，与 PS-18659-1（mklement0 正文分析 → low 记录）先例同类。可候选一条 low `known_limitation` 记录。无 maintainer 回应、无定论。
  - **较弱候选 3 个**（均为单人未确认分析，是否值得收录存疑）：
    - **#10652（JValue 隐式字符串化为空串）**：mklement0 正文有复现与机制描述；gregsdennis 只建议在 JsonSchema.Net 更新后重测，无人跟进。可候选 low `known_limitation`。
    - **#15465（模块作用域变量）**：Vacant0mens 给出 scriptblock 与脚本文件作用域不同的机制解释（单人、NONE、无确认）。可候选 low `root_cause`。
    - **#15679（自定义类属性顺序）**：IISResetMe 调查发现动态类型的成员顺序在 .NET Framework 下也不一致。可候选 low `known_limitation`（"成员顺序无保证"）。

## 系统性观察（供规则层修正）

1. **`is_maintainer` 的系统性误标——WG 身份被当成 maintainer**：11 条记录把 SeeminglyScience 标为 maintainer。切片原文的 `is_maintainer`（按 author_association）是对的，错误出在记录层抽取时把"WG 顶级声音"等同于 maintainer。建议：`is_maintainer` 只能来自 author_association（MEMBER/COLLABORATOR/OWNER）或附录 C 人名白名单；WG 发言人身份本身不是 maintainer 依据。另：其余 12 处同类程序 flag（lzybkr、daxian-dbw、anmenaga、powercode、vexx32）经核对是正确的（人名判定），不应"修正"切片。
2. **正文来源的 URL 误写**：PS-15235-1、PS-15279-1 均把正文作者配上了他人评论的 URL。抽取规则应明确：来源是 issue 正文时 URL 必须是 issue URL（无 `#issuecomment-` 后缀），不是随便一条评论链接。
3. **引用他人原话的转述风险**：PS-1912-3 把 vexx32 引用并反驳的 iSazonov 原话误记为 vexx32 本人的赞同。抽检时凡遇"X 同意/赞同/确认"类表述，应核对原文是否确为该作者的立场、而非其引用的他人文字。
4. **"未反驳 ≠ 确认"**：PS-7844-1 的 confidence_reason 曾把"maintainer 没有反驳"列为 high 依据之一。理由写作规范：high 依据只能是确认、佐证或复现，沉默不算。
5. **detail 与 confidence_reason 的一致性**：PS-8106-2 的 detail 称"未验证"而 reason 称"已确认有效"。抽检应增加一项：detail 与 reason 对同一事实（是否验证、谁验证）的表述是否一致。
6. **增强型 issue 的类型规则基本落地**：250 个 issue 中仅 2 条违规（均在 batch_01，均为 root_cause→design_decision），说明规则已生效；漏网集中在最早批次。

## 改动前后计数

| 维度 | 改动前 | 改动后 |
|---|---|---|
| 记录总数 | 385 | 385 |
| high / medium / low | 301 / 50 / 34 | 301 / 50 / 34 |
| root_cause / design_decision | 78 / 107 | 76 / 109 |
| 其余类型（answer 20、workaround 117、known_limitation 57、troubleshooting 6） | — | 不变 |
| status（resolved 39、workaround_available 121、known_limitation 142、by_design 40、not_planned 43） | — | 不变 |

分批置信度（改后）：batch_01 57/5/4、batch_02 44/13/12、batch_03 65/10/9、batch_04 77/11/2、batch_05 58/11/7（high/medium/low）。

## 程序校验（改后重跑，全部通过）

- 385 条记录，record_id 唯一；14 字段齐全；sources 非空；无 bot 来源；type/status/confidence 枚举合法；summary/detail/confidence_reason 非空；issue_title 与 slice 标题一致（去首尾空格后）；**全部 source URL 在对应 slice 中存在，且 author/author_association 与原文一致**（含新增的 2 条 endowdly 来源、1 条 mklement0 来源与 2 条 issue-URL 来源）。错误 0 项。

## 待主审 / 后续处理

- **本次只改了 batch 文件，未重新合并 `data/knowledge_base.json`、未重建 MVP**：多批并行核查进行中，此时合并会混入其他批次的中间状态；建议 33 批全部核查完成后再统一跑 `scripts/merge_batches.py` 并重建 MVP、重新上传。
- 零记录候选（#2884、#5579 较强；#10652、#15465、#15679 较弱）是否补录，由主审决定；本次按任务要求未自行补录。
- PS-1218-2 的初核标记已撤回（见"未改动的抽查结论"），无需处理。
