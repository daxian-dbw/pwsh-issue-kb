# Timeline / PR 复核 C 组裁决报告

- 裁决员：C 组
- Issue 范围（44 个）：23244, 23827, 23831, 23868, 23885, 23927, 23950, 23968, 23970, 24062, 24090, 24110, 24140, 24170, 24202, 24254, 24356, 24370, 24386, 24390, 24424, 24476, 24477, 24485, 24526, 24540, 24602, 24603, 24613, 24636, 24683, 24691, 24718, 24740, 24780, 24869, 24904, 24956, 25068, 25131, 25147, 25162, 25187, 25203
- 证据：`data/timeline_pr_review.json`、`data/issues_pr_refs_api.json`（PR 正文为准）、`data/pr_merged_check.json`、`data/issues_timeline_api.json`、`data/knowledge_base.json`、`data/api_slices/slice_14..22.json`（44 个 issue 的正文与全部评论均已逐条核对）
- 改动清单文件：`data/timeline_pr_changes_group_C.json`（6 条，均为措辞修正；无 status 变更）

## 一、逐标记裁决表（49 个标记）

### A 类（被引用 PR 未合入/查无，共 12 个）——全部维持

| Issue | 记录 | 结论 | 依据（一句话） |
|---|---|---|---|
| 23827 | PS-23827-1 | 维持 resolved | 被引用 #21049 是导致回归的 PR 且已合入（2024-02-26，`pr_merged_check.json`），记录引用方向正确；真正修复 PR #23952 正文 "Fixes #23827" 已合入（2024-07-01）。 |
| 23831 | PS-23831-1 | 维持 resolved，措辞修正（见第二节） | 被引用 #20778 是加进度条的旧 PR 且已合入（2024-05-13），引用方向正确；实现 PR #24013 正文 "Fix #23831" 已合入（2024-08-20）。 |
| 23868 | PS-23868-1 | 维持 resolved，措辞修正（见第二节） | 被引用 #20778 同上（成因，已合入）；修复 PR #23869 正文 "Fixes: …/issues/23868" 已合入（2024-07-01），另有 Resolution-Fixed 标签与 maintainer jborean93 的第一人称修复承诺。 |
| 24386 | PS-24386-1 | 维持 resolved | 被引用 #20999 是导致行为变化的 PR 且已合入（2024-09-19），记录正确写明它是成因；maintainer jborean93 在串内解释了该变化与实验功能。 |
| 24485 | PS-24485-1 | 维持 resolved | 被引用 #186064 是 **microsoft/winget-pkgs** 的 PR（跨仓库，PowerShell 仓内 404 属预期），记录已明确写明 "microsoft/winget-pkgs PR #186064"；另有 Resolution-Answered + Resolution-Fixed 双标签与 kilasuit 的 maintainer 确认。 |
| 24602 | PS-24602-1 | 维持 resolved | 被引用 #24429 是导致 7.4.6 依赖错误的 PR 且已合入（2024-10-15），记录正确写明它是成因；另有 Resolution-Fixed 标签与 SydneyhSmith "will be fixed in next release" 的确认。 |
| 24613 | PS-24613-1 | 维持 resolved | 被引用 #24429 同上（成因，已合入）；maintainer SteveL-MSFT 串内确认 "This is a known issue and will be addressed with next 7.4 release"，且 issue 带 Resolution-Answered 标签。 |
| 24780 | PS-24780-1 | 维持 resolved | 被引用 #24787 是修复 metadata.json 的 revert PR 且已合入（2025-01-16），maintainer jshigetomi 串内确认 "The issue should be fixed now"；记录归因正确（后续重开是关于静默安装的另一诉求，不属本条根因记录范围）。 |
| 24869 | PS-24869-1 | 维持 resolved | 被引用 #14246 是 **conda/conda** 的 PR（跨仓库），记录已明确写明 "conda PR #14246"；根因由 maintainer jborean93 诊断，报告者自认是 conda 问题并自行关闭，conda 25.1.1 已发布修复。 |
| 24956 | PS-24956-1 | 维持 resolved | 被引用 #24219 是导致 Publisher 显示 Unknown 的 PR 且已合入（2024-09-03），记录正确写明它是成因、"the change was reverted"；maintainer adityapatwardhan 串内说明将 revert，issue 带 In-PR 标签。 |
| 25068 | PS-25068-1 | 维持 resolved | 被引用 #231998/#232947 均为 **microsoft/winget-pkgs** 的 PR（跨仓库，PowerShell 仓内 404 属预期），记录已明确写明 "winget-pkgs PR #…"; maintainer daxian-dbw 串内确认 "the fix was merged"，另有 Resolution-Fixed 标签。 |
| 25187 | PS-25187-1 | 维持 resolved | 被引用 #25186 实际已合入（2025-05-12，"Treat -Target as literal in New-Item"），A 标记为噪音；maintainer SteveL-MSFT 串内确认 "Looks like the PR was merged"，另有 Resolution-Fixed + In-PR 标签。 |

**A 类小结**：12 个标记全部是噪音——被引用 PR 要么确实已合入（#21049、#20778、#20999、#24429、#24219、#24787、#25186），要么是记录已正确标明仓库的跨仓库 PR（winget-pkgs #186064/#231998/#232947、conda #14246）。无一例记录把未合入 PR 写成已修复。

### B 类（非 resolved 记录但有已合入修复 PR，共 8 个）——全部维持

8 个标记涉及的修复 PR 经逐一核对 PR 正文，**确实修了对应 issue**：#23952 正文 "Fixes #23827"（2024-07-01 合入）、#24949 正文 "Fixes #23950"（2025-02-10 合入）、#27385/#27354 正文 "Fixes #23968"（2026-05-05 / 2026-05-01 合入，另有 backport #27439/#27452）、#24228 正文 "Fix #24090"（2024-09-10 合入）、#24963 正文 "Fix #24740"（2025-02-07 合入）、#24909 正文 "Fix #24904"（2025-02-18 合入）、#26491 正文 "Fix #25203"（2025-11-24 合入，backport #27139/#26822 亦写明修复 #25203）。

但 8 条记录均维持原 status，理由如下（逐条）：

| Issue | 记录 | 原 status | 维持理由 |
|---|---|---|---|
| 23827 | PS-23827-2 | workaround_available | workaround 类型记录，结论是 7.4.2 上的绕法；修复已由同 issue 的 PS-23827-1（root_cause，resolved）记录。 |
| 23950 | PS-23950-2 | workaround_available | 同上；修复已由 PS-23950-1（resolved，本次补上 #24949 归因）记录。 |
| 23968 | PS-23968-2 | workaround_available | 同上；修复已由 PS-23968-1（resolved，含 andyleejordan 的 maintainer 确认）记录。 |
| 24090 | PS-24090-2 | workaround_available | 同上；修复已由 PS-24090-1（resolved，已引用 #24228）记录。 |
| 24740 | PS-24740-1 | workaround_available | 同上；修复已由 PS-24740-2（resolved，本次补上 #24963 归因）记录。 |
| 24904 | PS-24904-2 | workaround_available | 同上；修复已由 PS-24904-1（resolved，本次补上 #24909 归因）记录。 |
| 25203 | PS-25203-2 | workaround_available | workaround 类型记录（且报告者自述该绕法不可靠）；修复已由 PS-25203-1（resolved，本次补上 #26491 归因）记录。 |
| 25203 | PS-25203-3 | known_limitation | 该记录是另一成因（远端 $PROFILE 里的 oh-my-posh 导致 Enter-PSSession 挂起，单用户报告），#26491 修的是 ssh 进程终止后的管道句柄挂起，不覆盖该成因，故维持。 |

**口径依据**：① 全库惯例——`type=workaround` 的记录 518 条为 `workaround_available`、仅 2 条为 `resolved`，且该 2 条是"本非 bug、绕法即答案"的个案，并非 bug 被 PR 修掉的情形；② 先例：PR 横扫主报告已裁定 PS-28115-2 反向未改——"#28116 确实已合入且确实修了本 issue，但修复已由同 issue 的 PS-28115-1（root_cause，resolved）记录；-2 是 design_decision，by_design 才是其恰当状态"，以及 PS-18759-1（root_cause，workaround_available）"拒绝改回 resolved"。③ DESIGN.md §3.4 的 status 是**按记录结论**判定：workaround 记录的结论是"有绕法"，该结论在受影响版本上仍为真；把绕法记录改成 resolved 会使其内容（"请用此绕法"）与状态自相矛盾，且与同 issue 已有的 resolved 记录重复。

> 请协调员确认（见第四节）：若协调员意为"bug 被修掉后同 issue 的 workaround 记录也应翻为 resolved"，则上述 8 条中除 PS-25203-3 外的 7 条即为翻转候选，修复 PR 证据已在本节核实，可直接执行。

### C 类（resolved 记录未引 PR 且最后由 stale-bot 关闭，共 29 个）——全部维持

| Issue | 记录 | 结论 | 依据（一句话） |
|---|---|---|---|
| 23244 | PS-23244-1 | 维持 resolved | contributor MartinGC94 串内解答（预测非补全），带 Resolution-Answered 标签。 |
| 23885 | PS-23885-1 | 维持 resolved | maintainer SteveL-MSFT 从堆栈诊断为外部 WinGet 模块问题，报告者确认移除模块。 |
| 23927 | PS-23927-1 | 维持 resolved | SeeminglyScience（CONTRIBUTOR）给出可直接使用的三种调用形式，带 Resolution-Answered 标签。 |
| 23970 | PS-23970-1 | 维持 resolved | maintainer StevenBucher98 确认 7.4.3 已发布至 winget 并解释 1–2 天延迟，带 Resolution-Fixed 标签（bot 只是做了最后的关闭动作）。 |
| 24062 | PS-24062-1 | 维持 resolved | contributor mklement0 指认是第三方扩展 PowerShell Commander 并给出正确仓库，带 Resolution-Answered 标签。 |
| 24110 | PS-24110-2 | 维持 resolved | maintainer adityapatwardhan 串内说明已开始 pinning 参考程序集版本（7.4.6.500）并请用户重试 7.4.6+，带 Resolution-Answered 标签；-1（known_limitation）未被标记，不在范围。 |
| 24140 | PS-24140-1 | 维持 resolved | maintainer jborean93 给出注销并重注册会话配置的修复步骤，带 Resolution-Answered 标签。 |
| 24170 | PS-24170-1 | 维持 resolved | maintainer jborean93 演示 Linux 下 `*` 通配展开行为与加引号的解法，带 Resolution-Answered 标签。 |
| 24202 | PS-24202-1 | 维持 resolved | maintainer theJasonHelmick 与工程团队确认日志本身工作正常、是 Console.app 失效并给出 `log show` 取法，带 Resolution-Answered 标签。 |
| 24254 | PS-24254-1 | 维持 resolved | maintainer kilasuit 串内确认 "this was fixed as part of #20420"，报告者确认新版记住了设置，带 Resolution-Fixed 标签。 |
| 24356 | PS-24356-1 | 维持 resolved | contributor mklement0 解释 `-replace` 替换串中 `$` 须写 `$$`，带 Resolution-Answered 标签。 |
| 24370 | PS-24370-1 | 维持 resolved | contributor MartinGC94 指出函数返回了 bool 数组并给出正确写法，带 Resolution-Answered 标签。 |
| 24390 | PS-24390-1 | 维持 resolved | contributor mklement0 诊断函数定义缺少括号、系误报，报告者致谢确认，带 Resolution-Answered 标签。 |
| 24424 | PS-24424-1 | 维持 resolved | maintainer jborean93 解释 `[`/`]` 通配符并给出 `-LiteralPath`/转义解法，报告者引用确认，带 Resolution-Answered 标签。 |
| 24476 | PS-24476-1 | 维持 resolved | SeeminglyScience 解释 `Add-Type` 改用 Roslyn、无"秘密编译"开关，带 Resolution-Answered 标签（medium 置信度已如实反映其试探性表述，不动）。 |
| 24477 | PS-24477-1 | 维持 resolved | SeeminglyScience 明确终端负责渲染 VT 序列、PowerShell 只透传，带 Resolution-Answered 标签。 |
| 24526 | PS-24526-1 | 维持 resolved | SeeminglyScience 诊断为外部 WinGet 模块问题且"fix was released"，带 Resolution-External 标签。 |
| 24540 | PS-24540-1 | 维持 resolved | rhubarb-geek-nz 列出四种集成方式的完整回答，带 Resolution-Answered 标签（medium 置信度已如实反映单人未验证，不动）。 |
| 24603 | PS-24603-1 | 维持 resolved | maintainer jborean93 诊断 PSModulePath 缺失系本机配置问题，报告者确认"其他软件搞乱了 PSModulePath"并致谢，带 Resolution-Answered 标签。 |
| 24636 | PS-24636-1 | 维持 resolved | maintainer kilasuit 给出 `$using:`/ArgumentList 解法，报告者确认 "work well thanks"，带 Resolution-Answered 标签。 |
| 24683 | PS-24683-1 / -2 | 维持 resolved | maintainer jborean93 解释捕获输出按 `[Console]::OutputEncoding` 解码并给出 UTF-8 设定法，报告者确认已解决；-2 为同一 maintainer 的补充提示。 |
| 24691 | PS-24691-1 | 维持 resolved | 237dmitry 指出 `cd -` 自 6.2 起已支持并引 Set-Location 帮助，带 Resolution-Answered 标签（medium 置信度已如实反映非 maintainer 来源，不动）。 |
| 24718 | PS-24718-1 | 维持 resolved | surfingoldelephant 解释系 PSReadLine BackwardKillWord 行为并给出 PSReadLine 上游 issue，报告者 "This is a fantastic answer. Thanks!"，带 Resolution-Answered 标签。 |
| 25131 | PS-25131-1 | 维持 resolved | 报告者自述重装杀毒软件并重启后启动恢复正常，带 Resolution-Answered 标签。 |
| 25147 | PS-25147-1 / -2 | 维持 resolved | contributor mklement0 诊断系批处理 chcp 65001 编码问题，报告者确认方案解决了问题，带 Resolution-Answered 标签。 |
| 25162 | PS-25162-1 | 维持 resolved | maintainer adityapatwardhan 确认 7.4.8/7.4.9 为内部版本、7.4.10 已发布 SMA 包，带 Resolution-Answered 标签。 |
| 25187 | PS-25187-2 | 维持 resolved | 本 issue 的修复证据充分（#25186 已合入 + SteveL-MSFT 确认），-2 为 mklink /D 用法的附带解答；串内无反证。 |

**C 类小结**：29 个标记中 27 个是 answer/root_cause 类记录，其 resolved 的依据是串内 maintainer/contributor 的解答或诊断（不少带 Resolution-Answered 标签与报告者确认），stale-bot 只是执行了最后的关闭动作；其余 2 个（#23970、#24254）另有 Resolution-Fixed 标签。无一例符合"串内完全无修复/解答证据"才降级的条件。

## 二、改动清单

### status 变更：无（0 条）

### 措辞修正：6 条（status 均维持 resolved；详见 `data/timeline_pr_changes_group_C.json`）

共同模式：记录的 detail/confidence_reason 写着"实现/修复 PR 编号未在串内提及"，而搜索 API 已找到正文写明 Fix #N 的已合入 PR。六条的修复 PR 均经正文核对（非仅凭 "Fix #N" 字样），且合入时间与 issue 关闭时间前后相差 1–2 秒，闭环完整。

| 记录 | 改动内容 | 证据 |
|---|---|---|
| PS-23831-1（#23831） | detail 补实现 PR #24013 | PR 正文 "Fix #23831"，merged 2024-08-20T03:18:58Z，issue 关闭 03:18:59Z |
| PS-23868-1（#23868） | detail 补修复 PR #23869 | PR 正文 "Fixes: …/issues/23868"，merged 2024-07-01T22:40:49Z，issue 关闭 22:40:51Z |
| PS-23950-1（#23950） | detail + confidence_reason 补修复 PR #24949；confidence medium → high | PR 正文 "Fixes #23950"，merged 2025-02-10T06:43:10Z，issue 关闭 06:43:11Z；PR 描述复现同一行为并关闭本 issue，符合 §3.5 high 标准 |
| PS-24740-2（#24740） | detail 补修复 PR #24963 | PR 正文 "Fix #24740"，merged 2025-02-07T17:23:05Z，issue 关闭 17:23:07Z |
| PS-24904-1（#24904） | detail 补修复 PR #24909 | PR 正文 "Fix #24904"，merged 2025-02-18T18:18:30Z，issue 关闭 18:18:32Z |
| PS-25203-1（#25203） | detail + confidence_reason 补修复 PR #26491；confidence medium → high | PR 正文 "Fix #25203"，merged 2025-11-24T20:05:03Z，issue 关闭 20:05:04Z；PR 作者为 maintainer daxian-dbw，描述复现同一症状与根因，另有 backport #27139/#26822 明确写明修复 #25203，符合 §3.5 high 标准 |

未动 PS-23968-1 detail 里 "(how far back the fix is ported is unknown)" 一句：它说的是 backport 范围而非修复 PR 身份，不属本次核查范围，留待后续。

## 三、维持的有代表性例子

- **A 类噪音典型 #24485**：被引用号 #186064 在 PowerShell 仓内查无此 PR，但它是 microsoft/winget-pkgs 的 PR，记录已明确写明仓库；另有 Resolution-Answered + Resolution-Fixed 双标签与 kilasuit 的 maintainer 确认。教训与 #19742 一致：跨仓库号须先看记录是否标明了仓库，不能只凭本仓查询判错。
- **A 类噪音典型 #23827**：被引用 #21049 既是已合入 PR（2024-02-26 的 revert），又是记录中"导致回归"的成因——引用方向正确；真正的修复 PR #23952（正文 "Fixes #23827"）同样已合入。A 标记只看"被引用 PR 是否合入"会漏掉"引用的是成因还是修复"这一层。
- **B 类维持典型 #25203-3**：同 issue 的修复 PR #26491 确实存在，但该记录是另一成因（远端 $PROFILE 的 oh-my-posh），修复 PR 不覆盖它——B 类裁决须按记录逐条核对 PR 是否覆盖该记录的结论，不能按 issue 一刀切。
- **C 类维持典型 #23970**：最后关闭者虽是 stale-bot，但 maintainer StevenBucher98 在串内确认发布并解释延迟，且 issue 带 Resolution-Fixed 标签；bot 常常只做最后的关闭动作，C 标记本身是最弱信号。

## 四、需协调员定夺的 case

**无待定个案。** 44 个 issue 的 49 个标记全部可裁决，无证据不足、双方证据冲突的个案。

另有一项口径请协调员确认（非个案定夺）：B 类 8 条 workaround/known_limitation 记录的维持，依据是全库惯例（workaround 类型 518 条为 workaround_available、仅 2 条为 resolved）与 PR 横扫先例（PS-28115-2、PS-18759-1：修复已由同 issue 的 resolved 记录承载时，非 resolved 记录不翻转）。若协调员意为"bug 被修掉后同 issue 的 workaround 记录也应翻为 resolved"，则除 PS-25203-3（另一成因）外的 7 条即为翻转候选，修复 PR 证据已在第一节 B 类表中核实，可直接执行；届时建议同步在 summary/detail 里注明"仅适用于未修复版本"，否则绕法内容与 resolved 状态自相矛盾。

## 五、统计

| 项 | 数 |
|---|---|
| 裁决 issue 数 | 44 |
| 裁决标记数 | 49（A 12、B 8、C 29） |
| 维持 | 49 个标记（43 条记录无任何改动；6 条记录措辞修正但 status 维持） |
| status 变更 | 0 |
| 措辞修正 | 6（其中 2 条同时 confidence medium → high：PS-23950-1、PS-25203-1） |
| 需协调员定夺的个案 | 0（另有 1 项 B 类口径请确认，见第四节） |
