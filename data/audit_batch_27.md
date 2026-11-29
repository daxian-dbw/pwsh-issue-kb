# batch_27 第二遍复核报告

- 复核范围：`data/knowledge_full_batch_27.json`，45 条记录；事实来源 `data/api_slices/slice_27.json`（50 个 issue）。
- 复核方式：逐条对照 slice 原文（标题、正文、全部评论，含 author 与 author_association）；核对 `data/comment_reactions.json` 中的点赞数据；跑程序校验（见末尾）。
- 置信度计数：改动前 high 38 / medium 6 / low 1；改动后 **high 37 / medium 7 / low 1**。

## 改动清单（共 4 条记录）

### 1. PS-26204-1（answer，high 不变）——内容修正 + 来源修正
- **改了什么**：detail 删去两句话——(a) "Maintainer iSazonov added that this code is never compiled, Microsoft shared the code for information only, and \"we shouldn't change the code.\""；(b) "A follow-up question about ignoring src/Microsoft.PowerShell.LocalAccounts/ for CodeFactor was left unanswered in-thread."；confidence_reason 删去 iSazonov 部分，只保留 TravisEz13；sources 删去 iSazonov（`#issuecomment-3413656011`）那一项，只留 TravisEz13。
- **为什么**：两句话都张冠李戴，属相邻 issue #26238 的内容，不是 #26204 的。slice 里 #26204 的 iSazonov 评论（`#issuecomment-3413656011`）原文是 "@gaurav123-4 The issue is remainder for MSFT team only…"，根本没提 "never compiled"；"never compiled" 的原话出自 #26238 的 iSazonov 评论（`#issuecomment-3419674888`），CodeFactor 追问（xtqqczze）同样出自 #26238。原记录的引用 URL 本身在 slice 里存在（故程序校验能通过），但所引评论支撑不了所写结论，属于"引用指向正确评论、内容却属另一 issue"的串话错误。
- **依据**：slice_27.json 中 #26204 的全部 4 条评论与 #26238 的评论对照。

### 2. PS-26377-2（workaround）——置信度 high → medium + 状态 known_limitation → workaround_available
- **改了什么**：confidence high → medium；status known_limitation → workaround_available；confidence_reason 改为 "Workaround stated and tested by the reporter Jaykul (CONTRIBUTOR) in the issue body; no maintainer or independent confirmation of this workaround in-thread."（detail 本来就已写明无 maintainer 确认，未动）。
- **为什么**：(a) 状态：该记录是 workaround，问题本身未修复（WG 结论是等 .NET 修复），按规则"有绕法但未修复 = workaround_available"，原 status known_limitation 错误。(b) 置信度：唯一依据是提问者 Jaykul 本人在 issue 正文里自述 "explicitly pass UserKeySet … then it works"，无 maintainer、无第二人确认。提问者正文自述不等于独立确认；同批 PS-26456-1 / PS-26462-1 / PS-26464-1（同样是 CONTRIBUTOR 提问者正文自述 + 完整复现）均只给了 medium，本条原先给 high 造成批内标准不一。本次统一为：正文自述 ≠ 独立确认，单人自述无独立确认者最高 medium。

### 3. PS-26458-1（root_cause，high 不变，status resolved 不变）——内容修正（摘要措辞）
- **改了什么**：summary 由 "…; fixed by PR #26457" 改为 "…; fix PR #26457 corrects the base-class handling"；confidence_reason 补写 "merge status of the PR is not confirmed in-thread."
- **为什么**：唯一来源是提问者 yotsuda 的评论 "This issue will be fixed by PR #26457…"，即 PR 尚待合并的展望性表述，detail 自己也承认 "The merge status of PR #26457 is not confirmed in-thread"。摘要断言 "fixed by" 与 detail 自相矛盾。改后摘要只写来源实际说的话（PR 修正了基类处理），不再断言已合并/已修复。status 维持 resolved：issue 在该评论当天以 completed 关闭，与同批 PS-26277-1（maintainer 承诺修 + 随即关闭 → resolved）处理一致，留待主审注意（见下）。

### 4. PS-26381-1（answer，high 不变）——内容修正（出处精确化）
- **改了什么**：detail 中 daxian-dbw 的结论后补 "(quoting a ChatGPT explanation)"。
- **为什么**：daxian-dbw 的评论原文以 "According to ChatGPT, this error indicates: …" 开头，再由他本人背书 "So, this is not related to PowerShell, but more of an OS issue"。原记录写 "Maintainer daxian-dbw confirmed…" 省略了 ChatGPT 这一环，有夸大 maintainer 独立诊断之嫌；补注后仍为 high（maintainer 明确背书了结论），只是出处更诚实。

## 未改动的抽查结论（其余 41 条）

逐条核对了其余 41 条的 type / status / summary / detail / sources / confidence，结论：无其他错误。

- **引用**：全部 source URL 均指向 slice 里真实存在的评论或 issue 本体，author 与 author_association 与原文一致；无 bot 来源（`microsoft-github-policy-service[bot]` 的评论均未被引用）。
- **点赞核对**：查 `data/comment_reactions.json`，6 条 medium 记录的来源评论 +1 最高仅为 1（PS-26287-2 的 jhoneill 评论 +1=1），无一满足"单一来源评论 +1 ≥ 5 且实质且确认"的升 high 条件；全部 45 条记录的来源评论均无 -1 争议。唯一 +1 ≥ 5 的来源是 PS-26261-1 的 kilasuit 评论（+1=7），该记录本来就是 maintainer 确认的 high，不受影响。
- **同 issue high 记录矛盾检查**：同一 issue 的多条 high 记录（26283-1/-2、26317-1/-2、26325-1/-2、26422-1/-2、26377-1/-2、26287-1/-2）结论互相一致，无矛盾。另注意 PS-26422-1 的 detail 已正确处理了 #26432 的推翻关系（Legacy 模式主张先提出、后由 mklement0 自己在 #26432 撤回），与 PS-26432-1 一致。
- **抽查通过的要点（抽样列举）**：PS-26179-1（daxian-dbw 的 .NET 对照实验与文档 issue #12450 属实）、PS-26283-1（"verified on 7.4 and 7.6" 出自正文 "[Update by @daxian-dbw]"，归属正确）、PS-26325-1/-2（7.6.0.0/7.6.2.0 的后续复发有 copdips 与 mr-salty 的评论佐证）、PS-26422-2（Start-Process #5576 之说出自 mklement0 评论原文）、PS-26375-2（help 函数的 pager 逻辑逐句与正文引用的定义一致，包括按宽度格式化）、PS-26287-1（SeeminglyScience 转述 Engine WG 决定，WG 声音按行为加权，high 合规）、PS-26319-1（mklement0 给绕法 + 提问者 teramako 明确确认有效，high 合规）。
- **留待主审注意的判断（未改动，但有保留）**：
  - PS-26277-1 status resolved：唯一依据是 daxian-dbw "I will submit a fix soon" + 修复 PR #26286 被提及、随后 issue 关闭；合并状态在 thread 内未证实。与 PS-26458-1 同类情形，批内处理一致，维持 resolved。
  - PS-26228-1 status known_limitation：issue 标签为 Resolution-Fixed，但 thread 内未出现任何修复 PR，maintainer 最后表态是"在 Ubuntu 24.04 / openssh 9.6p1 上无法复现，疑与发行版/ssh 版本有关"；记录如实写明了"无修复 PR 可引"，维持 known_limitation 不改为 resolved。
  - PS-26228-1 未抽 kasini3000 的绕法（nohup+sleep、ThreadJob 超时）与 Nicarex 的 fork 修复：前者是单人未验证建议，后者无 fork 链接、无 PR，不可核实，跳过合理。

## 零记录 issue 抽查（16 个逐个浏览）

| issue | 结论 |
|---|---|
| 26259 Copilot instructions | 合理。元任务，iSazonov 一句 "Done in #26253"，无 PowerShell 知识。 |
| 26262 升级通知后冻结 | 合理。仅一条 bot 评论，无任何诊断。 |
| 26265 verify-labels 需审批 | **疑似漏记**。TravisEz13（MEMBER）明确回复 "We cannot change this policy."，属 maintainer 对仓库流程的 by-design 回答；同批 #26204/#26238 的同类元问题都被抽成了 answer 记录。建议主审决定是否补一条 answer（by_design）。 |
| 26272 7.5.4 启动 CLR 崩溃 | 合理。仅提问者与一条 "profile 里有模块吗" 的追问，无诊断结论。 |
| 26284 延迟一周再提示更新 | 合理。纯功能需求（Issue-Enhancement），以 duplicate（#25354）关闭，无结论。注：alirobe 在一条较晚评论称 "#27215 resolved this"，属闭后评论且未经核实，未作记录。 |
| 26303 Add-WindowsCapability 0x800f0950 | 边缘合理。提问者自报升到 Windows build 27975 后恢复，单人自述、无 maintainer 确认，且属 Windows 问题而非 PowerShell；未抽。 |
| 26307 Select-String OnlyMatches | 边缘。mklement0 指出 #7712 早已立项（拟加 -OnlyMatching 开关、up-for-grabs），属有用的重复指向；但本批对 duplicate issue 一贯跳过（26284、26452 同例），故未抽，主审可酌定。 |
| 26349 merge conflict 标记 workflow | 合理。仅一条 bot 评论，无讨论。 |
| 26366 Feedback Hub 无 5.1 分类 | **疑似漏记**。TravisEz13（MEMBER）用截图指出了 Feedback Hub 里可提交 5.1 反馈的入口，属 maintainer 的路由回答，与已抽的 PS-26410-1（mklement0 路由到 Feedback Hub）同类。截图内容在文本 slice 里不可读，记录价值有限，但建议主审决定是否补一条 answer。 |
| 26370 winget 安装挂起 | 合理。提问者自报"一系列重启后自行恢复"，无诊断。 |
| 26373 断点 step over 外部命令 | 合理。仅 theJasonHelmick（COLLABORATOR）一句 "we will investigate"，无结论。 |
| 26374 子 shell PipelineStoppedException | 合理。两位 maintainer（SeeminglyScience、daxian-dbw）均无法复现；SeeminglyScience 猜测 profile/安全软件，未验证。 |
| 26378 topstepx 连接不上 | 合理。SeeminglyScience 仅要求补充复现步骤，无结论；且疑似与本仓库无关。 |
| 26385 backport #26365 到 7.4 | 合理。backport 任务单，零评论。 |
| 26411 runCodesignValidationInjection 停用 | 合理。零评论，无讨论。 |
| 26452 `-i.bk` 被错误分词 | 边缘。mklement0（CONTRIBUTOR）确认这是与 #6291 相同的已知长期问题，SeeminglyScience 称在原 issue 跟踪；按本批跳过 duplicate 的一贯做法未抽。主审如决定补，宜为 known_limitation（指回 #6291），而非独立 root_cause。 |

小结：16 个中 11 个零记录明确合理，3 个边缘（26303、26307、26452），**2 个疑似漏记（26265、26366）**。

## 疑似漏掉的知识清单（未补录，按任务要求只记入报告）

1. **#26265**：`verify-labels` workflow 审批要求无法更改（政策原因），TravisEz13（MEMBER）确认。候选类型 answer / by_design，high。
2. **#26366**：Windows PowerShell 5.1 反馈在 Feedback Hub 的提交入口（TravisEz13 截图指出），候选类型 answer，high（截图文本不可读，需主审在原文核对截图内容后决定）。
3. **#26452（边缘）**：`sed -i.bk` 一类以 `-` 开头含 `.` 的参数被 PowerShell 在第一个 `.` 处断开，是 #6291 的已知长期问题（mklement0 确认）。候选类型 known_limitation，指回 #6291。
4. **#26307（边缘）**：Select-String 加 `-OnlyMatching` 开关的提议早在 #7712 立项并标记 up-for-grabs。候选类型为重复指向，不建议单独成记录，除非主审改 duplicate 处理口径。
5. **#26228（已抽 issue 内的未抽内容）**：Nicarex 的 fork 修复（自称一行改动加错误处理）无 fork 链接、无 PR，不可核实，故未抽；如后续出现 PR 可补。

## 系统性问题（请主审注意）

1. **跨 issue 串话（本次最严重）**：PS-26204-1 把 #26238 的 maintainer 表态（iSazonov "never compiled"）与追问（CodeFactor）写进了 #26204。两个 issue 同属 "Issue-Meta"、同一提问者（xtqqczze）、相邻编号，极易串。建议主审抽查其他批次是否存在同类"引用 URL 正确、内容属另一 issue"的串话错误——程序校验拦不住这类错误，只能靠人工对照。
2. **"提问者正文自述"与"确认"的界限批内不一**：本批原先把 Jaykul 正文自述的 workaround 判 high，却把 yotsuda 正文自述的三个复现判 medium。本次已统一为"正文自述 ≠ 独立确认"（PS-26377-2 降为 medium）；请主审确认这条口径是否适用于其他批次（若适用，凡仅凭提问者正文自述给 high 的记录都应复核）。
3. **摘要 "fixed by PR #…" 的措辞**：PS-26458-1 摘要断言已修复而 detail 承认合并未证实，属摘要与 detail 自相矛盾；同类 PS-26277-1 摘要措辞谨慎（"fix promised"）。建议统一：摘要只写来源实际说的话（"PR #X 修正了…"），合并与否以 detail 为准。

## 程序校验

改动后运行任务给出的校验脚本（record_id 唯一、14 字段齐全、sources 非空、无 bot 来源、所有 source URL 在 slice 里存在且 author/association 一致），结果：`OK 45 records`。
