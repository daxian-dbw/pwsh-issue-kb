# batch_28 第二遍核查报告（2026-11-27）

- 待核查文件：`data/knowledge_full_batch_28.json`（65 条记录，39 个 issue）
- 唯一事实来源：`data/api_slices/slice_28.json`（50 个 issue）
- 规则：`docs/DESIGN.md` §3.5、§4.3–§4.6、附录 C；`data/author_weights.json`；`data/reactions_review.md`；点赞数据 `data/comment_reactions.json`
- 核查方式：65 条记录逐条对照原始讨论串全文（含被截断的长评论，均用原文全文二次核实）；11 个零记录 issue 逐个浏览；点赞数据逐条核对。

## 改动前后置信度计数

| | high | medium | low | 合计 |
|---|---|---|---|---|
| 改动前 | 51 | 7 | 7 | 65 |
| 改动后 | 47 | 11 | 7 | 65 |

改动条数：8 条。分类型：置信度降级 4 条（均为 high→medium）、内容修正 2 条（摘要夸大 1 条、行文清理 1 条）、来源修正 2 条（补来源各 1 条）。无置信度升级、无类型/status 改动、无增删记录。

## 改动清单

### 1. PS-26476-1（#26476，answer）—— high→medium，摘要措辞收紧
- **改了什么**：confidence high→medium；summary "are an MSBuild concern" → "are most likely an MSBuild concern"；confidence_reason 重写。
- **为什么**：核心结论（MSBuild 导致 build.manifest 生成）的唯一依据是 mklement0 的原话 "I'm _guessing_ that MSBuild is ultimately responsible for the behavior"，属明确的不确定表述；按规则，含"我猜"类表述的来源不能支撑 high。路由建议本身（去 msbuild repo 提 issue）仍成立，reporter 自行关 issue 未采纳建议，detail 已如实记录。
- **依据原文**：mklement0 评论 `...#issuecomment-3567984951`。

### 2. PS-26480-1（#26480，design_decision）—— high→medium，detail 措辞修正
- **改了什么**：confidence high→medium；detail 中 "TobiasPSP accepted once approved" → "TobiasPSP said he would accept it if WG-approved, having argued against the change on design grounds"；confidence_reason 重写。
- **为什么**：原 confidence_reason 称 "Maintainers iSazonov and TobiasPSP agreed on the behavior change"，与原文不符。TobiasPSP 在 `...#issuecomment-3559438603` 中明确反对该改动（"over-stretches the original idea"、"the achieved benefit seems marginal"），其后 `...#issuecomment-3562557334` 的 "If it was approved then all is fine :-)" 只是对 WG 批准的条件性接受，不是赞同改动本身；且 in-thread 无 merged PR 印证。type（design_decision）与 status（resolved）未动：PR #26485 确在 in-thread 被引用、issue 以 completed 关闭。
- **依据原文**：上述两条 TobiasPSP 评论；iSazonov `...#issuecomment-3561365028`（设 breaking-change 标签并问是否等 WG 再批）。

### 3. PS-26473-2（#26473，answer）—— high→medium
- **改了什么**：confidence high→medium；confidence_reason 重写。
- **为什么**：daxian-dbw（MEMBER）的原话是 "Then I guess you need to build 2 nuget packages"、"I don't think `Install-PSResource` or `Install-Module` would just work with a .NET lib nuget package"、"But you can ask in PSResourceGet get their confirmation on this assumption"——明确以猜测口吻提出并把确认推给 PSResourceGet，不构成"明确确认结论"；且 reporter 随后反驳 "That's not the problem here"。status（by_design）未动：布局差异本身是 daxian-dbw 陈述的设计事实，detail 已完整记录 reporter 的反驳。
- **依据原文**：daxian-dbw `...#issuecomment-3725353058`；reporter `...#issuecomment-3726549130`。

### 4. PS-26659-1（#26659，workaround）—— high→medium
- **改了什么**：confidence high→medium；confidence_reason 重写。
- **为什么**：daxian-dbw（MEMBER）的原话是 "`Install-PSResource` has a switch parameter `-SkipDependencyCheck`, it could be what you need … Can you try it and see if it works?"——试探性建议（"could be"、"try it"），reporter 在 in-thread 从未确认试过。按规则，未经验证的"试试"类建议不能为 high。
- **依据原文**：daxian-dbw `...#issuecomment-3720332554`。

### 5. PS-26497-1（#26497，answer）—— 内容修正（摘要夸大）
- **改了什么**：summary "fix in PR #25866" → "fix proposed in PR #25866, backport to 7.5/7.4 promised but not confirmed shipped"。
- **为什么**：logiclrd 原话是 PR #25866 "apparently already fixed" 但 "not merged into 7.4.x or 7.5.x"；daxian-dbw 只承诺 "We will backport the fix to v7.5 and v7.4"，in-thread 无已合入/已发布的确认。原摘要把"已提议的修复"写成了"已落地的修复"。置信度保持 high：maintainer 已确认 duplicate 关系与 backport 计划，detail 本就如实写了该保留。
- **依据原文**：logiclrd `...#issuecomment-3558768173`；daxian-dbw `...#issuecomment-3560587180`。

### 6. PS-26638-1（#26638，answer）—— 来源修正（补来源）
- **改了什么**：sources 增加 237dmitry `...#issuecomment-3683002127`（NONE）。
- **为什么**：detail 中 "Sudo for Windows is available in Windows 11 version 24H2 or higher, and mentioned `gsudo` as a third-party alternative" 的事实出自该条评论，原 sources 只列了 jborean93 与 reporter Pomax 的评论，事实与来源对不上。
- **依据原文**：237dmitry `...#issuecomment-3683002127`。

### 7. PS-26651-1（#26651，answer）—— 来源修正（补来源）
- **改了什么**：sources 增加 kilasuit `...#issuecomment-4759928395`（COLLABORATOR）。
- **为什么**：detail 中 "raised it in the June community call" 的依据是该条评论（链接了 theJasonHelmick 在 June Community Call discussion 中的回复），原 sources 只列了 marshallwp 的确认评论与 kilasuit 的另一条评论。
- **依据原文**：kilasuit `...#issuecomment-4759928395`。

### 8. PS-26636-3（#26636，design_decision）—— 内容修正（行文清理）
- **改了什么**：detail 末尾删除 "The issue state_reason is not_planned." 一句。
- **为什么**：`state_reason` 是 DESIGN.md 内部 schema 术语，不是讨论串内容，混入面向用户的 detail 属于行文泄漏；status 字段本身已是 not_planned，信息无损失。

## 未改动的抽查结论（57 条）

其余 57 条逐条核对后未改动，结论分述如下（按 issue 聚合）：

- **逐字核实通过的长评论原文**：PS-26473-1/3 的 kilasuit 长篇调查评论（`...#issuecomment-3588562924`，全文核实：Install-Module 在 Ubuntu 24.04.3 WSL 下确实复现了 `Formatting\\SnapPackage.format.ps1xml` 的 `Modules_InvalidManifest` 错误；`-SkipDependencyCheck` 确实让该版本装上了；`-Verbose -Debug` + `$ErrorView='Detailed'` 确实引出 `LoadModuleManifestData` / `ValidateManifestHash`）；PS-26642-1 的 mklement0 字节级分析（🔴 U+1F534、UTF-8 `f0 9f 94 b4`、`0x94` 解码为 `”` U+201D，逐字属实）；PS-26593-1 的 "at most, two duplicate results"（body 原文）；PS-26475-1 的三项复现（TraceStatus / PingMtuStatus / 持续 ping，原文逐字属实）；PS-26601-1 的前后数字（1139/2469/92 → 2308/1299/92，"1170 tests were incorrectly skipped" 为 daxian-dbw 原话）；PS-26486-1 的兼容模式论述（toggle 会破坏 implicit remoting，jborean93 原文逐字属实）；PS-26630-1 的程序集版本与异常类型（body 原文含 8.0.0.0、TypeLoadException、MissingMethodException）。
- **置信度复核通过的高置信记录**：PS-26536-1（daxian-dbw 调试构建定位根因 + reporter 确认绕法有效）、PS-26538-1（reporter 明确自报解决，规则 (e)）、PS-26539-1/2（maintainer 定性 + reporter 确认）、PS-26544-1（BrucePay 语言设计者定性）、PS-26569-1/2（SteveL-MSFT 转述 WG-Cmdlets 决议）、PS-26577-1/2（daxian-dbw 版本史与升级建议）、PS-26579-1（jborean93 指认修复 PR #24591）、PS-26580-1/2、PS-26587-1/2/3（SeeminglyScience 转述 Engine WG 决议/绕法）、PS-26596-1（jborean93 解释 WSMan 层限制）、PS-26598-1（SeeminglyScience 转述 Engine WG 决议）、PS-26636-1/2/3（mklement0 + jborean93 + SteveL-MSFT 转述 WG 决议）、PS-26642-1/2、PS-26645-1/2 等，来源作者/association 与原文一致，结论无夸大。
- **medium/low 复核通过**：PS-26473-1（medium：maintainer 只复现了故障模式，forward-slash 修复本身仅 reporter 陈述，理由与事实相符）、PS-26473-3（medium：单一 maintainer 调查）、PS-26536-2（medium：PR 合并不确认）、PS-26596-2（medium：maintainer 本人多次 hedging，且 reporter 试过 computer-name 变体失败）、PS-26601-2（medium）、PS-26651-1/2（medium：单社区成员确认/无人确认照做）；low 的 7 条（PS-26470-1、PS-26475-1、PS-26497-2、PS-26535-2、PS-26577-3、PS-26593-1、PS-26598-2）均为单人单次未经验证或含不确定表述，理由与事实相符。
- **点赞数据核对**：`data/comment_reactions.json` 全量核对——14 条 medium/low 记录的来源评论最高 +1 仅为 2（PS-26596-2、PS-26598-2），无人达到 +1≥5 的升级门槛，故无点赞驱动的升级；全部 high 记录的来源评论均无 -1、无 +1≥10 的异常，无需降级。
- **同一 issue 内 high 记录矛盾检查**：无。逐一排查了多记录 issue（26473、26477、26480、26536、26543、26544、26577、26579、26587、26596、26598、26601、26636、26645、26651、26659 等）：PS-26480-1（修开关）与 PS-26480-2（复杂比较用 scriptblock）互补不矛盾；PS-26473-2 的打包建议与 PS-26473-1/3 的分隔符绕法针对不同层面，reporter 对 -2 的反驳已在 -2 的 detail 中记录；其余均为同一结论的不同侧面。

## 零记录 issue 抽查（11 个，全部浏览）

| issue | 结论 |
|---|---|
| 26498 Terminal Suggestions in VS 2026 | **疑似漏记**（见下） |
| 26506 pwsh -NoProfile 仍加载 profile | 零记录合理：无人复现，kilasuit/mklement0 只给了诊断思路，无确认结论 |
| 26523 Set up Copilot instructions | 零记录合理：仓库流程类 meta issue，无知识内容 |
| 26549 Add icons to title tab | 零记录合理：唯一实质评论是 NONE 用户 237dmitry 的不确定猜测（"I'm not sure about that"），指向 Windows Terminal repo |
| 26614 Missing Test for Parameter Capitalisation | 零记录合理：内部测试质量任务，无结论 |
| 26629 Brew powershell@preview deprecated（Gatekeeper） | 零记录合理：唯一实质内容是 mklement0 指路 #26061，无本串内的原因/修复说明 |
| 26635 ConvertTo-Json Guid 不一致 | **疑似漏记**（见下） |
| 26640 ARM64 deb release | 边界候选（见下） |
| 26648 powershell intellisense suggestion | **疑似漏记**（见下） |
| 26650 Terminal 启动 screen-reader 警告无法消除 | 零记录合理：mklement0 只是猜测并反问 SO 答案是否有效，reporter 未回复，无确认结论 |
| 26652 Release Process for v7.x.x | 零记录合理：发布流程 checklist，无知识内容 |

抽查 11 个，有问题 3 个（疑似漏记），边界候选 1 个，其余 7 个零记录合理。

## 疑似漏掉的知识清单（未补录，按任务要求只记入报告）

1. **#26498（Terminal Suggestions in VS 2026）**：daxian-dbw（MEMBER）回复 "Please report the issue to Visual Studio."——与本批已抽取的 PS-26476-1（"MSBuild 问题请去 msbuild repo"，answer / high）形态完全相同，应可抽一条 answer 记录（high，maintainer 路由确认）。
2. **#26648（powershell intellisense suggestion）**：mklement0（CONTRIBUTOR）建议去 PSReadLine repo 提 issue 并补充细节，reporter 回复 "got it thanks"——同样与 PS-26476-1 同形态，应可抽一条 answer 记录（high，contributor 路由 + reporter 接受）。
3. **#26635（ConvertTo-Json Guid 不一致）**：与 #26636（IPAddress）是同一 ETS 分歧机制的不同实例：pipeline 输入被 `[psobject]` 包装而 `-InputObject` 拿到原生对象，body 有完整复现（pipeline 出 `{"value":…,"Guid":…}`，`-InputObject` 出字符串）；mklement0（CONTRIBUTOR）指为 #19185 的 duplicate。可至少抽一条 root_cause 记录（与 PS-26636-1 同结论），甚至可复用 PS-26636-2 的 `($obj | Write-Output)` 绕法与 PS-26636-3 的 WG 决议——但须注意 #26635 串内本身无人提及绕法与 WG 决议，跨 issue 复用需主审定夺。
4. **#26640（ARM64 deb release，边界候选）**：andyleejordan（MEMBER）定性 "Duplicate of #24076"，形态上与已抽取的 PS-26497-1（duplicate 定性 answer / high）相似；但串内除 "+1" 外无其他实质内容，记录会很单薄，是否抽取请主审定夺。
5. 另有两处边界情况供主审参考，不列为漏记：#26506 中 kilasuit 的 `Start-Process pwsh -UseNewEnvironment -ArgumentList '-noprofile'`（+ mklement0 补 `-Wait`）诊断思路未被确认，#26629 仅有指向 #26061 的一句话，均不符合"有确认结论才抽取"的规则。

## 系统性问题（供主审 / prompt 回流）

1. **"高置信度夸大"是本批最集中的错误模式**：4 处降级全部同因——把带明确 hedging 的表述当成确认来支撑 high：mklement0 的 "I'm guessing"（PS-26476-1）、TobiasPSP 的条件性接受被写成"达成一致"（PS-26480-1）、daxian-dbw 的 "I guess / I don't think / 请去 PSResourceGet 确认"（PS-26473-2）、daxian-dbw 的 "it could be what you need / Can you try it"（PS-26659-1）。另 PS-26497-1 的摘要把"提议中的修复"写成"已落地的修复"，同属夸大。建议抽取 prompt 增加一条：凡来源含 guess / could be / try it / if approved 等 hedging 时，置信度封顶 medium，并在 confidence_reason 中写明 hedging 原话。
2. **"无根因的 root_cause"类型惯例**：PS-26470-1、PS-26475-1、PS-26593-1 三条 reporter-only、零评论的 bug 复现记录均被标为 root_cause，但内容只有症状复现、没有任何原因分析（记录自身也承认"no merged PR is named / source is the issue body only"）。本批未改类型（无更合适的类型可选），但建议主审明确：纯复现报告应标何种类型，或是否应降级处理。
3. **来源与事实错配的苗头**：PS-26638-1、PS-26651-1 两处 detail 中的事实出自未列入 sources 的评论（已补齐）。建议抽取后校验增加"detail 中每个可溯事实都有对应 source"的抽查项。
4. **零记录抽取存在"同形态不同命"**：#26498、#26648 的"错 repo 路由"答案未抽取，而形态相同的 #26476 抽了 PS-26476-1；#26635 的 ETS 根因未抽取，而 #26636 抽了三条。建议主审定夺后，把"错 repo 路由"与"同一机制多实例"两类是否抽取写成明确规则。
