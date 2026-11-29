# 第二遍 AI 核查总报告：batch_11–15（2026-11-27）

## 范围与方法
- 对象：`data/knowledge_full_batch_11.json` 至 `data/knowledge_full_batch_15.json`，**321 条记录**（209 个 issue），全部逐条对照原始讨论串核对；另抽查 41 个零记录 issue。
- 唯一事实来源：`data/api_slices/slice_11.json` 至 `slice_15.json`；点赞数查 `data/comment_reactions.json`。
- 规则依据：`docs/DESIGN.md` §3.5、§4（含 §4.3、§4.6）、附录 C；`data/author_weights.json`；`data/reactions_review.md`。
- 执行方式：5 个复核员并行，每批一人，改动原位写入各自 batch 文件；分批报告在 `data/audit_batch_11.md`、`data/audit_batch_12.md`、`data/audit_batch_13.md`、`data/audit_batch_14.md`、`data/audit_batch_15.md`。本报告为汇总。
- 前置状态：batch_15 已做过作者权重复核（见 `data/reaudit_batch_15.md`，17 条升级），本次以文件当前状态为准，未推翻其结论；PS-23899-2 的补来源升级已核实无误（SeeminglyScience 评论 `issuecomment-2161231102` 确实存在、确为 CONTRIBUTOR、确实确认了结论）。

## 总计数
| | 复核记录数 | 改动记录数 | 内容修正 | 置信度升降 | 来源修正（记录数） | status 修正 |
|---|---|---|---|---|---|---|
| batch_11 | 55 | 3 | 3 | 0 | 0 | 0 |
| batch_12 | 74 | 15 | 5 | 1 降 | 9（补 10 条来源） | 1 |
| batch_13 | 54 | 6 | 4 | 1 降 | 2（补 2 条来源） | 1 |
| batch_14 | 75 | 6 | 3 | 1 升 | 2（补 2 条来源） | 2 |
| batch_15 | 63 | 10 | 5 | 0 | 7（补 11 条来源） | 0 |
| **合计** | **321** | **40（12.5%）** | **20** | **3（降 2、升 1）** | **20（补 25 条来源）** | **4** |

注：一条记录可兼多类改动，故类型数之和大于改动记录数。无增删记录；未改 `record_id`、`issue_number`、`issue_url`、`labels`、`closed_at`。

### 置信度变化
| | 改动前 | 改动后 |
|---|---|---|
| high | 261 | 259 |
| medium | 50 | 53 |
| low | 10 | 9 |
| 合计 | 321 | 321 |

降级 2 条：PS-21293-1（high→medium）、PS-21386-2（high→medium）。升级 1 条：PS-21553-3（low→medium）。
status 变化：resolved 86→82（-4：2 条改为 workaround_available、1 条改为 known_limitation、1 条改为 by_design），workaround_available 92→94，known_limitation 55→56，by_design 61→62，not_planned 27 不变。

## 改动清单（按批）

### batch_11（3 条，均为内容修正）
1. **PS-21254-1** — `confidence_reason`：kilasuit 原文明确说 "I'm not on the team so can't confirm this for sure"，原理由把他写成与 StevenBucher98 并列的确认者；改写为只计 StevenBucher98 的确认，high 维持。依据：`#21254#issuecomment-1957480149` / `-1992350927`。
2. **PS-21200-1** — summary "was rejected" → "was argued against"：串内无任何 maintainer/WG 否决，issue 在 mklement0 发表反对意见前已关闭；实际只是 mklement0 与 jhoneill 各自论证反对。
3. **PS-21221-1** — summary/detail "identified it as a regression" → "a likely regression" / "seems to have been a regression"：MartinGC94 原文是试探性判断。

### batch_12（15 条）
1. **PS-21293-1** — high→medium：唯一根因依据是 SteveL-MSFT 的 "Seems like double-wide characters aren't being taken into account…"，措辞试探；同批 PS-21312-2 因 "I guess…" 正确评 medium，属执行不一致。
2. **PS-21267-1** — resolved→known_limitation；detail 修正：WG 只是 "believe" 修复正在当前 .NET preview 中进行，线程内无修复确认，issue 系 bot 以 external 关闭；"Returned on preview.1" 被过度解读为"preview.2 回归"，改为中性表述。
3. **PS-21316-1** — detail 日期笔误 "November 2026-11-06" → "2024-11-06"。
4. **PS-21314-1** — 跨 issue 事实串位：mklement0"在 WinPS 与 7.4.1/7.5.0-preview.2 均无法复现"出自重复 issue #21315，#21314 串里他只说过所贴代码永远不会显示 listbox；改写为正确归属。
5. **PS-21369-2** — 代码引用失真：`[string]::Join("-" …)` → `"@"`（mklement0 原文）。
6. **PS-21347-1** — summary "negative values were rejected starting in 7.4 (PR #19715)" → "after the change in PR #19715"："starting in 7.4" 在来源中无依据。
7. **PS-21262-3** — detail 追加 rhubarb-geek-nz 的 Linux 尝试建议与 jborean93 的 OpenSSL 确认；补 2 条来源。
8. **来源补全 8 条**（各补 1 条）：PS-21286-2、PS-21295-2、PS-21319-1、PS-21300-1、PS-21295-2、PS-21312-3、PS-21322-3、PS-21338-2、PS-21370-2——detail/summary 引用了正文或某评论内容，但 sources 里没有对应 URL，均按"正文来源用 issue URL"补齐。

### batch_13（6 条）
1. **PS-21386-2** — high→medium，resolved→workaround_available：原记录称 reporter"明确采用了" MultipartFormDataContent 方案，实为误读——jborean93 列出的两种办法顺序是 (1) `-InFile`、(2) multipart，reporter 的 "I am going to use your first solution" 指 -InFile；且他随后报告重测得 ShareFile 端点 "No files were received!"；multipart 方案串内从未被验证（jborean93 本人也只说 "I think this should work"）。confidence_reason 重写并注明降级理由；detail 补说明；补 1 条来源（reporter 后续评论）。
2. **PS-21386-1** — 同一误读修正：detail 与 confidence_reason 中"reporter 采用了 MultipartFormDataContent 方案"改为 -InFile；补 1 条来源；high 维持（根因诊断本身由 maintainer 做出）。
3. **PS-21385-1** — confidence_reason 重写：原理由称"多个 reporter 确认有效"，实际串内无人明确确认；真实依据是点赞规则——dixonwille 单条评论 +1 = 6（已核实），内容实质且作者自报已执行；detail 末句 noble 迁移步骤按 mihailim 原话修正（换源后 apt upgrade 或 reinstall，再 purge 旧 libicu）。
4. **PS-21410-1** — summary 删除 "[string]::IsNullOrEmpty()" 建议：该调用未出现在任何来源中。
5. **PS-21471-1** — gregsdennis 身份表述收紧："JsonSchema.Net 作者"在 slice 内无法验证，改为"who made the change to Test-Json's schema handling, per his own comment"。
6. **PS-21402-1** — detail 删除 "#4217 (closed for inactivity)"：关闭状态在 slice 内无法验证。
7. **PS-21403-2** — summary "keep a trailing newline" → "added trailing whitespace at the end"：reporter 原话是 "add the spaces at the end"。

### batch_14（6 条）
1. **PS-21548-1** — detail：7.4.6 修复的事实在本 issue 串里根本没有出现，它来自 #23197；改写为 "See also #23197" 引用。
2. **PS-21548-2** — summary 删除 "Debian bookworm"（出自 #23197 anttiah 的评论）；detail 7.4.2→7.4.3（JAMIL8051 实际安装的是 7.4.3）。
3. **PS-21553-3** — low→medium：原 confidence_reason 写 "never verified"，但提问者 Hashbrown777 在同一串里明确说该写法 "does function"；detail 尾句同步修正；补 1 条来源。
4. **PS-21558-2** — resolved→by_design：Engine WG 明确裁定 by design，与同 issue 的 PS-21558-1 统一。
5. **PS-21540-2** — resolved→workaround_available：本批 28 条 workaround 中唯一 status 为 resolved 的一条；产品行为本身未被修改。
6. **PS-21513-1** — 补 1 条来源 jborean93（cmdlet 列举的真实出处，原记录把该列举归于 WG 评论）；detail 补 "-Force"。

### batch_15（10 条）
内容修正 5 处：
1. **PS-23996-1** — summary "In PowerShell 7.4.3" → "In PowerShell 7"：讨论串全文无任何版本信息，7.4.3 属按时间推断版本，违反 §3.5"不推断版本"。
2. **PS-23868-1** — detail "He submitted a fix PR" → "He said he would submit a fix PR"：原文只说 "will submit a PR"，串内无 PR 链接。
3. **PS-23968-1** — summary "because of the release-pipeline migration" → "following the release-pipeline migration"：因果只来自 "may be causing this" 的推测。
4. **PS-23899-2** — detail 补注脚：SeeminglyScience 后文实测同一写法约 4 MB，"0 GB" 是 GB 取整假象。
5. **PS-23899-2** — confidence_reason 去除自相矛盾的首句（"no maintainer confirmation in the thread"与随后的升级说明并列）。
来源修正 7 条记录、补 11 条来源：PS-23968-2（+3）、PS-23975-1（+2）、PS-23978-2（+1）、PS-23880-1（+1）、PS-23899-1（+1）、PS-23993-2（+1）、PS-23968-1（+2）。均为 detail 或 confidence_reason 点名引用了某条评论，但该评论不在 sources 中。

## 未改动的结论
- 其余 281 条记录逐条对照原文后无改动：type/status 正确，summary/detail 忠实，来源 URL/作者/association 与原文一致，无 bot 来源。
- 全部 high 记录的置信度依据已复核（maintainer/CONTRIBUTOR/sdwheeler 确认、提问者明确回复"解决了"、关闭 PR 佐证、或点赞复核依据）；batch_15 的 17 条刻意未升级 medium 与 17 条复核升级 high 逐条重核，结论全部维持；点赞再核查无遗漏升级（各批 medium 来源最高 +1 均未达 5；全批唯一 +1 ≥ 5 的评论已是 PS-23974-1 的来源）。
- 同一 issue 内两条 high 记录结论矛盾：未发现（多记录 issue 已逐对检查）。
- Enhancement 标签 issue 的记录均为 design_decision / known_limitation / workaround，符合附录 C。
- 边界判断留档（未改动）：batch_14 的 PS-21784-3（捆绑两种做法但均出自同一 CONTRIBUTOR 且其一有提问者确认，保留 high）、PS-21557-1/PS-21540-1（root_cause+resolved 的"已解释并结案"口径）、PS-21530-1（问答性质但因 Enhancement 标签取 workaround）；batch_15 的 PS-23827-2（正文自述绕法有效作 high 依据）、PS-23974-1（status resolved 但 issue 以 duplicate 关闭，仅有 maintainer "This is getting fixed!"）、PS-24018-1（机制表述仅由引用的 #5579 支撑）；batch_12 的 PS-21319-1/PS-21367-1（resolved 仅凭 In-PR 标签+关闭，保留，见系统性观察第 4 条）。

## 零记录 issue 抽查结果（41 个，逐个读串）
- **41 个全部读过；0 个必须补录；5 个边界候选 + 1 个数据缺口**，均未自行补录，见下节。
- 其余 35 个零记录合理：重复 issue（#21122、#21378、#21479、#21489、#23972、#23784）、无评论/仅 bot（#21185、#21228、#21383、#21273、#21275）、提问者自查/转投/自行关闭（#21147、#21209、#21261、#21511、#21524、#21602、#23835、#23840、#23883、#21287、#21359、#21360、#21365、#21251、#21436、#21465、#21470、#21481、#21509、#21240、#21366 除外见下）。

## 疑似漏掉的知识清单（未补录，供主审定夺）
1. **#21242** — 可能漏 1 条 root_cause（medium/low 候选）：MartinGC94（CONTRIBUTOR）在正文里给出具体根因分析（ConsoleHost 每次新建 input loop 都注册 runspace 事件且从不注销，提议移到构造函数），但全串零评论、无人确认。按 #21226 提问者自诊 medium 已入库的先例可抽；按"无人验证的单人说法"也可不抽。
2. **#21366** — 存疑：mklement0 的 LocalAccounts 路由指引与已入库的 PS-21329-1/PS-21362-1 完全同款，但该 issue 带 Issue-Enhancement 标签，按规则 answer 类型禁抽；是否改以 known_limitation 抽取（"该功能无法在本仓库实现，因模块属外部"），请主审定夺。
3. **#21411** — 边界候选（可抽 low workaround，不强制）：zincarla 自报临时绕法（跑一次 `pwsh -nol -noni -nop -w hidden` 后约 5 天恢复正常，2–3 周内用过 3 次），但另一用户 zcla 明确回复测试无效，且作者本人称不知其所以然、无 maintainer 参与。
4. **#23854** — 疑似漏记 1 条 root_cause（medium 候选）：正文给出精确诊断（打包要求仓库位于文件系统根目录且名为 `PowerShell`，devcontainer 挂载在 `/workspaces/PowerShell`），串内零评论、无验证。与已入库的 PS-23950-1（正文内分析、零评论、medium）profile 相同，却零记录——抽取口径不一致。
5. **#23859** — 疑似漏记 1 条 root_cause（medium 候选）：正文给出精确诊断并附 dump/TTD 证据（JEA `-NoServiceRestart` 未级联，noRestart 在调用链中由 1 变 0），串内零评论、无验证。同上，与 PS-23950-1 profile 相同。
6. **#21606 — 数据缺口，非抽取遗漏**：带 Resolution-Answered 标签，提问者明确致谢 rhubarb-geek-nz 的解答并同意关闭，但 slice 里 total_comments=4、extracted=4，解答评论本身不在语料中（应为事后被删）。语料内无从得知解答内容，无法补录；如需补，需从 GitHub 另行取回该评论。同类情形另见 #21250、#21251（提问者致谢/引用的 rhubarb-geek-nz 留言在切片中不存在，疑似已删）。
7. 次要候选（不建议补，仅记录）：#21322 的 ICU 版本检测代码片段（小众诊断、同一 issue 已有 3 条记录）；#21338 的"换引号字符"绕法（琐碎、主线已覆盖）；#23197 的 rhubarb-geek-nz 重打包 .deb 绕法与 bbarry 的 GitHub Actions 钉版本绕法（与已录三条路线不同，但属同一 issue 的第四/第五条路线）；#23280 的 MartinGC94 volume-path 绕法（提问者未验证，至多 medium）；#21160 的 monochrome 配置脚本（个人环境调优、提问者明确表示不想要 workaround）。

## 系统性观察（供规则层修正，不只改单条）
1. **措辞强度漂移——最普遍**。多处把试探/论证写成定论：PS-21200-1（"argued against"→"rejected"）、PS-21221-1（"seems"→"identified"）、PS-21254-1（"can't confirm for sure"→"confirmed"）、PS-21293-1（"Seems like"→high）、PS-23968-1（"may be causing"→"because"）、PS-23868-1（"will submit"→"submitted"）。建议：抽取 prompt 加一条——结论性动词（rejected/confirmed/identified/submitted/because）必须与原文措辞强度一致；校验层加一条：confidence_reason 含 "Seems like / I guess / probably" 等试探词时自动提示复核。
2. **来源覆盖缺口——第二普遍**。20 条记录的 detail 或 confidence_reason 点名引用了某条评论，但该评论不在 sources 中（本批已补 25 条来源）。建议加一条机械检查：正文提及的作者名必须出现在 sources 中（除非明确注明"相关留言不在语料中"，如 PS-23896-1 的处理）。
3. **跨 issue 事实串味**。重复/关联 issue 之间抽取时容易串事实：PS-21314-1（#21315 的无法复现写进 #21314）、PS-21548-1/2（#23197 的 bookworm 包源与 7.4.6 修复写进 #21548）。建议：抽取与复核时对 duplicate/关联 issue 的记录做"事实只许出自本串"的专项检查；detail 里跨 issue 引用必须标明"另见 #xxx"。
4. **resolved 口径不统一**。PS-21267-1 凭 WG"相信正在修"标 resolved（已改）；PS-21319-1/PS-21367-1 凭 In-PR 标签+关闭标 resolved（保留）；root_cause 的 resolved 有两种含义（"产品已修复"vs"已解释并结案"，见 PS-21557-1/PS-21540-1）。建议规则层明确：resolved 须有线程内修复确认（PR 合并/报告者确认/maintainer 确认修复版本），In-PR 标签本身不等于已修复；或明确 In-PR + 关闭即可算 resolved。
5. **"first/second solution"类指代误读**。PS-21386-1/2 把 reporter 的 "I am going to use your first solution" 当作对 multipart 方案的采纳，实为列表第一项 -InFile。抽取时凡遇指代，必须回查被指代评论中各项的实际顺序。
6. **版本推断**。PS-23996-1 的"7.4.3"在串内无任何依据（已改）；PS-21347-1 的"starting in 7.4"同样无依据（已改）。§3.5 已有"不推断版本"规则，本次是个案违反，校验层宜对 summary/detail 中新出现的版本号做来源检查。
7. **代码无声改写**。PS-21369-2 把 mklement0 代码中的 `"@"` 换成报告者代码中的 `"-"`（已改）。代码/命令必须逐字保留原文。另 PS-21379-1 把 reporter 原文笔误 "Text-Exit" 静默修正为 "Test-Exit" 并补全引号（属明显笔误整理、不影响结论，未改动，提请主审注意）。
8. **点赞升级理由写法**。PS-21385-1 曾写"多个 reporter 确认有效"，实际串内无人明确确认，真实依据是单条评论 +1 = 6。点赞升级的理由应写清"哪条评论、多少 +1、为何算确认"，勿用"多人确认"一笔带过。
9. **已删评论导致 Resolution-Answered issue 零记录**。#21606、#21250、#21251 均因解答/被引评论事后被删，语料内无从补录。建议：零记录抽查时对带 Resolution-Answered 标签的 issue 额外标注"解答评论是否在语料中"，缺失的记入数据缺口清单而非视为抽取遗漏。
10. **正文自述作 high 依据**。PS-23827-2（正文自述绕法有效）、PS-24018-2（正文复现演示绕法有效）均以正文自述为 high 依据，与"提问者明确回复解决了"的跟帖确认在证据强度上不同；规则可考虑区分"正文自述"与"跟帖确认"，或维持现状。本次未改动。
11. **Enhancement 边界**。#21366 的路由指引与已入库的同款记录只差一个 Enhancement 标签；是否允许以 known_limitation 形式抽取此类"外部归属"结论，请主审定夺。

## 程序校验（汇总后重跑，全部通过）
- 321 条记录，record_id 唯一；每条 14 字段齐全；sources 全部非空；无 bot 来源。
- 全部 source URL 均指向对应 slice 内真实存在的评论或 issue 正文，author 与 author_association 与原文一致。
- 受保护字段未动：`record_id`、`issue_number`、`issue_url`、`labels`、`closed_at`（及 `issue_title`）均与 slice 一致。
- type/status/confidence 枚举值全部合法。
- 各批改后计数：batch_11 high 44/medium 9/low 2；batch_12 high 62/medium 12/low 0；batch_13 high 44/medium 9/low 1；batch_14 high 62/medium 7/low 6；batch_15 high 47/medium 16/low 0。合计 high 259 / medium 53 / low 9。

## 待主审后续处理
- 本次只改了 5 个 batch 文件；`data/knowledge_base.json` 尚未重新合并——请跑 `python3 scripts/merge_batches.py` 同步，之后如需可重跑正式评估与重建 MVP。
- 疑似漏记 5 条（#21242、#21366、#21411、#23854、#23859）与数据缺口 1 处（#21606）请主审定夺是否补录/另行取回评论。
- 系统性观察第 1–11 条请规则层定夺是否写入 DESIGN.md / 抽取 prompt / 校验清单。
