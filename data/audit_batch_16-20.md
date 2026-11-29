# 第二遍 AI 核查报告：batch_16–20（2026-11-27）

- **复核范围**：`data/knowledge_full_batch_16.json` 至 `data/knowledge_full_batch_20.json`，共 **261 条记录**（250 个 issue），另抽查 **55 个零记录 issue**（全部逐个浏览讨论串）。
- **事实来源**：`data/api_slices/slice_16.json` 至 `slice_20.json`（原始讨论串）；点赞数据 `data/comment_reactions.json`。
- **规则依据**：`docs/DESIGN.md` §3.5、§4（4.3/4.4/4.6）、附录 C；`data/author_weights.json`；`data/reactions_review.md`。
- **执行方式**：5 名复核员并行，每人一批，逐条对照原文核对后原位修正 batch 文件；主审先跑程序校验、后抽查复核员的关键改动、最后重跑校验并重合并知识库。各批小结：`/tmp/audit_batch_16.md`、`/tmp/audit_batch_17.md`、`/tmp/audit_batch_18.md`、`/tmp/audit_batch_19.md`、`/tmp/audit_batch_20.md`。
- **未增删记录**；未改 `record_id` / `issue_number` / `issue_url` / `labels` / `closed_at`。

## 总览

| 批次 | 记录数 | 改动记录数 | 内容修正 | 置信度升降 | 来源修正 | 零记录抽查 |
|---|---|---|---|---|---|---|
| 16 | 44 | 8（净） | 7 | 0 | 0 | 15/15，0 问题 |
| 17 | 64 | 15 | 4 | 0 | 12 条记录补 13 来源 | 5/5，0 问题 |
| 18 | 45 | 3 | 2 | 0 | 1 | 16/16，0 问题 |
| 19 | 53 | 22 | 21 | 1 降级 | 0 | 10/10，0 问题 |
| 20 | 55 | 10 | 4 | 1 降级 | 3 补来源 + 2 理由标注 | 9/9，1 疑似漏记 |
| **合计** | **261** | **58** | **38** | **2 降级、0 升级** | **16 条记录** | **55 个，1 问题** |

改动前后置信度（5 批合计）：high 220 → **218**，medium 29 → **31**，low 12 → 12。
类型变化：workaround 12→11、answer 10→11（仅 PS-24081-1，见下）；其余类型计数不变。

## 改动清单（按批，摘要；逐条依据见各批小结）

### batch_16（44 条，净改动 8 条）
- PS-24099-1：.NET one-liner 归属改回提问者本人（原误写为社区成员）。
- PS-24136-1：jhoneill（NONE）误写为 "contributor"，改为 "commenter"。
- PS-24137-1：SteveL-MSFT 的 "I believe again" 不得写死为 "twice"，改为 "more than once"。
- PS-24137-2：mklement0 的 "may be the better tool" 恢复 may；删除来源外补充的 VMBus 机制说明。
- PS-24090-2：补双方认可的绕法副作用 caveat（dotnet tools 目录优先会干扰用户自己的 overrides）。
- PS-24079-1：SO 链接归属改回 kilasuit（原误写为 reporter 展示）。
- PS-24081-1：type workaround → answer（status 保持 resolved；见下"C.2 例外"）。
- PS-24066-2：confidence_reason 措辞修正（"confirmed it helped" → "thanked him for it"，级别不变 high，依据是 mklement0 本人即 CONTRIBUTOR）。
- PS-24110-1：复核员删了 detail 里的 `Version=7.4.1.0` 称其"全串未出现"，主审抽查发现 issue 正文里有两段 FileNotFoundException 摘录，分别含 7.4.0.0 与 7.4.1.0，**已由主审纠回原状**（见"主审抽查"一节）。

### batch_17（64 条，改动 15 条）
- 内容修正 4 条：PS-24195-2（237dmitry 自报用的是 tar.gz 方法而非 slackbuilds 包本身）；PS-24272-1、PS-24354-1（CONTRIBUTOR reabr、kborowinski 误写为 "community member"）；PS-24361-2（confidence_reason 措辞易误读为提问者验证通过）。
- 来源补引 12 条记录、新增 13 条来源（jhoneill ×4、mklement0 ×3 等）：detail 点名某评论者的说法但 sources 未列该评论。
- 4 条无 maintainer 来源的 high 记录（PS-24220-1、PS-24327-1、PS-24342-1、PS-24358-1）全部有提问者明确确认，保留 high。

### batch_18（45 条，改动 3 条）
- PS-24477-1：补两条来源（rhubarb-geek-nz 的 NO_COLOR 说明、mklement0 的已知 open bug 列表）。
- PS-24508-1：删除未经证实的机制细节（"递归枚举到叶元素"，daxian-dbw 原文无此说）。
- PS-24386-1：detail 沿用来源笔误 `-EnumsAsString`，改为正确参数名 `-EnumsAsStrings`。
- PS-24462-1（high）保留：提问者明确确认并贴出改写后的函数；PS-24435-2（high）保留：点赞升级理由与原文相符。

### batch_19（53 条，改动 22 条；本轮错误最集中）
- **PS-24707-2 high → medium**：来源仅 NONE 用户；提问者只验证了 4 种形式中的 1 种；点赞 +1=2 未达标；与 PS-16941-2 同构的捆绑陷阱。
- 编造引文/细节 15 条以上：PS-24631-2（编造 kill.exe 精确命令行与 "Ctrl+Break"）、PS-24631-3（引文 "a nice-to-have but not a must-have" 实为 #24614 里的话）、PS-24636-1（编造报错文本与提问者确认引文）、PS-24642-1（编造 wsl 报错，且把提问者拒用 ssh 写成确认有效）、PS-24646-1（编造 "it works perfectly"）、PS-24650-1（错误的 `-split` 例子）、PS-24651-1（编造 "Daily"）、PS-24657-1（cmdlet 名、数字、关闭标签均错）、PS-24662-1（编造报错与确认）、PS-24696-1（版本号 2.3.5 不存在、归属错误）、PS-24697-1（编造复现例子）、PS-24707-1（编造确认引文）、PS-24634-1/2、PS-24635-1（编造 `Show-Example` 函数）、PS-24637-1/2（#24708 跨 issue 污染，见下）、PS-24623-1、PS-24633-1（"提问者同意接受 NtpTime"无依据）、PS-24673-1（关闭标签与提议者归属错误）、PS-24687-1（Wait-Event 仅为 hearsay，漏提问者异议）、PS-24699-1、PS-24602-1（"will be fixed" 写成完成时）。

### batch_20（55 条，改动 10 条）
- **PS-24744-2 high → medium**：workaround 由提问者本人自写自证，无独立确认；MartinGC94 只确认了底层 bug，未确认 workaround。
- PS-24838-1：删除跨 issue 植入的 "#24839 重构将共享引号处理逻辑"分句（#24839 在 #24838 全串中一次未出现）。
- PS-24827-1：status known_limitation → resolved（查明为旧安全产品残留，提问者亲自确认并关闭）。
- PS-24891-1：".NET 10" 前瞻预测不得写成既定事实；PS-24895-1："docs should be updated" 不得写成已更新。
- 来源补全 3 条（PS-24796-1、PS-24886-1、PS-24760-1）；PS-24878-1/2 的 confidence_reason 追加点赞依据标注（Marc013 +1=6 支撑主结论；OddMathisenNOV +1=6 只支撑 -NonInteractive 观察）。
- 8 条无 maintainer 来源的 high 记录：7 条保留（均有提问者明确确认），1 条降级（PS-24744-2）。

## 主审抽查与纠回

主审抽查了复核员的关键改动（逐条核对原文），其中 **1 处复核员误改被纠回**：
- **PS-24110-1（batch_16）**：复核员称 detail 里的 `Version=7.4.1.0` 在全讨论串中一次也未出现而删除。主审核查发现 #24110 正文含两段 FileNotFoundException 摘录，分别写 `Version=7.4.0.0` 与 `Version=7.4.1.0`，原记录写法正确。已由主审把 detail 恢复为 `(e.g. Version=7.4.0.0/7.4.1.0)`。教训：复核员的"全串检索无此串"类断言本身也须复核，不可轻信。

其余抽查均通过：PS-24081-1（类型改 answer）、PS-24744-2、PS-24707-2（两处降级及理由）、PS-24642-1、PS-24631-3、PS-24838-1（编造内容已删）、PS-24220-1、PS-24358-1（来源补引到位）、PS-24508-1、PS-24477-1、PS-24195-2、PS-24650-1。

## 重点疑点复核结论（程序校验 flag 的 16 条 high 记录）

复核前程序校验 flag 出 16 条 high 记录无 maintainer/COLLABORATOR/CONTRIBUTOR/sdwheeler 来源。人工逐条确认后：
- **14 条保留 high**：依据均为提问者明确确认（batch_17 的 4 条、batch_18 的 PS-24462-1、batch_20 的 7 条），或点赞依据（batch_18 的 PS-24435-2、batch_20 的 PS-24878-1/2，均已核对 reactions 数据与原文相符）。
- **2 条降级为 medium**：PS-24707-2（捆绑未验证形式）、PS-24744-2（提问者自写自证）。

## 零记录 issue 抽查（55 个）

- 54 个合理（逐个浏览，理由见各批小结：误投模板、无评论、重复、无诊断、外部 repo 问题、发布 checklist、已在别处覆盖等）。
- **1 个问题：#24836 疑似漏记**（见下）。
- 边缘但维持零记录（复核员建议不补）：#24051（`-is [object]` 空数组失效，contributor 说法与反例冲突、无定论）、#24111（kilasuit 未验证的 winget 推测）、#24773（body-only 期望陈述、无原因）、#24700（ANSI 颜色猜测未确认）。
- #24338 的"语料缺口"判断经核实属实：标签虽有 Resolution-Declined + WG-Reviewed，但线程内无任何 maintainer/WG 留言、无拒绝理由。

## 疑似漏掉的知识清单（均未自行补录，请主审定夺）

1. **#24836（建议补一条 low root_cause）**：maintainer jshigetomi（COLLABORATOR）在正文中明确给出因果——`$PSNativeCommandArgumentPassing` 已不再是 experimental feature，致 NativeCommandArguments.Tests.ps1 第 8 行条件检查使测试失败（附 blame 链接）。先例：本批 PS-24756-1、PS-24873-1（body-only 诊断抽为 low root_cause）。status 建议 known_limitation。
2. **#24527（可补一条 medium/low answer 或 root_cause，主审定夺）**：mklement0（CONTRIBUTOR）解释了 default-verb 特性（输入 `module` 时补 `Get-` 前缀调用 `Get-Module`，可被同名命令抢占）。未补理由：与 issue 诉求（Environment Modules 集成）边缘相关、无提问者确认。
3. #24462 的 santisq 第二条评论（`-split` 优于 `.Split()`）：可补进 PS-24462-1 detail 末尾，或忽略。
4. 其余边缘项（#24051、#24111、#24773、#24700、#24293、#24333、#24407 等）复核员均建议不补，理由见各批小结。

## 同 issue 内 high 记录矛盾

无。5 批共检查全部多记录 issue（16 批 8 个、17 批 5 个、18 批 10 个、19 批 11 个、20 批 13 个），结论均为互补（根因+绕法 / 决策+绕法 / 回答+绕法），无矛盾。

## C.2 例外（PS-24081-1，供规则层定夺）

#24081 是 Issue-Enhancement issue（"Add mechanism to more easily download a build artifact"），以 Resolution-Fixed 关闭（kilasuit 发布 BuildDownloader 后关闭）。记录原 type 为 workaround，复核员改为 answer，理由：workaround 按 §3.5 是"未修复问题时的绕过方法"，与 status=resolved 自相矛盾；而记录内容（已有 UI 路径 + 新工具）是对"如何下载 PR 构建产物"的直接回答。
此改动使该记录违反附录 C.2 的字面限制（Enhancement issue 只抽 design_decision / known_limitation / workaround 三类）。主审认为改动合理：C.2 的意图是别从未定论的功能需求里抽规格，而此处需求已实现并关闭 fixed，workaround 在语义上不可能，answer 是唯一自洽的类型。建议规则层明确：**已实现并以 Resolution-Fixed 关闭的 Enhancement issue，允许抽 answer 类型**，或在 C.2 中写明该例外。改动保留，未回退。

## 系统性问题（供规则层修正）

按出现频次排序，均已记入各批小结：

1. **编造引文与细节**（最严重，batch_19 占 15 条以上）：把合理推断写成"原文如此"；编造报错文本、版本号、代码、例子、提问者确认引文。建议：抽取 prompt 增加"引文必须逐字来自本 issue 讨论串"的硬性校验；复核时对引号内容做自动化原文匹配。
2. **"提问者确认"被系统性夸大**（batch_19 多条）：礼貌致谢、无回复、甚至明确拒绝（如 #24642 提问者拒用 ssh）都被写成"确认有效"。建议：reporter-confirmation 以"提问者明确说某方法有效/已解决"为准，致谢、无回复均不计。
3. **detail 点名引用但 sources 缺对应评论**（batch_17 占 12 条记录、batch_18、batch_20 各有数条）：建议规则：detail/summary 每点名一位评论者的说法，必须将其评论列入 sources。
4. **捆绑陷阱再现**（PS-24707-2、PS-24744-2）：已验证 + 未验证内容捆绑给 high；提问者自写自证不能单独支撑 high（§3.5 的"提问者明确回复解决了"应明确只适用于提问者确认**他人**给出的答案/绕法）。建议把 PS-24707-2 与 PS-16941-2 并列写入 §3.5 的明文示例。
5. **跨 issue 污染**：#24708（属 #24697）被写进 #24637 的两条记录；#24839 被写进 #24838；#24614 的引文被写进 #24631-3。建议：记录中出现的其他 issue 号须校验其与本 issue 的关联；跨 issue 事实只能出现在 detail 的"另见/佐证"位置且须有本 thread 内的锚点，不得作为核心结论。
6. **"will be fixed" 写成完成时**（PS-24602-1、PS-24895-1 等）：无合并/发布证据时不得写完成时。
7. **Hedging 丢失**：may / I believe / probably 被写成肯定结论（batch_16 的 PS-24137-1/2）。建议：来源句含 hedging 时 summary/detail 保留同等 hedging。
8. **身份称谓与 association 不一致**：NONE 用户写成 "contributor"（PS-24136-1）；CONTRIBUTOR 写成 "community member"（PS-24272-1、PS-24354-1）。建议：detail/summary 中身份词必须与该评论的 author_association 一致。
9. **"In-PR + completed 关闭 ⇒ status=resolved" 口径未明确**（batch_20 的 PS-24740-2、PS-24744-1、PS-24838-1、PS-24904-1）：thread 内未点名修复 PR 或发布版本，记录只得写"thread names no fixing PR or version"自我保留。建议规则层二选一：(a) resolved 须有 thread 内点名的 PR/版本号，否则改标 known_limitation 或 workaround_available；(b) 明确 In-PR 标签 + completed 关闭即为已修复的充分证据，并在 confidence_reason 中写明该推断链。
10. **转述中的来源笔误**：参数名/变量名应以正确拼写为准，不跟随来源笔误（PS-24386-1 的 `-EnumsAsString` 已修正；PS-24468-2 的 `$env:VCPK_ROOT` 抽取时已正确纠正为 `$env:VCPKG_ROOT`）。

## 数据说明

- slice 的评论 `is_maintainer` 字段是窄口径（只标 MEMBER/OWNER，不标 COLLABORATOR），记录里 COLLABORATOR 来源标 `is_maintainer=true` 是正确的（附录 C 规定 COLLABORATOR 计为 maintainer），复核中未动；sdwheeler 来源标 `is_maintainer=true` 同样合规（等同 maintainer 确认）。
- 程序校验（复核后重跑，5 批）：record_id 唯一、14 字段齐全、sources 非空、无 bot 来源、无来源 URL 失效、无作者/association 错配、无标题/标签/关闭时间错配，全部通过。剩余机械 flag 均为已人工确认的项：16 条 high 记录的 reporter-confirmation / 点赞依据（见"重点疑点"一节），以及 PS-24081-1 的 C.2 例外（见上）。
- 知识库已用 `scripts/merge_batches.py` 重合并：`data/knowledge_base.json` 共 2,019 条记录，与 batch 文件一致（已校验 batch_16–20 的记录与合并后文件逐条相同）。注意：合并时其他批次亦有并行的复核改动，全库置信度计数（high 1625 / medium 280 / low 114）包含并行批次的改动，不全是本轮 5 批的贡献；本轮 5 批自身的计数见"总览"表。

## 改动前后计数（本轮 5 批）

| 批次 | 改动前 high/medium/low | 改动后 high/medium/low |
|---|---|---|
| 16 | 40 / 3 / 1 | 40 / 3 / 1 |
| 17 | 56 / 4 / 4 | 56 / 4 / 4 |
| 18 | 37 / 6 / 2 | 37 / 6 / 2 |
| 19 | 41 / 10 / 2 | 40 / 11 / 2 |
| 20 | 46 / 6 / 3 | 45 / 7 / 3 |
| **合计** | **220 / 29 / 12** | **218 / 31 / 12** |
