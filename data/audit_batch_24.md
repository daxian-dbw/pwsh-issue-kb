# Batch_24（slice_24）第二遍复核报告

- 复核人：第二遍核查员（subagent）
- 日期：2026-11-27
- 范围：61 条记录、40 个 issue；零记录 issue 10 个全部抽查
- 事实来源：`data/api_slices/slice_24.json`（唯一事实来源）；点赞数据 `data/comment_reactions.json`
- 改动文件：`data/knowledge_full_batch_24.json`（原位修正，未增删记录，未改 record_id / issue_number / issue_url / labels / closed_at）
- 计数变化：high 51 → **50**，medium 4 → **5**，low 6 → **6**；status 变化：resolved 13 → 11，known_limitation 15 → 17

## 改动清单（19 条记录）

### 内容修正（11 条）

| 记录 | 改了什么 | 为什么 / 依据原文 |
|---|---|---|
| PS-25591-1 | summary 删去 "server-side" | StevenBucher98 原文只说 "it should be mitigated"（#25591 comment 2905813842），未说服务端缓解；"server-side" 是抽取时加的推断 |
| PS-25599-1 | detail 中 "The startup error occurs because the profile tries to activate the conda base environment" 改为转述提问者原话（条件句） | Laubeee 原文是条件句："if the error on startup is because it tries to activate the base env, it seems it's all conda related"（#25599 comment 2905178797），原表述把推测写成了定论 |
| PS-25607-1 | summary "combined with a later foreach using the same variable name" → "combined with a later assignment to the same variable (e.g. in a foreach loop)" | mklement0 的最简复现 `& { ForEach-Object { [string] $e = 'foo'}; $e = 'bar'}` 不含 foreach 也会触发（#25607 comment 2914246352）；原表述把触发条件写窄了 |
| PS-25625-1 | detail 删去 "The issue only appears on the PTY stdout stream, not in a graphical terminal" | 正文只描述了 conhost.exe 作 PTY 子进程时 stdout 流上的双提示，未提及图形终端对比；改为与正文一致的表述 |
| PS-25629-1 | detail "full-width brackets ()" → "full-width square brackets "（例：`.\空中.txt`） | kasini3000 原文建议的是 `.\空中.txt`（#25629 comment 2936224220），原记录写成 ASCII 圆括号 ()，字符错误，会误导用户 |
| PS-25647-1 | summary "the error comes from the WMI provider via WinRM" → "the error appears to come from …" | SteveL-MSFT 原文是 "the issue appears to be between WinRM (WS-Man) and the WMI provider"（#25647 comment 6638044494），原表述丢掉了 maintainer 的 hedging |
| PS-25657-2 | summary 代码 `[TypeAccelerators]::Add('DateTimeOffset', [System.DateTimeOffset])` → jhoneill 原文的反射写法 `$ta = [powershell].Assembly.GetType('System.Management.Automation.TypeAccelerators'); $ta::Add('DateTimeOffset', [System.DateTimeOffset])` | jhoneill 原文（#25657 comment 2972762804）就是反射写法；`[TypeAccelerators]` 本身不是默认可解析的类型名，原记录改写后的代码与原文不一致且可能无法运行 |
| PS-25676-1 | summary "is not configured" → "appears not to be configured"；detail "the maintainer's Windows 11 24H2" → "mklement0's Windows 11 24H2" | mklement0 原文是 "I presume … it seems that Windows PowerShell is not configured"（#25676 comment 2987922182）；且 mklement0 是 CONTRIBUTOR 不是 maintainer，"the maintainer's" 身份错误 |
| PS-25677-2 | summary "this is a known bug tracked in #21074" → "iRon7 guesses this is a bug, possibly the one tracked in #21074" | iRon7 原文是 "I guess this part is actually a bug, see: #21074"（#25677 comment 2986672650）；原 summary 把猜测写成了已确认的结论，与本条 detail 自身的 "guesses" 表述也自相矛盾 |
| PS-25683-1 | detail 删去 "(7.5.3 per the #24749 records)" | 该版本号不在本 slice 的讨论串里，是跨 batch 的引用，无法以 slice_24 验证；串内只说 "planned for the next release" |
| PS-25692-1 | summary "declined a -MultipleProperties switch for Group-Object" → "declined to split Group-Object's combined \"Name\" column into separate columns" | 正文与 TobiasPSP 的 WG 回复（#25692 comment 3607954745）均未提过 "-MultipleProperties" 这个开关名，开关名是抽取时编造的 |

### 状态修正（2 条，resolved → known_limitation）

| 记录 | 改动 | 依据 |
|---|---|---|
| PS-25616-1 | status resolved → known_limitation；detail 追加 "no merged PR is evidenced in-thread, so the fix is not confirmed delivered" | 串内证据只有 kilasuit 的 "Local Build completed and PR incoming"（#25616 comment 3087036765），无 PR 号、无合并确认。按"问题本身是否已修复"判，修复未证实；与本批 PS-25607-1、PS-25618-1（已确认的 bug、无修复证据 → known_limitation）的处理一致。置信度仍为 high（WG 认定 bug 的 maintainer 确认无误） |
| PS-25683-1 | status resolved → known_limitation；confidence_reason 同步更新 | 串内只有非 maintainer 用户说 "a fix has been submitted: PR #25497"、"planned for the next release"（#25683 comment 2997274616 / 2997292120），无 maintainer 确认、无合并/发布证据。修复仅处于"已提交、计划中"状态，不能记 resolved |

### 置信度降级（1 条，high → medium）

| 记录 | 改动 | 依据 |
|---|---|---|
| PS-25665-2 | confidence high → medium；summary "installing the current nuget … fixes it" → "… is the suggested fix"；confidence_reason 改写 | ShawZG 原文只说发现 Ubuntu 官方 nuget 太旧、指向 mono-project 下载页（#25665 comment 2982711896），串内没有任何"装了新版后 hang 解决"的确认。原 confidence_reason "Reporter found and confirmed the cause and fix" 言过其实：原因找到了，修复未确认 |

### 来源补引（7 条，只加 source，不改结论）

以下记录的 summary/detail 中有断言取自正文或串内未被引用的评论，原 sources 未覆盖，逐条补引（URL、作者、association 均已与 slice_24 逐一核对）：

| 记录 | 补引来源 | 覆盖的断言 |
|---|---|---|
| PS-25611-1 | issue 正文，mklement0（CONTRIBUTOR） | 技术细节（"-" 开头 token 不作位置参数、`--` 被读作空参数名、单参数脚本时 `--` 可用）全部来自提问者正文，原 sources 只有 rkeithhill 的 WG 短评 |
| PS-25648-1 | issue 正文，AdrianKoshka（NONE） | 报错原文与 `-ArgumentList $true` 绕过写法来自正文；原 sources 只有 iSazonov 的.NET 支持政策说明 |
| PS-25630-1 | mklement0 第二条评论（#issuecomment-2936248829） | detail 中 Out-Null / Write-Host 帮助文档修订建议出自该评论，原 sources 只有第一条评论 |
| PS-25676-1 | Tudsday（NONE，#issuecomment-2987941542） | detail 中"试过 EnableVisualStyles() 无效、已开 dotnet/winforms#13548"出自该评论，原 sources 只有 mklement0 的两条评论 |
| PS-25692-1 | iRon7（NONE，#issuecomment-3007761471） | detail 中 WithCounterName 参数建议出自该评论 |
| PS-25692-2 | jhoneill（NONE，#issuecomment-3010334569） | detail 中 ScriptProperty 替代方案（`$this.group[0]` / `$this.values[0]`）出自该评论，原 sources 只有 TobiasPSP |
| PS-25700-1 | issue 正文，rgl（NONE） | 根因表述（"APT package synchronization problem … from time to time"、发布流程问题）来自提问者正文；原 sources 只有 kilasuit 的一句 "This has since been resolved" |
| PS-25701-1 | issue 正文，MatejKafka（CONTRIBUTOR） | detail 中 TryNormalSearch / CommandSearcher 根因分析来自提问者正文的 "Root cause" 一节；原 sources 只有 daxian-dbw 的 by-design 回复 |

## 未改动的抽查结论

- 全部 61 条记录的 source URL、author、author_association、is_maintainer 均已用程序逐条核对 slice_24：**0 条错误 URL、0 条作者/身份不符、0 条 bot 来源**（microsoft-github-policy-service[bot]、similar-issues-ai[bot] 均未被引用）。
- 抽查核对原文后确认无误的记录（逐条读过所引评论）：PS-25578-1/2、PS-25581-1/2、PS-25589-1/2、PS-25595-1、PS-25599-2、PS-25603-1、PS-25604-1/2、PS-25607-2、PS-25613-1/2/3、PS-25615-1/2、PS-25616-1（除 status 外）、PS-25618-1、PS-25624-1、PS-25625-1（除 detail 一句外）、PS-25630-2、PS-25635-1、PS-25642-1/2、PS-25646-1、PS-25647-1（除 hedging 外）、PS-25648-1（除来源外）、PS-25657-1、PS-25665-1、PS-25675-1、PS-25677-1、PS-25678-1/2/3、PS-25684-1/2、PS-25692-2（除来源外）、PS-25700-1（除来源外）、PS-25701-1（除来源外）、PS-25710-1、PS-25711-1、PS-25713-1、PS-25719-1/2、PS-25724-1、PS-25727-1/2。
- 同一 issue 内两条 high 记录结论矛盾：**未发现**。特别检查：PS-25607-1（bug）vs PS-25607-2（绕法）无矛盾；PS-25677-1（绕法有效）vs PS-25677-2（-ProgressAction 疑似 bug）无矛盾；PS-25613-1/2/3（根因/Won't Fix/绕法）一致；PS-25678-1（WG 拒绝）vs PS-25678-2（已知限制）vs PS-25678-3（绕法）一致。
- Issue-Enhancement 标签的 issue：程序检查，**无违规类型**（只出现 design_decision / known_limitation / workaround）。
- 点赞复核：全部来源评论的 +1 均 < 3（程序核对 comment_reactions.json），**无任何记录满足"单一来源 +1 ≥ 5 且内容实质+有确认"的升级条件**，也无 medium/low 记录因点赞需要升降级。
- 置信度抽查：high 的依据逐条核对，均为 maintainer（MEMBER/COLLABORATOR）确认、CONTRIBUTOR 确认（含 mklement0、SeeminglyScience、jborean93、MatejKafka 等，按 2026-11-27 用户决定等同 maintainer 确认）、sdwheeler 不适用本批、WG 总结留言、提问者明确确认"解决了"、或关闭该 issue 的 PR 佐证；medium/low 的理由与事实相符（PS-25581-1 maintainer 建议但自称 "I'm not sure"；PS-25589-2 两个 NONE 用户；PS-25657-2、PS-25719-2、PS-25727-2 单一 NONE 用户未确认）。

## 零记录 issue 抽查（10 个，全部浏览讨论串）

| Issue | 结论 | 理由 |
|---|---|---|
| #25577 Release Process for v7.x.x | 合理 | 发布流程 checklist，#25532 的重复；串内只有 similar-issues-ai[bot] 与政策 bot 评论，无人类知识 |
| #25588 能不能简化一下又长又臭的参数指令？ | 合理 | 抱怨帖；仅一条 CONTRIBUTOR 的玩笑回复（"那你别用😅"）与一首 kasini3000 的歌，无任何结论 |
| #25608 "no" | 合理 | 正文只有一个 patreon 链接，垃圾信息 |
| #25609 "n" | 合理 | 正文只有一个 patreon 链接，垃圾信息 |
| #25619 Unable to start the program | 合理 | 截图报错，无任何人类评论；bot 提示 100% 相似于 #25618，知识已在 #25618 记录中 |
| #25660 Download Windows | 合理 | 垃圾信息（正文 "z" / "4" / "5"），kilasuit 回复 "Spam issue" |
| #25661 Download - Windows 11 | 合理 | 同上，kilasuit 回复 "spam issue" |
| #25674 Release Process for v7.x.x | 合理 | 发布流程 checklist，只有政策 bot 评论 |
| #25694 Latest PowerShell build from `main` crashes on tab completion | 合理（边缘） | 有完整复现代码，但串内除 bot 外只有 kborowinski（CONTRIBUTOR）一句 "@MartinGC94 Could you have a quick look at this. It seems like another infinite loop."——无根因、无修复、无结论，无法抽取；见下节"疑似漏掉的知识" |
| #25695 Powershell | 合理 | 转贴 #3400 的 AI 生成内容，MatejKafka 回复 "AI generated slop"，无知识 |

抽查数 10，问题数 0。

## 疑似漏掉的知识清单（未自行补录，供主审定夺）

1. **#25694**：tab completion 崩溃的完整复现（enum + `[CmdletBinding()] param([Reboot]$Reboot)` + 哈希表构造）在串内，但无人诊断、无结论。按"无明确出处不抽取"的规则，零记录合理；若主审认为复现本身值得一条 troubleshooting 记录，需另行抽取（注意：kborowinski 的 "another infinite loop" 只是猜测，不能作根因）。
2. **#25625**：jhoneill 建议 `function prompt { return}` 以去掉多余提示，提问者试过后表示仍有残留（`ps>` + `>>`），未解决——不构成已确认 workaround，未补录，合理。
3. **#25619**：与 #25618 同一 CET shadow-stack 崩溃（bot 相似度 100%），但串内无人确认；知识已由 #25618 的记录覆盖，未补录，合理。
4. **#25578**：237dmitry 提出的字符串插值绕法（`pwsh -c " & { Set-Content -Path $myPath -Value '$myVar'}"`）被 mklement0 明确评为次优（"suboptimal"），且提问者正文已有同类写法，未补录，合理。
5. **#25607**：ravindUwU 在 issue 关闭后请求标记 "keep" 以免 bot 关闭——流程性请求，无知识价值，未补录。

## 系统性错误（供规则层修正）

本批反复出现同一类问题，建议回流到抽取 prompt / 规则层：

1. **"已提交/计划中的修复"被记为 resolved**（2 条：PS-25616-1、PS-25683-1）。抽取时把 "PR incoming"、"fix submitted, planned for next release" 当成了"已修复"。规则建议：status=resolved 要求串内有"修复已合并"或"已发布/已验证修复"的证据；仅有"PR 已提交/即将发布"时记 known_limitation，并在 detail 注明修复状态。同批 PS-25624-1（maintainer 明确说 "was also fixed in PR #25346"）是 resolved 的正确对照。
2. **提问者未确认修复时，confidence_reason 写"已确认"**（PS-25665-2）。"找到了原因 + 指出了修复途径"不等于"确认修复有效"；只有提问者明确说解决了、或有人验证通过，才能写"确认"。
3. **正文/未引用评论里的断言没有对应 source**（7 条补引）。抽取时 summary/detail 常混用正文信息与评论信息，但 sources 只列评论。规则建议：凡 detail/summary 中有取自正文的事实，必须把 issue 正文 URL 列为 source（本批 PS-25604-2、PS-25629-1、PS-25719-2 已有此做法，应统一）。
4. **猜测语气丢失**（PS-25599-1、PS-25647-1、PS-25677-2、PS-25676-1）。"I guess"、"appears to be"、"if … it seems"、"I presume" 四类 hedging 在抽取时被写成了定论。规则建议：抽取时保留原文的确定程度，summary 不得比来源更肯定。
5. **代码/命令被改写后与原文不一致**（PS-25657-2 最严重：把反射写法改写成 `[TypeAccelerators]::Add(...)`，该写法本身可能无法解析）。规则建议：代码片段必须逐字抄录原文，禁止"简化"或"规范化"改写；改写后须逐字符比对原文。
6. **凭空编造参数名**（PS-25692-1 的 "-MultipleProperties switch"）。规则建议：参数名、开关名、版本号只许抄录来源中出现的，不得按语义"起名"。

## 改动前后计数

| | 改前 | 改后 |
|---|---|---|
| high | 51 | 50 |
| medium | 4 | 5 |
| low | 6 | 6 |
| 总计 | 61 | 61 |
| resolved | 13 | 11 |
| known_limitation | 15 | 17 |
| workaround_available / by_design / not_planned | 18 / 9 / 6 | 18 / 9 / 6（不变） |

## 自查结果

程序自查通过：61 条记录，record_id 唯一，14 字段齐全，sources 均非空，无 bot 来源，全部 source URL、author、author_association 均与 slice_24 原始讨论串逐一核对一致；未动其他 batch 文件，未跑 merge，未重建 MVP。
