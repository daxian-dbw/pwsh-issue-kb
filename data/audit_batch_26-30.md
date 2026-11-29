# 第二遍核查总报告：batch_26–30（2026-11-27）

## 范围与方法
- 对象：`data/knowledge_full_batch_26.json` 至 `data/knowledge_full_batch_30.json`，**286 条记录**（250 个 issue 有记录；5 个 slice 共 250 个 issue），对照 `data/api_slices/slice_26.json` 至 `slice_30.json` 原文逐条核对。
- 分工：5 名核查员各负责一批，逐条对照讨论串原文（标题、正文、全部评论，含 author 与 author_association），核对点赞数据（`data/comment_reactions.json`），逐个浏览零记录 issue；主审抽查了每批最值得看的改动，复核了全部计数。
- 规则：DESIGN.md §3.5、§4.3–§4.6、附录 C；`data/author_weights.json`；`data/reactions_review.md`（点赞规则：单一来源评论 +1 ≥ 5 且内容实质+有确认）。
- 分批报告：`data/audit_batch_26.md`、`data/audit_batch_27.md`、`data/audit_batch_28.md`、`data/audit_batch_29.md`、`data/audit_batch_30.md`（含每条改动的原文依据）。

## 程序校验（主审统一跑过，全部通过）
- 286 条记录：record_id 唯一、14 字段齐全、sources 非空、无 bot 来源、全部 source URL 在对应 slice 内真实存在且 author/association 一致、`is_maintainer` 标志与 association 一致。
- 合并：已用 `scripts/merge_batches.py` 重合并 `data/knowledge_base.json`。注意：合并时其他批次的并行核查也在改动各自的 batch 文件，因此合并后全库计数（high 1,625 / medium 280 / low 114）包含其他波次的同期改动，不全是本轮的；本轮 5 批自身的净变化见下表。
- 正式评估重测：**55/60 不变**（duplicate 25/25、QA 19/20、decision 11/12、abstain 0/3，Recall@5 0.96、MRR 0.87）——置信度与措辞修正不影响 BM25 排序，属预期内。

## 改动总览

| 批次 | 记录数 | 改动记录数 | high→medium 降级 | 内容修正 | 来源修正（记录数） | status 修正 | type 修正 |
|---|---|---|---|---|---|---|---|
| 26 | 49 | 24 | 2 | 3 | 20（补 28 条 source） | 1 | 0 |
| 27 | 45 | 4 | 1 | 3 | 1（删 1 条错 source） | 1 | 0 |
| 28 | 65 | 8 | 4 | 2 | 2 | 0 | 0 |
| 29 | 67 | 12 | 0 | 4 | 9（补 11 条 source） | 2 | 1 |
| 30 | 60 | 8 | 0 | 6 | 2 | 0 | 0 |
| **合计** | **286** | **56** | **7** | **18** | **34** | **4** | **1** |

注：分类有重叠（一条记录可同时有内容+来源+置信度改动，如 PS-26377-2、PS-26204-1）。置信度升级 0 条；无增删记录。

### 置信度计数（5 批合计）
- 改动前：high 233 / medium 37 / low 16
- 改动后：high 226 / medium 44 / low 16
- 净变化：high −7，medium +7，low 不变。

## 改动清单（按批次，完整依据见各分批报告）

### batch_26（24 条）
- **降级 2 条**：PS-26078-2（提问者只说 "mostly acceptable workaround"，带保留的接受≠明确"解决了"）；PS-26137-1（根因仅是提问者 xtqqczze 在正文的一句话自述，全串零评论无人确认；CONTRIBUTOR 自述≠"确认"）。
- **状态 1 条**：PS-25970-1 resolved→workaround_available（提问者按引号修正后仍在报错，问题本身未修复）。
- **内容 3 条**：PS-25958-2（截断的 type-accelerator 命令按原文补全管道）；PS-26068-1（"most likely explanation" 写成定论，改回限定）；PS-26072-1（无来源的"stale localized help content"因果断言删除）。
- **来源补全 20 条记录、28 条 source**：detail/summary 中已有断言未被所引来源覆盖，逐条补齐（多为正文内容、同一作者另一条评论、另一评论者的补充句）。原有来源全部正确，无 bot、无编造 URL。

### batch_27（4 条）
- **PS-26204-1（最严重，跨 issue 串话）**：detail 把相邻 issue #26238 的 maintainer 表态（iSazonov "never compiled"）与 CodeFactor 追问写进了 #26204；#26204 里 iSazonov 原文只是"这是 MSFT 内部事项"。已删去两句、删去 iSazonov 来源、confidence_reason 只留 TravisEz13。程序校验拦不住这类"URL 正确、内容属另一 issue"的错误（两个 issue 同属 Issue-Meta、同一提问者、相邻编号）。
- **PS-26377-2（降级+状态双改）**：high→medium（唯一依据是提问者 Jaykul 正文自述，无 maintainer、无第二人确认；同批三个同类自述只给 medium，批内标准不一，本次统一为"正文自述 ≠ 独立确认"）；known_limitation→workaround_available。
- **PS-26458-1**：摘要 "fixed by PR #26457" 改为 "fix PR #26457 corrects the base-class handling"（唯一来源是"will be fixed"的展望性表述，合并未证实；detail 自己也承认）。
- **PS-26381-1**：daxian-dbw 结论后补 "(quoting a ChatGPT explanation)"（原文以 "According to ChatGPT…" 开头再由他背书，原记录省略有夸大之嫌；high 不变）。

### batch_28（8 条）
- **降级 4 条（全部同因：hedging 当确认）**：PS-26476-1（mklement0 原话 "I'm guessing"）；PS-26480-1（原称两位 maintainer "agreed"，实际 TobiasPSP 明确反对、只作条件性接受）；PS-26473-2（daxian-dbw "I guess / I don't think"，并把确认推给 PSResourceGet，提问者还反驳了）；PS-26659-1（daxian-dbw "it could be what you need / Can you try it"，提问者从未确认试过）。
- **内容 2 条**：PS-26497-1（摘要把"提议中的修复"写成"已落地的修复"，PR #25866 未合入 7.4/7.5，backport 只是承诺；high 保留）；PS-26636-3（删除 detail 末尾泄漏的 schema 术语 "The issue state_reason is not_planned."）。
- **来源 2 条**：PS-26638-1（补 237dmitry 评论：Win11 24H2/gsudo 事实的真正出处）；PS-26651-1（补 kilasuit 的 June community call 评论）。

### batch_29（12 条）
- **PS-26667-2**：summary 把 mklement0 的 "I'm not aware of the latter calling the former" 写成确定性否定 "does not call"，提问者明确反驳了该推断；该条评论是全批唯一带 -1 的 high 来源。已按原文降调、补记分歧、补引提问者评论（其 7.5.4 无警告的确认此前未被引用）。high 不变（核心已验证事实由 CONTRIBUTOR 实测确认）。
- **PS-26784-1**：status known_limitation→resolved（带 `Resolution-Fixed` 标签）；删除与标签矛盾的"无合并确认"表述；补引 jborean93 的修复 diff 评论与 KalleOlaviNiemitalo 的 SharpLab 解释。
- **PS-26704-1**：status known_limitation→resolved（同上，凭 `Resolution-Fixed` 标签；串内无合并确认，见"待定夺"）。
- **PS-26756-1**：detail 擅自把来源命令路径 `/opt/microsoft/powershell/` 改成提问者的 `/opt/microsoft/powershell/7/`，已改回原文；补引 daxian-dbw 无法复现及关闭的两条评论。
- **PS-26725-4**：detail 明确绕法函数代码不在本串内、而是链接在 dotnet/runtime 评论中；补引 AkitoTheGambler 评论。low 不变。
- **PS-26749-3**：type troubleshooting→root_cause（内容是成因分析，未给任何诊断步骤）。
- **来源补全 7 条**：PS-26738-1、PS-26738-2、PS-26747-1、PS-26916-2、PS-26919-1（各补 1 条未引用的事实出处；另 PS-26667-2、PS-26784-1、PS-26756-1、PS-26725-4 的补源见上）。

### batch_30（8 条）
- **PS-26950-3（性质最重）**：detail 的 `New-Variable` 命令是拼合产物（名字、值都换了），改为 kilasuit 原文（变量名 RYPSPath、值 $PSProcessPath）；$PSHOME 一句的出处 MartinGC94 评论补进 sources。high 不变。
- **PS-27058-3**：workaround 的 detail 只有描述没有命令，补入修正后的 Get-SecureBootUEFI one-liner 原文。medium 不变。
- **PS-27088-1**："每文件一次网络请求"是 rhubarb-geek-nz 的推测（"It may be"），原记录写成事实，改为归属式表述。high 不变。
- **PS-27199-1**：summary "fixed upstream by PowerShell-Native#115" 言过其实（daxian-dbw 原文是 "should resolve"，且 7.6.6 仍受影响），改为 "expected to be fixed upstream"。high、status workaround_available 不变。
- **PS-27251-1**：jborean93 的机制解释原文是 "most likely"，原记录写成已验证，补限定词并同步 confidence_reason（他验证的是 .NET delegate 绕法有效，而非机制本身）。high 不变。
- **PS-27260-2**：mklement0 的 `.Trim()` 方案原文是 "I would expect … to work"，detail 的 "works" 改为 "expects … to handle"。medium 不变。
- **PS-27295-2**：detail 末句 winget 滞后出自 SeeminglyScience 另一条评论，原 sources 未收，补进。high 不变。
- **PS-27342-1**：mklement0 的 Hyper-V 归属原文是个提问（"Does your suggestion pertain to…?"），报告者从未确认，原记录写成既定事实，改为条件式表述。high 不变。

## 未改动的抽查结论
- 其余 230 条逐条核对无错误。抽样通过的要点见各分批报告（如 batch_28 对多条长评论的逐字核实、batch_29 对 59 条 high 的逐条依据核对、batch_30 对 40 条 high 与 17 条 medium 的边界判定）。
- 同一 issue 内两条 high 记录结论矛盾：**0 处**。唯一张力在 #26176：PS-26176-1（high，"guest 打全补丁"）与 PS-26176-2（medium，"九月 KB 致 abort"）方向相反；因 -2 仅为 medium 且 detail 已注明未确认，不构成 high-high 矛盾，保留现状。
- 点赞核对：全部 5 批的 medium/low 记录来源评论，最高 +1 均未达 +1 ≥ 5 门槛（最高为 +1=2），无应升未升；全部 high 来源中仅 PS-26667-2 的 mklement0 评论带 -1 × 1（提问者对其推断的异议，已在记录中记入分歧），其余无 -1 争议。

## 零记录 issue 抽查（68 个，逐个浏览讨论串）
- **有问题 7 个（疑似漏记，未补录）**，边界 2 个，其余 59 个零记录合理。
- batch_26（17 个）：疑似漏记 2 个——#26071（mklement0 指向 about_Comment_Based_Help 的文档指针）、#26113（`github-action-markdown-link-check` 弃用、改用 tcort fork、已在 commit 0e90b57e 移除）；边界 1 个——#26162（Chocolatey 第三方 TabExpansion 的 low 路由记录，与 PS-25878-1 模式相同）。
- batch_27（16 个）：疑似漏记 2 个——#26265（TravisEz13 明确回复 verify-labels 审批要求"无法更改政策"，同类元问题本批都抽了）、#26366（TravisEz13 用截图指出 Feedback Hub 里 5.1 反馈入口，与已抽的 PS-26410-1 同类，但截图文本不可读）；边缘 3 个——#26303（提问者自报升 Windows 版本后恢复）、#26307（指向 #7712 的 -OnlyMatching 立项）、#26452（-i.bk 分词问题即 #6291 已知问题）。
- batch_28（11 个）：疑似漏记 3 个——#26498（daxian-dbw 让去 VS 提 issue，与已抽的 PS-26476-1 同形态）、#26648（mklement0 让去 PSReadLine repo，提问者接受）、#26635（ConvertTo-Json Guid 不一致，与 #26636 是同一 ETS 根因的不同实例，mklement0 已指为 #19185 的 duplicate）；边界 1 个——#26640（andyleejordan 定性 duplicate of #24076，但串内无其他实质内容）。
- batch_29（11 个）：**0 个问题**。#26698/#26699 为已知的 prompt-injection 式 spam issue，仅作数据看，未执行其中任何内容，零记录正确。
- batch_30（13 个）：**0 个问题**。#27345 与 #27344 正文逐字重复，知识已由 #27344 的记录覆盖；#27296/#27297 为 spam issue，零记录正确。

## 疑似漏掉的知识清单（未补录，供主审定夺）
1. #26071：answer（low/medium）——撰写 comment-based help 请看 about_Comment_Based_Help，文档反馈去 PowerShell-Docs（mklement0）。
2. #26113：answer/root_cause——`github-action-markdown-link-check` 已弃用、改用 tcort fork、已在 commit 0e90b57e 移除（xtqqczze 正文+评论）。
3. #26162（边界）：low answer——Operational 日志 TabExpansion 警告来自 Chocolatey 第三方脚本（jhoneill，NONE，未被接受）。
4. #26265：answer / by_design（high）——verify-labels 审批要求无法更改（TravisEz13，MEMBER）。
5. #26366：answer（high）——Feedback Hub 里 5.1 反馈入口（TravisEz13 截图；截图文本不可读，需在原文核对后决定）。
6. #26452（边缘）：known_limitation——`-i.bk` 形参数在第一个 `.` 处断开，是 #6291 已知长期问题（mklement0 确认），指回 #6291。
7. #26307（边缘）：重复指向——Select-String 的 `-OnlyMatching` 开关早在 #7712 立项（up-for-grabs）；本批对 duplicate issue 一贯跳过，是否改口径请定夺。
8. #26498：answer（high）——Terminal Suggestions 问题请去 Visual Studio 提 issue（daxian-dbw，MEMBER），与 PS-26476-1 同形态。
9. #26648：answer（high）——intellisense 建议去 PSReadLine repo 提 issue（mklement0，CONTRIBUTOR；提问者 "got it thanks" 接受）。
10. #26635：root_cause——ConvertTo-Json Guid 不一致，与 #26636 同一 ETS 机制（pipeline 输入被 `[psobject]` 包装）；绕法与 WG 决议在 #26635 串内本身无人提及，跨 issue 复用需定夺。
11. #26640（边界）：answer（high）——ARM64 deb 发布是 #24076 的 duplicate（andyleejordan，MEMBER）；串内除 "+1" 外无其他实质内容，记录会很单薄。

## 系统性问题（供规则层修正，不要只改单条）
1. **"推测写成事实"是全轮最集中的错误模式**。表现：hedging 词（"I'm guessing"、"I guess"、"most likely"、"I would expect"、"It may be"、"could be / try it"、条件性接受）被去掉限定词后写成定论，或用以支撑 high。7 处降级全部同因；另有 5 处措辞漂移只改了限定词（PS-26068-1、PS-27088-1、PS-27251-1、PS-27260-2、PS-27342-1）与 2 处"已修复"言过其实（PS-26458-1、PS-27199-1）。建议抽取 prompt 增加硬性规则：凡来源含 guess / could be / try it / most likely / I would expect / if approved 等 hedging 时，置信度封顶 medium，并在 confidence_reason 中写明 hedging 原话。
2. **"断言—来源"覆盖不全**。batch_26 最突出：21/49 条记录的 detail/summary 含有未被所引来源覆盖的断言（共补 28 条 source）；batch_29 同模式（5 条记录多处事实句无对应来源，另有 4 条补源）；batch_28、batch_30 各 2 条。建议抽取后校验增加硬性自检：detail 中每一个事实句都必须能在 sources 列表中找到对应评论。
3. **跨 issue 串话**（PS-26204-1）：相邻编号、同一提问者、同类元问题的两个 issue，抽取时把 A 的 maintainer 表态写进 B。程序校验拦不住（URL 正确、author 正确），只能靠人工对照。建议后续批次抽查时，对"同一提问者 + 相邻编号"的 issue 组做交叉核对。
4. **命令/代码未保留原文**。PS-26950-3 把命令拼合成了从未出现过的版本（性质最重）；PS-26756-1 把路径改成了提问者的路径；PS-25958-2 截断命令改变了语义；PS-27058-3 漏了可执行命令原文。建议：workaround 记录的 detail 须逐字核对代码与原文。
5. **"无根因的 root_cause"**。batch_28 的 PS-26470-1、PS-26475-1、PS-26593-1 是 reporter-only、零评论的 bug 复现记录，内容只有症状复现、没有任何原因分析，却被标为 root_cause。本轮未改类型（六类中无更贴切者），建议主审明确：纯复现报告应标何种类型，或是否应降级处理。batch_30 的 PS-27066-1（已修复的发布事故标 root_cause）同属类型偏宽。
6. **"resolved" 的口径不统一**（三处互不一致，需主审定夺，见下）。

## 待主审定夺的口径问题
1. **"resolved" 究竟以什么为准**：(a) PS-26277-1、PS-26458-1、PS-26713-1：仅凭 maintainer"将提交修复/手动修数"+随即关闭，串内无合并确认，本轮维持 resolved；(b) PS-26704-1、PS-26784-1：本轮凭 `Resolution-Fixed` 标签由 known_limitation 改 resolved，串内同样无合并确认；(c) PS-26665-1/2：有待合并 PR #26669（"will be fixed"）却标 known_limitation（无标签）。若以"串内合并确认为准"，(b) 应改回；若以"标签为准"，(c) 的 PR 状态值得另查。请定一个统一口径。
2. **"提问者正文自述"与"确认"的界限**：本轮统一为"正文自述 ≠ 独立确认"（PS-26377-2、PS-26137-1 已降 medium）。但 batch_30 的 PS-27343-1/2/3、PS-27344-1/2（COLLABORATOR 正文内详细分析、零评论）现为 medium，而 batch_15 的 PS-23993-2（CONTRIBUTOR 提问者正文内精确描述）曾升 high——尺度相反。另 batch_30 内 PS-27253-1（同类正文内分析）评 low，与 PS-27343 系列的 medium 也不一致。请定夺：(i) 若按"COLLABORATOR 正文内精确分析可升 high"，PS-27343-1/3 与 PS-27344-1/2 应升 high（PS-27343-2 因机制自标待验证除外），high 40→45；(ii) 若按"正文内分析无独立确认一律 medium/low"，PS-23993-2 的先例需复核（属 batch_15 规则核查范围）。
3. **"错 repo 路由"与"同一机制多实例"是否抽取**：#26498、#26648 的路由回答未抽，而形态相同的 PS-26476-1 抽了；#26635 的 ETS 根因未抽，而 #26636 抽了三条；#26640 的 duplicate 定性（仅一句话）是否抽取亦待定。请定夺后写成明确规则。
4. **状态枚举的缺口**（不改动，仅记录）：PS-26994-1（#14484 已重开的 duplicate，status 只能填 not_planned）、PS-25909-1（WG 认可方向但无实施计划，只能填 not_planned）——枚举里没有"另处跟踪/已认可未排期"状态，现有填法是最不坏的选择。
5. **PS-26480-1 的 status**：design_decision，maintainer 未达成一致，status 仍为 resolved（issue 以 completed 关闭、PR #26485 被引用）。核查员未改动；主审可酌情是否调整。
6. **#26176 的 high/medium 张力**："guest 打全补丁"（high）vs"九月 KB 致 abort"（medium）方向相反，detail 已注明后者未确认，不构成 high-high 矛盾，仅此标注。

## 改动前后 high/medium/low 计数（5 批合计）
| | high | medium | low | 合计 |
|---|---|---|---|---|
| 改动前 | 233 | 37 | 16 | 286 |
| 改动后 | 226 | 44 | 16 | 286 |

## 最值得主审看的 3 处改动
1. **PS-26204-1（batch_27）**：把相邻 issue #26238 的 maintainer 表态（iSazonov "never compiled"）与 CodeFactor 追问写进了 #26204。程序校验完全拦不住（URL、author、association 全对），是本轮最严重的**结构性**错误；同类"同一提问者 + 相邻编号"的 issue 组在其他批次也可能存在，建议抽查。
2. **PS-26950-3（batch_30）**：detail 里的 `New-Variable` 命令是拼合产物（变量名、值都被换过），kilasuit 原文从未写过那个版本。是本轮性质最重的**内容**错误——知识库把一条不存在的命令当作绕法给出。
3. **PS-26480-1（batch_28）**：原 confidence_reason 称两位 maintainer 就行为改动"达成一致"，实际 TobiasPSP 明确反对（"over-stretches the original idea"），"If it was approved then all is fine" 只是条件性接受。连同其余 6 处降级，暴露了全轮最集中的模式：**把 hedging 当确认来支撑 high**。
