# 第二遍 AI 核查报告：batch 31–33

- **核查范围**：`data/knowledge_full_batch_31.json`（41 条）、`_32.json`（45 条）、`_33.json`（26 条），共 **112 条记录**；对照 `data/api_slices/slice_31.json` 至 `slice_33.json` 原始讨论串逐条核对。
- **规则依据**：`docs/DESIGN.md` §3/§4/§4.6/附录 C、`data/author_weights.json`、`data/reactions_review.md`（点赞规则）。
- **核查方式**：程序预检（record_id 唯一、14 字段齐全、sources 非空、无 bot 来源、source URL 与作者/association 与 slice 一致、无 enhancement 类型违规）+ 全量逐条人工通读（review dump 6,929 行）+ 48 个零记录 issue 逐个浏览讨论串。
- **改动前后置信度**：high 85 → **84**，medium 24 → **25**，low 3 → **3**（净变化：1 条 high→medium）。

## 一、改动清单（共 8 条记录）

### 1. 置信度降级（1 条）

| record_id | 改动 | 原因与依据 |
|---|---|---|
| PS-27634-1（#27634，root_cause） | high → **medium**；summary 改为以"Reporter self-solved:"开头归属；confidence_reason 重写 | high 的唯一依据是提问者 skbs-eng（NONE）自己的留言"found it, COMSPEC env variable was the issue... I reset it back to cmd"，无任何独立确认；所引的 mklement0（CONTRIBUTOR）评论只反驳了原报告的主张，并未证实 COMSPEC 原因。这与已确立的先例冲突：PS-27615-2、PS-27982-2（提问者自报解法、无独立确认 → medium）。**提请主审注意的判断点**：按 §3.5 字面"提问者明确回复'解决了'"可支持 high，但那样 PS-27615-2 也应升 high；本次按先例取 medium，规则层需明确自解（self-solution）是否等同于"提问者确认他人解法"。 |

### 2. 内容修正（3 条）

| record_id | 改动 | 原因与依据 |
|---|---|---|
| PS-27906-1（#27906） | detail 末句"The same lag recurred for 7.6.6 (see #27995)" → "The same lag later recurred for 7.6.6 (see also #27995, which documents the 7.6.6 recurrence)" | #27995 在 #27906 的讨论串原文中**从未出现**（grep 核实），原句写法读起来像是从本串得出的结论；事实本身为真（#27995 确为 7.6.6 的同类滞后），改为显式"另见"交叉引用。 |
| PS-27995-1（#27995） | detail "This is the same recurring metadata.json lag seen for 7.6.5 (#27906...) and 7.5.3 (#26049)" → "This matches the recurring metadata.json lag pattern documented for 7.6.5 (see also #27906...) and 7.5.3 (#26049)" | 同上：#27906/#26049 均未出现在 #27995 讨论串原文中；改为显式交叉引用。confidence_reason 中"consistent with the documented recurring pattern in #27906/#26049"表述准确，未改。 |
| PS-28485-2（#28485） | detail 删除"A Test-Path guard or"：改为"-Depth 0 also avoids the full-subtree scan (per the reporter's measurements)" | "Test-Path guard"是记录员自行补充的建议，讨论串中没有任何来源提到；-Depth 0 有提问者实测表支持（body 表格中 -Depth 0 立即返回）。 |

### 3. 来源修正（4 条：补引提问者评论 + 1 处理由措辞收紧）

| record_id | 改动 | 依据（均已在 slice 中核实 URL、作者、association） |
|---|---|---|
| PS-27744-1（#27744） | sources 增加提问者 Rarity64（NONE） | https://github.com/PowerShell/PowerShell/issues/27744#issuecomment-6260804356 —— "I decide to close the issue."（confidence_reason 所称"reporter accepted and closed"此前无来源支撑；high 本身靠 kilasuit maintainer 解释，不变） |
| PS-27783-2（#27783） | sources 增加提问者 zhizhongpu（NONE）；confidence_reason "reporter confirmed the workarounds" → "reporter thanked the commenters for the workarounds" | https://github.com/PowerShell/PowerShell/issues/27783#issuecomment-5224437667 —— "Thanks all for the workaround(s)." 提问者只是致谢，并未确认 workaround 有效，原理由措辞过强；high 靠 kilasuit + mklement0，不变 |
| PS-27882-1（#27882） | sources 增加提问者 voyager2saturn（NONE） | https://github.com/PowerShell/PowerShell/issues/27882#issuecomment-5429750424 —— "Thanks. Moved to https://github.com/microsoft/terminal/issues/20605"（confidence_reason 所称"reporter accepted and moved"此前无来源支撑；high 靠 mklement0，不变） |
| PS-28013-1（#28013） | sources 增加提问者 Wonderer0（NONE） | https://github.com/PowerShell/PowerShell/issues/28013#issuecomment-5674396759 —— "Thank you for your very detailed explanation. Of particular help was: ..."（confidence_reason 所称"reporter confirmed the explanation"此前无来源支撑；high 靠 jborean93，不变） |

## 二、未改动的抽查结论

- **PS-28251-1（#28251，高置信度，程序预检唯一 flag）：维持 high。** 237dmitry（NONE）解释 `?` 是变量名的一部分、故 `$foo?` 解析为变量；提问者 sharpchen 回复 "I forgot, never mind 😅"——明确接受该解释，与 PS-27543-1 的 "I see... TIL" 被接受为提问者确认的先例一致。confidence_reason 逐字引用了该回复。
- **无同一 issue 内两条 high 记录结论矛盾的情况。**
- **核实干净的重点记录**：PS-28131-1/3（PadRight 实测值在 #28131 串内；#28235 存在且 kilasuit 在其中建议升级 7.6.9，交叉引用可验证）；PS-28266-2（DHowett 完整评论确证 "@kilasuit is right that it requires an existing pane to split"，review dump 截断造成的假警报）；PS-27730-1（诚实标注了数据缺口：kilasuit 关闭评论引用的 rhubarb-geek-nz 调查不在捕获的串内，记录如实说明）。
- **规则应用一致性确认**：提问者确认他人解法 → high（PS-27694-1、PS-27377-1、PS-27625-1）；提问者自报解法 → medium（PS-27615-2、PS-27982-2）；body-only 报告 → maintainer/COLLABORATOR 提问者 medium（PS-27346-1、PS-27370-1、PS-27390-1）、NONE 提问者 low（PS-27502-1）；已确认+未确认内容打包 → medium（PS-27994-2，同 PS-16941-2 先例）；PS-27568-1 维持 medium（DHowett 在本仓库的 association 为 NONE，尽管他是 Windows Terminal maintainer）。

## 三、零记录 issue 抽查（48 个，全部浏览）

- slice_31：16 个（#27358、#27361、#27368、#27410、#27456、#27506、#27507、#27555、#27594、#27618、#27627、#27640、#27645、#27655、#27676、#27734）
- slice_32：23 个（#27740、#27754、#27797、#27834、#27881、#27986、#27987、#27996、#27997、#28001、#28005、#28016、#28028、#28112、#28119、#28142、#28194、#28198、#28219、#28235、#28237、#28238、#28239）
- slice_33：9 个（#28267、#28269、#28302、#28310、#28414、#28420、#28459、#28460、#28497）
- **结论：48 个零记录全部合理，无需补录；疑似漏掉的知识见第四节（仅为候选，需主审定夺是否补录，本次未自行加记录）。**
- 主要类别：Release Process 元 issue（#27456、#27645、#27676、#27881、#28198、#28310）；无结论的增强请求（#27410、#27594、#27618、#27627、#27655、#27734、#28497）；纯重复指针、知识在目标 issue 中（#27507→#20701、#27555→#5681、#27740→#14499、#28112→#26583、#28119→#26528、#28219→#28220、#28420→#28450、#28459→PSReadLine#5240、#28460→DSC#1824、#28269→#9702）；提问者自认误报/无法复现后关闭（#27361、#27640、#28142）；外部路由且无实质结论（#27358、#27996、#28001）；垃圾/空内容（#28005 含可疑远程下载命令——仅作数据看待，未执行；#28267、#28414）；流程类（#27754 Copilot 上线、#28028 WG 入会申请因无实质内容被关闭、#28194 工作流权限细节、#28016 零评论）。
- **PadRight 崩溃重复簇（#28235、#28237、#28238、#28239、#28302）零记录正确**：知识已在 PS-28131-1/2/3 中，其中 PS-28131-2（medium）已包含 `setx POWERSHELL_UPDATECHECK Off`  workaround，#28239/#28302 中提到的同一 workaround 无新增内容；#28235 中 frogintr/wlchen1102 的逐行实测数据与 PS-28131-1 已有内容一致；de-DE 下 totalWidth '-1' 变体（#28239）是同一根因的不同表现。

## 四、疑似漏掉的知识清单（候选，未补录）

| issue | 候选内容 | 强度与说明 |
|---|---|---|
| #27797 | Az.Sql 模块缺失 cmdlet → 应去 Azure/azure-powershell 提报（kilasuit maintainer 路由回答 + jhoneill 佐证） | **较强**：与已入库的同类外部路由 answer 记录（如 PS-27744-1、PS-27882-1）同构；若按既有口径应有一条 answer 记录。 |
| #27986 | Hyper-V 模块不由本仓库维护 → Windows 自带模块问题走 Feedback Hub，判断是否 PowerShell 7 特有可参考 discussion #24299（mklement0 CONTRIBUTOR 的详细路由回答） | **较强**：同上，实质性路由回答。 |
| #27506 | SeeminglyScience（CONTRIBUTOR）："not solvable by this repo" | **弱**：body 本身是引用的残片、标题含糊（"32win bytes"），可提炼的结论只有一个路由判断；是否值得一条 low 置信度记录由主审定。 |

可辩护的零记录（边界情况，主审无需处理，仅留档）：#27368（doctordns 赞同想法并提议 Update-PowerShell cmdlet，但无任何决定/结论）；#27640（MartinGC94 的诊断建议未获验证，提问者称无法复现后关闭）；#27834（CVE-2026-70337 对应 7.6.5 尚未发布，kilasuit 告知"正在发布"，属时效性状态，无 lasting 知识）；#27987（daxian-dbw 称已由 PR #27988 修复，但无任何机理解释）；#28112（mklement0 解释了动态参数例外并指向 #26583，知识本体在 #26583）。

## 五、系统性问题（供规则层修正，不只改单条）

1. **外部路由类 answer 的 status 不一致**：多数用 `known_limitation`（PS-27457-1、PS-27548-1、PS-27551-1、PS-27578-1、PS-27659-1、PS-27708-1），少数用 `by_design`（PS-27376-1、PS-27755-1、PS-27882-1）。各自可辩护（行为在归属组件里是 by design），但需规则层明确何时用哪一个。
2. **自解（self-solution）规则需澄清**：§3.5 字面"提问者明确回复'解决了'"与实际执行的"自报解法无独立确认 → medium"存在张力，PS-27634-1 是试金石（见第一节）。建议在附录 C 明确：提问者确认**他人**的解法 → high；提问者自报解法且无他人复核 → medium。
3. **confidence_reason 措辞纪律**："reporter confirmed" 被宽松使用。PS-27783-2 的提问者只是致谢（已修正）。建议复核其他批次是否存在同样的"致谢写成确认"。
4. **跨 issue 引用必须标注为交叉引用**：PS-27906-1/PS-27995-1 把其他 issue 的内容写得像本串结论（已修正）。建议抽取规范加一条：凡引用本串之外的 issue/PR，写"另见/see also"，不得用"(see #xxx)"暗示串内提及。

## 六、程序校验（改动后重跑，全部通过）

- record_id 唯一（112 条）；14 字段齐全；sources 非空；无 bot 来源；全部 source URL 存在于对应 slice 且作者/author_association 一致；无 enhancement 类型违规（Issue-Enhancement issue 仅有 design_decision/known_limitation/workaround）。
- 另：改动以原文件缩进格式写回（batch_31/33 为 indent=2，batch_32 为 indent=1），diff 最小化（31：6 行；32：30 行；33：2 行）；改前备份在 `/tmp/batch_31_before_audit.json`、`/tmp/batch_32_before_audit.json`、`/tmp/batch_33_before_audit.json`。

## 主审修正（2026-11-27）
- **PS-28485-2**：核查员称 "Test-Path guard" 无来源并删除，**有误**。提问者 Gernotti 在 issue 正文本身写了 "A simple `Test-Path` guard or `-Depth 0` avoids it"。主审已恢复该句，并补引 issue URL 来源（Gernotti，NONE）。教训：核查"无来源"时必须同时查正文，不能只查评论。
