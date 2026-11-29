# batch_26 第二遍复核报告

- 复核范围：`data/knowledge_full_batch_26.json` 49 条记录，对照唯一事实来源 `data/api_slices/slice_26.json`（50 个 issue）逐条核对；另抽查 17 个零记录 issue 的全部讨论串。
- 复核日期：2026-11-27；复核人：第二遍核查员（batch_26）。
- 程序校验：已跑任务所给校验脚本，`OK 49 records`（record_id 唯一、14 字段齐全、sources 非空、无 bot 来源、全部 source URL 在 slice 内存在且 author/association 一致）。
- 点赞核对：查 `data/comment_reactions.json`，4 条 medium/low 记录的来源评论 +1 均为 0–1，无一条达到 +1 ≥ 5 的升级门槛；全部 high 记录来源均无 -1 争议。无因点赞升降的改动。

## 改动前后计数

| 置信度 | 改动前 | 改动后 |
|---|---|---|
| high | 45 | 43 |
| medium | 3 | 5 |
| low | 1 | 1 |
| 合计 | 49 | 49 |

status 计数变化仅一处：resolved 9 → 8，workaround_available 9 → 10（PS-25970-1）。记录数不变（49 条，不增删）。

## 改动清单（共 24 条记录有改动）

### A. 置信度降级（2 条，high → medium）

1. **PS-26078-2**（#26078，workaround）high → medium。理由：绕法由 iRon7（NONE）给出，提问者 StartAutomating 只说 "I think defining it in a class is a *mostly* acceptable workaround"——这是带保留的接受，不是规则 (e) 要求的明确 "解决了/works/solved" 表述；且无 maintainer 或 CONTRIBUTOR 确认该绕法。`confidence_reason` 已改写说明此点。内容本身无误（代码与原文一致）。
2. **PS-26137-1**（#26137，root_cause）high → medium。理由：根因 "NetShareEnum 后未调 NetApiBufferFree" 仅由提问者本人 xtqqczze（CONTRIBUTOR）在 issue 正文一句话断言；全串除 bot 外无任何其他评论，无人确认、无修复记录。CONTRIBUTOR 自述结论不等于规则 (c) 的"确认"（确认须是对他人结论的佐证）；单人单次未经验证的说法按规则应为 medium（因断言者是可信 contributor 且为精确的代码级陈述，未降至 low）。`confidence_reason` 已改写。

### B. 状态修正（1 条）

3. **PS-25970-1**（#25970，answer）status resolved → workaround_available。理由：提问者按 mklement0 的引号修正后仍在报错（2025-09-05 评论："still getting error"，400 "unexpected end of JSON input" 及 curl URL 错误），之后无任何确认解决的回复；问题本身（curl 命令失败）在串内并未修复。引号规则本身是对的，置信度保持 high。另补来源：mklement0 关于"第一个 `\"` 前至少留一空格"的第二条评论（#issuecomment-3259263988）。

### C. 内容修正（3 条）

4. **PS-25958-2**（#25958，answer）：detail 原写 "List them with `[powershell].Assembly.GetType(...)::get.GetEnumerator()`"——该截断命令返回全部 type accelerator，并非记录所指的"名称与底层类型不同的那一批"。已按 mklement0 原文补全完整管道（含 `Sort-Object Key` 与两条 `where` 过滤）。
5. **PS-26068-1**（#26068，root_cause）：summary 原称 BOM-less UTF-8 导致失败 "because Windows PowerShell 5.1 misinterprets it as ANSI"，mklement0 原文是 "the most likely explanation"，属推测写成结论。已改为 "most likely because …"。
6. **PS-26072-1**（#26072，answer）：detail 原称 "The cause was stale localized help content"，串内无人这样说，只是提问者一句 "Solved by `Update-Help -UICulture en-US`, closing."。已改为"提问者用该命令自行解决并关闭，指向本地帮助内容过期而非代码 bug"，去掉无来源的因果断言。

### D. 来源补全（19 条记录，共补 27 条 source；另 PS-25970-1 在 B 节补 1 条；无一处原有来源被发现错误）

本批原有来源的 URL/author/association 经程序校验全部正确，无 bot 来源、无编造 URL。补的是 detail/summary 中已写、但未被所引来源覆盖的断言对应的真实评论/正文出处：

| 记录 | 补的来源 | 覆盖的断言 |
|---|---|---|
| PS-25872-1 | SeeminglyScience #issuecomment-3229271351；mklement0 #issuecomment-3234568949；mklement0 #issuecomment-3236646682 | ".NET 改动致 StackOverflowException 不可捕获（dotnet/runtime#4113）"；"return 至少 11,000 层 vs exit 400 层即溢出"；"Write-Host 一行仅 Windows 有效，macOS/Linux 仍崩" |
| PS-25872-2 | mklement0 #issuecomment-3234568949 | 同上 11,000 / 400 深度数据 |
| PS-25883-1 | daxian-dbw（MEMBER）#issuecomment-3215831254 | "历史文件无 Restart-Computer 则建议非 History predictor；按 F2 看来源" |
| PS-25954-3 | mklement0 #issuecomment-3253187633 | "`gi 'dir1``[?``]'` 受同一双重转义 bug 影响" |
| PS-25958-1 | jaberenberg #issuecomment-3247509548 | 提问者 "my perceived bug was resolved" 的确认引文 |
| PS-25996-1 | 237dmitry #issuecomment-3260501104 | "字符串 "0xFFFFFFFF" 强转亦可" 的括号说明 |
| PS-26009-1 | issue 正文（ElvenSpellmaker，NONE） | "7.3 起保序（PR #17405）" 出自正文而非所引评论 |
| PS-26010-1 | GaetanRabier #issuecomment-3301907524；issue 正文 | "Enable_MU 已确认开启、非原因"；Windows Update trace 细节 |
| PS-26026-1 | jaberenberg #issuecomment-3272867877 | 提问者"满意解决"的确认 |
| PS-26049-1 | mklement0 #issuecomment-3290004508；kilasuit #issuecomment-3315042310 | "#25467 曾要求自动化"；"手动更新、无自动化" |
| PS-26053-1 | issue 正文（liu-wanshun，NONE） | "msixbundle 太大、只需单架构" 的请求背景 |
| PS-26061-1 | p-linnane #issuecomment-3325019187；xtqqczze #issuecomment-3304132543 | "Homebrew 2026-09-01 停用未过 Gatekeeper 的 cask、移除 --no-quarantine"；"公证问题由 #10874 跟踪" |
| PS-26068-1 | kasini3000 #issuecomment-3312569049；237dmitry #issuecomment-3312956334 | "另两位用户在 PS 7 下无法复现" |
| PS-26077-1 | issue 正文（StartAutomating，NONE） | 减法提案的示例语义 |
| PS-26078-1 | issue 正文（StartAutomating，NONE） | ScriptMethod 'operator +' 提案原文 |
| PS-26102-1 | issue 正文（jaberenberg，NONE） | 解析去空白/格式化加缩进的根因解释（转述自 sdwheeler 在 PowerShell-Docs 的说明） |
| PS-26156-1 | mklement0 #issuecomment-3379023271；xtqqczze #issuecomment-3379551443 | detail 中 about_Environment_Variables / about_Update_Notifications 的 "See also" |
| PS-26176-1 | TravisEz13 #issuecomment-3403200918 | "PR #26066 的 10 分钟超时代码；PS 7 侧改动非修复必需" |
| PS-26176-2 | JohnnyDoesStuff #issuecomment-3400777041；#issuecomment-3404817541 | "提问者先指向 commit 42e86f6c 的 10 分钟超时"；"提问者明确表示问题未解决/无法 reopen" |

## 未改动的抽查结论（25 条记录）

逐条核对原文后，以下记录的 type/status/summary/detail/confidence/sources 均无问题，不做改动：

- PS-25878-1（low，iRon7 NONE 单人路由，提问者仅 "Understood"，无 maintainer 确认——low 正确；status known_limitation 可接受）。
- PS-25883-2（jborean93 maintainer 绕法 + 提问者 "That worked!"，high 正确）。
- PS-25884-1（Enhancement 只抽 known_limitation，合规；7.7-preview.1 已上 PMC、7.6 计划中，与 theJasonHelmick 原文一致）。
- PS-25907-1/-2（SteveL-MSFT 代码定位 + WG 决议，high 正确；两条结论不矛盾）。
- PS-25909-1（Interactive WG 希望推进，与原文一致；见下"判断说明"）。
- PS-25916-1、PS-25917-1（路由/范围裁定，来源与原文一致）。
- PS-25929-1/-2（jhoneill "looks like… I think / Should fix it" 带保留，提问者只致谢未确认修复——medium 正确；+1 为 0，无升级依据）。
- PS-25954-1/-2（powercode 转述 Engine WG 决议；mklement0 + jborean93 的解释，high 正确；-2 的 by-design 与 -3 的 bug 描述针对不同现象，不矛盾）。
- PS-25961-1（SeeminglyScience CONTRIBUTOR 建议，high 符合 contributor 规则）。
- PS-25984-1/-2/-3（Controlled Folder Access 根因由提问者发现、mklement0 总结，high 正确；-3 的 mkdir  wrapper 说明与原文一致）。
- PS-25985-1（mklement0 路由至第三方仓库，high 正确）。
- PS-26004-1（Half 大写 + cast 转换，提问者 "Difficulties resolved"，high 正确；"Int128/UInt128 未直接涉及"的备注与原文一致）。
- PS-26026-2（提问者自报解决 + mklement0 的 conhost 替代方案，high 正确）。
- PS-26049-2（kilasuit "not that I know of atm"，high 正确）。
- PS-26053-1（SeeminglyScience CONTRIBUTOR 决议，high 符合 contributor 规则）。
- PS-26061-2/-3（xattr 绕法含 maintainer 的不推荐声明已保留；cask 删除与社区 formula 替代与 xtqqczze/sdwheeler 原文一致，high 正确）。
- PS-26068-2（BOM 修复经提问者明确确认，high 正确）。
- PS-26077-1（SeeminglyScience 转述 Engine WG 决议，high 正确）。
- PS-26115-1（sdwheeler 的 by-design 裁定，high 正确）。
- PS-26139-1（iSazonov "It is BOM" + 提问者确认影响，high 正确）。
- PS-26176-2 的 medium 维持不变：KB 证据来自单人（chris89-glitch，NONE），maintainer 解释遭提问者质疑，medium 正确。

同一 issue 内两条 high 记录结论矛盾：未发现。唯一值得注意的张力在 #26176：PS-26176-1（high，TravisEz13："guest 用 Windows PowerShell，请确保 guest 打全补丁"）与 PS-26176-2（medium，九月 KB 致 abort、卸 KB 即好）方向相反——"打补丁" vs "九月补丁是祸首"。因 -2 仅为 medium 且 detail 已注明"提问者质疑、未确认的线索"，不构成 high-high 矛盾，保留现状并在此标注，请主审知悉。

## 判断说明（未改动、但主审可能复核的边界判断）

- **PS-25909-1 status = not_planned**：Interactive WG 原文是 "would like to see this work move forward"，即认可方向、但无实施；issue 后因无活动关闭。枚举里无"已认可未排期"状态，not_planned 是最不坏的选择（表示无实施计划），detail 已写明 WG 希望推进，未改动。
- **PS-26072-1 high**：唯一来源是提问者本人（NONE）自报 "Solved by Update-Help -UICulture en-US, closing."。按规则 (e) 提问者明确回复"解决了"可升 high，保留 high，仅修正了无来源的因果断言（见 C.6）。
- **PS-25884-1 / PS-25909-1 / PS-26053-1 的 type**：三者均为 Issue-Enhancement，仅抽 design_decision / known_limitation / workaround，合规。

## 零记录 issue 抽查（17 个，逐个读过讨论串）

| issue | 结论 | 说明 |
|---|---|---|
| 25874 | 合理 | 投稿者自述已另开 #25877 替代本 issue（duplicate），讨论串无可抽知识。 |
| 25911 | 合理 | kilasuit 自关为 #25777 的重复；工作内容在另一 issue，无结论。 |
| 25931 | 合理 | CI 迁移 windows-2019 的纯任务帖，仅两条历史背景引用，无结论/绕法。 |
| 25967 | 合理（边界） | 237dmitry（NONE）一句 "Windows Terminal 有自己的 GitHub 页" 的路由，无人确认、提问者不服；与 PS-25878-1（low）同类模式，但此处连实质路由说明都没有，零记录可接受。 |
| 26007 | 合理 | Release checklist 模板帖，仅 bot 评论，无知识。 |
| 26019 | 合理 | 正文仅 "roblox" 一词的空增强请求，仅 bot 评论。 |
| 26023 | 合理 | maintainer 判为 PowerShellGallery #328 的重复；过期证书知识在另一仓库。 |
| 26031 | 合理 | 正文仅一张截图（俄文提问），237dmitry（NONE）一句 "去 releases 页下载安装"，无确认、无实质知识。 |
| 26044 | 合理 | Release checklist 模板帖，仅 bot 评论。 |
| 26065 | 合理 | daxian-dbw 以"原 issue #25480 已重开"关闭为重复；澄清内容在 #25480，不在本串。 |
| 26070 | 合理 | 正文仅 "app / chmod +x create_veremos_zip.sh"，无意义请求，仅 bot 评论。 |
| 26071 | **疑似漏记（见下）** | mklement0（CONTRIBUTOR）指向 about_Comment_Based_Help 并让提问者去 PowerShell-Docs 提文档反馈；提问者已转投 PowerShell-Docs #12374 后自关。 |
| 26099 | 合理 | 正文为空的重复帖，mklement0 请作者删除（重复对象 #26100）。 |
| 26100 | 合理 | 有实质内容的增强请求（REMARKS 加 -Parameter 提示），但 6 个月零讨论、无 maintainer 表态、无结论，按 Enhancement 规则应跳过。 |
| 26113 | **疑似漏记（见下）** | 见下。 |
| 26143 | 合理 | Release checklist 模板帖，仅 bot 评论。 |
| 26162 | 合理（边界） | jhoneill（NONE）指 Chocolatey TabExpansion 是第三方插件；提问者追问"该去哪问"，路由未被接受、无确认。零记录可接受，但与 PS-25878-1（low）模式相近，主审可酌情是否补一条 low 记录。 |

零记录抽查：17 个，0 个明确错误，2 个疑似漏记（均未自行补录）。

## 疑似漏掉的知识清单（未补录，供主审定夺）

1. **#26071**：可抽一条 answer（low/medium）——"撰写 comment-based help 请看 about_Comment_Based_Help；文档改进反馈请去 MicrosoftDocs/PowerShell-Docs"，来源 mklement0 #issuecomment-3316295046（CONTRIBUTOR）。价值低（纯文档指针），且与 #26068 的 BOM 知识有重叠语境；是否收录请主审决定。
2. **#26113**：可抽一条 answer/root_cause——"`github-action-markdown-link-check` 已于 2025-04 弃用，改用 tcort 的 fork；已在 commit 0e90b57e 移除"，来源 issue 正文（xtqqczze，CONTRIBUTOR）+ 其评论 #issuecomment-3408910281。属仓库 CI 工具元知识，价值有限；是否收录请主审决定。
3. **#26162**（边界）：可抽一条 low answer——"Operational 日志的 TabExpansion 警告来自 Chocolatey 的第三方 TabExpansion 脚本，非本仓库维护"，来源 jhoneill #issuecomment-3388611909（NONE，未被接受）。与 PS-25878-1 的 low 路由记录模式相同；若补则置 low。

## 系统性问题（供主审注意）

- **本批最普遍的抽取缺陷是"引用覆盖不全"**：21/49 条记录的 detail/summary 含有未被所引来源覆盖的断言（多为正文内容、同一作者的另一条评论、或另一位评论者的补充句）。单条看都不严重，但模式集中——抽取时似乎只引了"核心"一条评论，把支撑细节的出处漏了。本批已逐条补齐；建议后续批次在抽取提示中强调"每句事实断言都要有来源覆盖"，或在合并前跑一次"断言—来源"覆盖检查。
- **high 占比偏高**：改动前 45/49 为 high。经核对，多数 high 有据（本批 mklement0/SeeminglyScience 等 CONTRIBUTOR 参与度极高，contributor 确认规则本身就把大量记录推上 high）；真正站不住的只有 2 条（已降级）。这不是系统性误判，而是本批讨论串的作者结构所致。
- **无 bot 来源、无编造 URL、无 type 错误**：本批未发现类型误判；status 仅 1 处修正。
