# 第二遍 AI 核查报告：batch_06–10（2026-11-27）

## 范围与方法
- 范围：`data/knowledge_full_batch_06.json` 至 `data/knowledge_full_batch_10.json`，**323 条记录**（06: 67、07: 71、08: 69、09: 57、10: 59），覆盖 216 个 issue；另抽查 **34 个零记录 issue**（06: 5、07: 5、08: 5、09: 10、10: 9）。
- 事实来源：`data/api_slices/slice_06.json` 至 `slice_10.json`（唯一来源，未用外部知识）；点赞数据 `data/comment_reactions.json`。
- 规则依据：`docs/DESIGN.md` §3.5、§4、§4.6、附录 C；`data/author_weights.json`；`data/reactions_review.md`。
- 执行方式：程序预检先行（来源 URL/author/association、bot、Enhancement 类型、置信度依据、点赞候选），再分 5 个核查员逐条对照原文核对；主审对最高风险的 10 处改动逐一复核原文（全部属实），并对改后文件重跑程序校验。
- 各批小结：`/tmp/audit_batch_06.md`、`/tmp/audit_batch_07.md`、`/tmp/audit_batch_08.md`、`/tmp/audit_batch_09.md`、`/tmp/audit_batch_10.md`。

## 程序预检结果（核查前）
- 323 条记录：record_id 唯一、无缺字段、无空来源、无 bot 来源；全部来源 URL 在 slice 内存在且 author/association 一致；issue_title/issue_url/closed_at/labels 与 slice 一致；Enhancement 类型限制无违规。
- 10 条 high 的依据是提问者确认（06: PS-18778-2；07: PS-20379-1；08: PS-20469-2、PS-20685-2、PS-20747-2；09: PS-20827-2、PS-20843-1、PS-20945-2、PS-20952-1；10: PS-21030-1），全部人工核过原话。
- 1 条点赞候选：PS-19538-2（low，来源 +1=6），独立再核后同意 reactions_review.md 的不升级判定（见下）。

## 改动总览
- **改动记录 94 条（占 29%）**，未增删记录，未改 record_id / issue_number / issue_url / labels / closed_at。
- **置信度：降级 2 条、升级 3 条**。high 266 → **267**，medium 37 → **36**，low 20 → 20。

| 批次 | 记录数 | 改动条数 | 内容修正 | 置信度升降 | 来源修正 | 改动前 high/medium/low | 改动后 high/medium/low |
|---|---|---|---|---|---|---|---|
| 06 | 67 | 22 | 5（含 1 降级、1 状态变更） | 1 降 | 19（2 条与内容重叠） | 54/9/4 | 53/10/4 |
| 07 | 71 | 36 | 35（含 29 条引文问题、3 条编造） | 1 升 | 0 | 58/4/9 | 59/3/9 |
| 08 | 69 | 13 | 10 | 1 升 | 2（另 2 条计入内容修正） | 53/13/3 | 54/12/3 |
| 09 | 57 | 5 | 2 | 0 | 0 | 47/7/3 | 47/7/3 |
| 10 | 59 | 18 | 12（含 3 条状态变更） | 1 升 1 降 | 2 | 54/4/1 | 54/4/1 |
| **合计** | **323** | **94** | **64** | **2 降 3 升** | **23** | **266/37/20** | **267/36/20** |

注：batch_09 的 5 条改动含 status 修正 2 条与置信度理由修正 2 条（1 条重叠）；batch_10 的 status 分布：resolved 24→22、known_limitation 10→13、not_planned 4→3。

## 置信度升降 5 条
| 记录 | 变化 | 原因（主审已复核原文） |
|---|---|---|
| PS-19301-2（#19301） | high → medium | mklement0 自己说 "Not sure if it makes a difference"（Update-Help -Force 绕法），且 ThomasNieto 给出竞争性解释；因果存疑。 |
| PS-21028-2（#21028） | high → medium | 原称 reporter 确认绕法有效，reporter 原话是 "You still end up with the SamAccountName and the length of the ServicePrincipalName in the file. So the situation has not improved." |
| PS-20400-1（#20400） | medium → high | mklement0（CONTRIBUTOR）详细根因诊断 + 多用户复现 + 7.4.1 经 #20866 修复；原 "no maintainer confirmation" 未执行 contributor 规则。 |
| PS-20706-2（#20706） | medium → high | 原理由 "no maintainer comment explicitly confirms the fix" 是错的：kilasuit 2026-11-03 明确说 "we can close this issue out as it now having been fixed"。抽取漏看了晚期确认。 |
| PS-21021-2（#21021） | medium → high | kborowinski（CONTRIBUTOR）实测验证两条绕法：TERM=dumb 测试后确认 "suppressing virtual terminal support helps"、全局禁用 progress bar 使并行脚本不再崩坏。 |

## 最值得主审看的 3 处改动
1. **PS-20379-1（batch_07，伪造引文）**：预检称提问者 rgl 说过 "I was mistaken; the PowerShell.deb does not configure apt"——原文中根本没有这句话。rgl 原话是 "I might got confused with some other microsoft package that was doing that (e.g. the linked vscode one). it seems I have hallucinated... sorry." 撤回本身真实（加 rhubarb-geek-nz 对 7.2.14 两个 .deb 解包 postinst 的直接证据），high 保留，但 detail 与 confidence_reason 已按原文重写。本轮发现的最严重的单条伪造。
2. **PS-21028-2（batch_10，high → medium）**：记录称 reporter 确认绕法有效，实际 reporter 明确说情况没有改善。属于"提问者确认"类理由的反向误判。
3. **PS-20706-2（batch_08，medium → high）**：抽取时只看早期评论，漏掉了 kilasuit 在 2026-11-03 的晚期确认。说明"确认可能出现在讨论串末尾"，抽取须看完全串。

## 各批主要改动（摘要）
- **batch_06（22 条）**：系统性问题——19 条记录的 detail 引用了未列入 sources 的评论/正文内容（内容属实、来源缺失），已全部补齐。另 PS-19363-1 resolved → known_limitation（"getting fixed in #27347" 是另一 issue 的在修状态，非已确认修复）；PS-18778-1 把 kilasuit 个人倾向写成"团队决定"且编了理由，已纠正；PS-18778-2 high 保留，补 kilasuit 背书作实质依据；PS-19538-2 low 维持（+1=6 数量够但无人确认用过，同意 reactions_review）。
- **batch_07（36 条）**：系统性问题——29 条记录的 detail 把意译写进双引号当直接引文（改写、拼贴、归属错、整句伪造），已全部改回原文逐字引用或无引号意译。另 3 条编造的例子/事实陈述：PS-20007-2（`[int] $i = '3'; ($i += 'a')` 原文无此例且实际会报错）、PS-20273-1（`Write-Output`/`Get-Variable x` 对照复现在全串不存在）、PS-19998-2（Windows 下 `${function://foo}` 的结论与 mklement0 原文相反）。PS-20379-1 见上。
- **batch_08（13 条）**：PS-20739-1 把 mklement0 的机制解释错记到 maintainer IISResetMe 名下；PS-20768-1、PS-20783-1 引用了别的 issue 串里的编号作佐证（#20777/PR #20913、dotnet/runtime#77945 均不在本串）；PS-20747-1 把 CONTRIBUTOR SeeminglyScience 称为 maintainer；PS-20706-3 的 "Reporter-verified" 是错的（reporter 从未验证）；PS-20721-2 自动加载模式最终是 `\bAppX` 不是 `\bAppX\b`。
- **batch_09（5 条）**：PS-20843-1 status resolved → workaround_available（pin 包版本只是提问者工程里的绕法，依赖冲突本身未修复），且 "明确确认" 的理由夸大（原文只有一句 "THANKS!!!"，high 靠同一时间戳关闭 issue 的行为确认保留）；PS-20916-1 by_design → not_planned（命令未找到建议缺失是 bug，maintainer 明确拒绝独立修复）；PS-20816-1 措辞（功能请求 #20831 不是"fix"）；PS-20893-2 理由修正（2026 年跟帖是相关报告非独立验证，且原分析者自称推测）。
- **batch_10（18 条）**：PS-21055-2 resolved → known_limitation（summary 称 "implemented in PR #21302"，detail 自己写着合并未确认，且 issue 在 PR 开出前已被 bot 关闭）；PS-21082-1 同理（只有 WG 同意、无实现证据）；PS-21017-1 not_planned → known_limitation（无 maintainer 说过"不做"，只是以 duplicate 关闭并重开 #12168）；PS-21053-1 删自编例子 "07.12.2023 binds as July 12"；PS-21064-1 确认日期修正（2025-10-21 → 2025-01-16）；PS-20969-2 原文与记录相反（reporter 是用 symlink 名本身解决的）。

## 预检 10 条"提问者确认"型 high 的核实结果
- 属实 8 条：PS-18778-2（HymanZHAN "Yeah, I already had my workaround in my $PROFILE"）、PS-20469-2（"Yeah. That works"）、PS-20685-2（正文 "was an effective workaround"）、PS-20747-2（"makes things work as expected"）、PS-20827-2（"function working fine"）、PS-20945-2（"Confirmed this is fixed now." + 7.2.19 transcript）、PS-20952-1（"You are absolutely right. disregard."）、PS-21030-1（手动运行符合预期、改用日期比较后 "it works like a charm"）。
- 部分属实 1 条：PS-20843-1（只有 "THANKS!!!"，无"解决了"的明确表述；high 靠关闭行为保留，理由已重写）。
- 伪造引文 1 条：PS-20379-1（见上；撤回本身真实，high 保留）。

## 零记录 issue 抽查（34 个，0 个确定性问题）
| 批次 | 抽查数 | 结论 |
|---|---|---|
| 06 | 5（19062、19180、19452、19767、19769） | 0 确定性问题；3 个边界候选（见疑似漏掉清单） |
| 07 | 5（19793、20039、20113、20166、20412） | 0 问题；#20412 边界候选 |
| 08 | 5（20500、20557、20614、20666、20774） | 0 问题 |
| 09 | 10（20813、20833、20836、20837、20842、20862、20868、20870、20896、20900） | 0 错记；2 个疑似漏记（#20813、#20833） |
| 10 | 9（20983、20998、21004、21056、21058、21069、21075、21092、21103） | 0 问题；2 个边缘候选（不建议补） |

#20870 独立再核：仅 rhubarb-geek-nz 一句未经验证的建议，零记录合理，与附录 C 既有判定一致。

## 疑似漏掉的知识清单（均未自行补录，请主审定夺）
1. **#19462（最值得补）**：ArmaanMcleod 提议删掉 `GetDynamicParameters` 里的 `PathType == TestPathType.Any` 检查，iSazonov（COLLABORATOR）附议；WG 表决后、issue 关闭前 maintainer 认可的修复方向，现有三条记录均未提及。候选：design_decision，high 可议。
2. **#20813（建议 medium root_cause）**：CarnaViire 指出 .NET 6 HttpClient 重试策略变更（dotnet/runtime#60644），提问者在 .NET 8 SDK 下于 PowerShell 之外复现。作者均为 NONE、无 maintainer 背书，最高只到 medium。
3. **#20833（建议 low/medium workaround）**：237dmitry 提议 `POWERSHELL_UPDATECHECK=Off`，rhubarb-geek-nz 认同可用。注意只是缓解"提示烦人"，不等于所请求的默认关闭功能，记录时须写清边界。
4. **#20412（边界）**：MartinGC94 的个人 `GetCommandAndVerb.ps1` 补全脚本，无他人验证、外部个人仓库链接；可考虑 low workaround 或维持零记录。
5. **#19062（边界）**：mklement0 的分析（`$PSNativeCommandUseErrorActionPreference` 不作用于 .ps1 是"obvious and unjustified inconsistency"），sba923 质疑、无 maintainer 定论。候选 medium root_cause/known_limitation。
6. **#19767（边界）**：正文引用的 jhoneill 结论（类方法里作用域不继承，须写 `$this.Foo`），引自另一 issue（#19757），本串仅一人赞同、无 maintainer 确认。候选 medium/low answer。
7. **#20896（视规则而定）**：maintainer SteveL-MSFT 称与 PSReadLine#1471 重复；按 PS-20860-1 的先例（重复指向记为 low）可记一条，但必须同时记录提问者的反驳。
8. **#19769（弱）**：正文根因猜测（XmlAttribute 实现 IEnumerable），仅 reporter 一人、"likely"措辞。候选 low root_cause。
9. **#21103、#21056（不建议补）**：前者是单人重装 dotnet 后问题消失的一次性环境问题；后者是 snap 发版延迟的时效性运维状态。
10. **#19486 的上下文缺口（非新增记录）**：PS-19486-1 的 detail 称报告者"Win10 正常、Win11 失败"，但 mkellen1 在两台 Win10（21H2/22H2）7.3.4 上复现了类似 TLS 失败，与叙事部分冲突，未写入记录；主审认为重要可在 detail 补一句。

## 未发现的问题
- 同一 issue 内两条 high 记录结论矛盾：**无**（5 批逐对检查；仅 PS-20893-1/PS-20893-2 存在已明写的张力）。
- Enhancement 标签限制：**无违规**。
- 编造版本号：**无**（batch_06 逐条核对；其余各批未发现）。
- 来源 URL/author/association 错误、bot 来源、空来源、重复 record_id：**无**（改后重跑程序校验通过）。

## 系统性问题（请主审注意，供规则层修正）
1. **意译写成直接引文（batch_07，29 条）**：抽取把意译、改写甚至拼贴放进双引号，内容实质大多正确但引文不可信。建议后续 wave 在 prompt 中加"双引号内必须是原文逐字复制，意译一律不用引号"；并对其他 batch 用同样方法做程序化引文比对（抽出全部双引号长句、归一化空白与 markdown 后与原串比对，人工复核未命中项；本批复查后剩余 11 处未命中均为代码片段双引号的正则误报）。
2. **跨 issue 编号串位（batch_08，2 条）**：PR 号/issue 号/外部 issue 号写进了不属于它的讨论串。建议对"编号类断言"做"必须出现在本串"的硬校验。
3. **来源不全（batch_06，19 条）**：detail 写的内容属实但所引来源中没有。建议规则：detail 的每个事实断言都须有 sources 覆盖。
4. **"提问者确认"类理由是高危区**：10 条预检 high 中 1 条伪造引文、1 条夸大、1 条反向误判（batch_08 的 PS-20706-3 "Reporter-verified" 亦错）。该类理由须逐字核对原话。
5. **"PR 已开 = 已修复"的过度推断（batch_06/10，共 4 条）**：PS-19363-1、PS-21055-2、PS-21082-1 已改；同类待定见下。status 须以"修复是否落地"判定，PR 开出不等于合并。
6. **晚期确认易被漏看（batch_08）**：PS-20706-2 的 maintainer 确认在 2026-11-03，抽取只看早期评论会漏掉；抽取须看完全串。

## 待主审定夺的规则问题
1. **Contributor 规则的适用边界**：batch_10 复核采用的口径是"contributor 确认了他人结论或以实测验证了结论"才可推 high，contributor 本人作为唯一陈述者且无人佐证的不推（否则几乎所有 mklement0 的单人解释都会自动变 high）。如主审认为应放宽，PS-21104-1（mklement0 单人解释 .NET 路径解析差异，medium）与 PS-21081-1（mklement0 报告的 bug，low）是首先要重议的两条。
2. **"修复 PR 已开 + issue 以 completed 关闭"但无合并确认的三条**：PS-21083-1（PR #21085）、PS-21021-1（PR #24911）、PS-21095-1（无 PR 号）的 status=resolved 保留未改，与已改的 PS-21055-2 / PS-21082-1 / PS-19363-1 同类。如主审要求线程内必须有合并确认，这三条应同等处理。
3. **not_planned 的定义**：batch_06 内统一为"关闭时无实施计划/排期"（含 WG 积极表态但无计划者），与"明确拒绝"共用同一值；batch_09/10 按"明确拒绝/无计划"区分使用。如需收紧定义应全批统一处理。
4. **疑似漏掉的知识是否补录**：首要是 #19462（见清单第 1 条）。本次复核按任务要求未自行补录。

## 改后程序校验（主审重跑，2026-11-27 22:12 UTC）
- 5 个 batch 文件：记录数不变（67/71/69/57/59），record_id 唯一，14 字段齐全，sources 均非空，无 bot 来源；全部来源 URL 在 slice 内存在且 author/association 一致。
- 注意：`data/knowledge_base.json` 于 22:11 UTC 被重新合并过一次，batch_07 的最后 3 处 detail 修改（PS-20011-1、PS-20181-2、PS-20401-1，均为引文标点层面的收尾修正）晚于该次合并，**需再合并一次**才能进入 knowledge_base.json，之后再重建 MVP / 重跑评估。

## 改动前后计数总表
| 置信度 | 改动前 | 改动后 |
|---|---|---|
| high | 266 | 267 |
| medium | 37 | 36 |
| low | 20 | 20 |
| 合计 | 323 | 323 |
