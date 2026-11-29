# Batch 22 复核报告（slice_22，83 条记录、50 个 issue）

- 复核人：第二遍核查员（batch_22）
- 日期：2026-11-27
- 待核查文件：`data/knowledge_full_batch_22.json`（已原位修正）
- 事实来源：`data/api_slices/slice_22.json`；点赞：`data/comment_reactions.json`
- 规则：DESIGN.md §3.5、§4.2–§4.6、附录 C；`data/author_weights.json`；`data/reactions_review.md`

## 计数

| 置信度 | 改前 | 改后 |
|---|---|---|
| high | 65 | 64 |
| medium | 8 | 9 |
| low | 10 | 10 |
| 合计 | 83 | 83 |

- 改动记录数：12 条（内容修正 6 条、置信度降级 1 条、来源修正 4 条、状态修正 1 条；其中 PS-25190-2 的标点修正计入内容修正）
- 未增删记录；未改 `record_id`、`issue_number`、`issue_url`、`labels`、`closed_at`。

## 改动清单

### 1. PS-25114-1（#25114，answer / by_design）——置信度 high → medium

- 改了什么：`confidence` high→medium；`confidence_reason` 重写。
- 为什么：原 high 的唯一依据是提问者 Rom265 的一句 "Ok, thank you. I didn't understand [int[]]$array=$null..."。但同一提问者随后又发了一条追问（`#issuecomment-2693030358`："it doesn't look like that even is an array..."），并未明确说问题解决了；全部 4 条来源均为 NONE 身份（rhubarb-geek-nz ×3、Rom265 ×1），无 maintainer/CONTRIBUTOR 确认；4 条来源评论的 +1 均为 0，无点赞支撑。DESIGN.md §3.5 的 high 依据"提问者明确回复'解决了'"在此不成立——致谢＋继续追问 ≠ 明确确认解决。
- 依据：`slice_22.json` #25114 评论 2692975711（致谢）、2693030358（后续追问）；`comment_reactions.json` 四条来源 +1 均为 0。

### 2. PS-25115-1（#25115，design_decision / not_planned）——内容修正

- 改了什么：detail 删除分句 "and a new system config.json would clobber the old one on fresh installs."。
- 为什么：全文检索 #25115 全部 10 条评论，无任何人提过 config.json 会在全新安装时覆盖旧文件；daxian-dbw 的原话（`#issuecomment-2704761956`）只说了 lazy loading、"Take effect right after the installation"、"Safer update and cleanup"，其余分句均有出处，唯独 clobber 句无来源，属编造。
- 依据：daxian-dbw `#issuecomment-2704761956` 全文；其余评论无 clobber 表述。

### 3. PS-25117-1（#25117，answer / by_design）——内容修正

- 改了什么：detail 删除句子 "For portability, normalize the data first (`$text -replace [System.Environment]::NewLine, \"`n\"`) or process it line by line."。
- 为什么：mklement0 的总结评论（`#issuecomment-2701922527`）全文只给出了 lookahead 模式 `(.*?)(?=\r?\n)`、`(?m)` 多行模式与 Set-Content `-NoNewLine`，从未提过用 `-replace` 归一化换行或逐行处理；该句为抽取时编造的建议。其余 detail 内容（`.` 匹配 `\r` 不匹配 `\n`、`[^\r\n]` 是字符集、独立 `\r` 的光标行为）均与原文一致，保留。
- 依据：mklement0 `#issuecomment-2701922527` 全文。

### 4. PS-25125-2（#25125，workaround / workaround_available，medium）——来源修正

- 改了什么：sources 首位补一条 issue 正文来源（Tushar-EXO，NONE，`https://github.com/PowerShell/PowerShell/issues/25125`）。
- 为什么：detail 引用的报错文本 "Error Acquiring Token: Unknown Status: Unexpected"、0xffffffff80070520 出自 issue 正文，yllekz（`#issuecomment-2718229432`）与 mcaulr09（`#issuecomment-2739032917`）的评论只确认了 3.7.0/3.7.1 坏、3.6.0 能用，未提及该报错文本；detail 的事实断言须有对应来源。置信度 medium 不变（仍无 maintainer 确认）。
- 依据：#25125 issue 正文 "Actual behavior" 段。

### 5. PS-25147-1（#25147，answer / resolved，high）——内容修正

- 改了什么：detail 末句 "and $folderBrowser.SelectedPath is a normal System.String." 改为 "and $folderBrowser.SelectedPath should be a normal System.String (rhubarb-geek-nz's diagnostic expectation)."。
- 为什么：rhubarb-geek-nz 的原话（`#issuecomment-2711336705`）是提问 "What type does PowerShell say that $folderBrowser.SelectedPath is? It should be `System.String`"，是推测而非实测结论；原句把它写成了既定事实。`for /f` 捕获输出、"UTF-8" 字样、WinForms 对照测试显示日文路径正确等其余内容均与正文及 HB2Y 的回复（`#issuecomment-2713020009`）一致，保留。
- 依据：rhubarb-geek-nz `#issuecomment-2711336705`；#25147 issue 正文 batch 脚本。

### 6. PS-25190-1（#25190，design_decision / not_planned，high）——来源修正

- 改了什么：sources 补两条 rhubarb-geek-nz 评论：`#issuecomment-2730422906`（ConsoleColor 由 .NET 定义）、`#issuecomment-2734294338`（Write-Host 每次调用只有一个前景/背景色）。
- 为什么：detail 末句 "Also, Write-Host itself only supports one foreground/background per invocation, and the color types (ConsoleColor vs PSReadLine option colors) are defined by .NET and PSReadLine, not by PowerShell." 的内容来自这两条 NONE 评论，原 sources 只有 SteveL-MSFT 的 WG 结论评论（`#issuecomment-3553927664`），覆盖不到该句。置信度 high 不变（WG 结论仍由 SteveL-MSFT 支撑）。
- 依据：上述两条评论原文。

### 7. PS-25190-2（#25190，workaround / workaround_available，high）——内容修正（标点）

- 改了什么：detail 中 "Reset with $PSStyle.Reset (`e[0m)" 改为 "Reset with $PSStyle.Reset (`` `e[0m ``)"（补闭合反引号）。
- 为什么：原句反引号不成对，渲染后含义不清；内容本身（SteveL-MSFT 示例中已含 `$($PSStyle.Reset)`）无误。

### 8. PS-25234-1（#25234，design_decision）——状态 not_planned → by_design

- 改了什么：`status` not_planned→by_design。
- 为什么：该 issue 的标签是 Resolution-No Activity，detail 自身也写明 "The issue was closed for inactivity, not rejected"——维护者 iSazonov 提出的"用 ArgumentCompleterAttribute / IArgumentCompleter 逐步迁移出 CompletionCompleters.cs"方向并未被否决，只是不活跃关闭；`not_planned`（不打算做）与之自相矛盾。枚举值中 `by_design`（作为现行设计方向的定论）是最贴切的。置信度 high 不变（iSazonov 为 COLLABORATOR）。
- 依据：#25234 标签与关闭原因；detail 末句。

### 9. PS-25261-1（#25261，workaround / workaround_available，high）——置信度理由修正

- 改了什么：`confidence_reason` 改写，删除"the reporter confirmed the related install script 'works!'"一句。
- 为什么：提问者 jman61 的 "thanks @kilasuit for the script above to get LTS - it works!"（`#issuecomment-2781038539`）确认的是 kilasuit 分享的 `-LTS` 脚本（PS-25261-3 的内容），不是本条的 `winget install --id Microsoft.PowerShell -v 7.4.7.0` 命令；原理由张冠李戴。high 本身仍成立（kilasuit 为 COLLABORATOR，且 winget `-v`、LTS 安装路径等事实均出自其评论 `#issuecomment-2777480354` 全文核对无误），只修正理由表述。
- 依据：jman61 `#issuecomment-2781038539`；kilasuit `#issuecomment-2777480354` 全文。

### 10. PS-25261-3（#25261，known_limitation / known_limitation，high）——内容修正

- 改了什么：detail 中 "A community fork/branch of the script with -LTS support was shared by kilasuit" 改为 "A branch of the script with -LTS support (kilasuit's update-install-powershell-script branch) was shared by kilasuit"。
- 为什么：kilasuit 分享的是他自己的分支（`kilasuit/PowerShell` 的 `update-install-powershell-script` 分支，示例为 `Invoke-RestMethod` 拉取该分支脚本后加 `-LTS`），并非第三方社区 fork；原表述不准确。其余内容（stop-gap 定位、与 dotnet-install.ps1 对齐无望因分属不同团队、提问者确认可用）均与原文一致。
- 依据：kilasuit `#issuecomment-2777480354` 全文。

### 11. PS-25261-4（#25261，workaround / workaround_available，high）——来源修正

- 改了什么：sources 补一条 jman61 评论（`#issuecomment-2781038539`）。
- 为什么：detail 中 `POWERSHELL_UPDATECHECK=LTS` 这一具体取值来自提问者 jman61 的回复（"I will try the suggestion for 'POWERSHELL_UPDATECHECK=LTS'..."），kilasuit 的评论只链接了 about_update_notifications 文档、未写出该变量名与 LTS 取值；原 sources 只有 kilasuit，覆盖不到该断言。置信度 high 不变（kilasuit 为 COLLABORATOR，方向由其给出）。
- 依据：jman61 `#issuecomment-2781038539`；kilasuit `#issuecomment-2777480354`。

### 12. PS-25293-2（#25293，answer / by_design，low）——内容修正

- 改了什么：detail 末句 "Quoting the string to include the space behaves the same way." 改为 "rhubarb-geek-nz asked whether quoting the string to include the space behaves the same way (posed as a question, not verified in-thread)."。
- 为什么：rhubarb-geek-nz 的原话（`#issuecomment-2790280364`）是反问 "If you quote the string to include the space does it behave the same?"，原句把它改写成了肯定结论，属把提问写成结论。置信度 low 不变。
- 依据：rhubarb-geek-nz `#issuecomment-2790280364`。

## 未改动的抽查结论（83 条逐条核对）

- **来源正确性**：程序核对全部 83 条记录的每条 source URL——均指向 slice_22 讨论串内真实存在的评论或 issue 正文，author 与 author_association 与原文一致，0 处错指；无 bot 来源（microsoft-github-policy-service[bot]、similar-issues-ai[bot] 均未作为来源）。
- **类型与状态**：除 PS-25234-1 外，type/status 均与原文相符。抽查要点：
  - workaround vs resolved 已区分（如 PS-25125-2/PS-25203-2 的绕法标 workaround_available 而非 resolved；PS-25167-1、PS-25187-1、PS-25299-1 有命名修复 PR 且经确认，标 resolved）；
  - PS-25203-1（ssh 挂起）status resolved 仅凭 Resolution-Fixed 标签、串内未命名修复 PR，confidence_reason 已如实说明，予以保留；
  - PS-25205-1（补全崩溃）status resolved 依据为 maintainer 的 revert 提议＋issue 关闭＋In-PR 标签，串内未命名 revert PR，予以保留但见下文"提请主审注意"；
  - 外部转办类 answer（PS-25125-1、PS-25128-1、PS-25239-1、PS-25297-1）status 统一为 known_limitation，批内一致，未改（规则层若要统一为 not_planned 可另议，见"系统性问题"）。
- **置信度**：除 PS-25114-1 外，high 均有据——maintainer（MEMBER/COLLABORATOR）确认、CONTRIBUTOR 确认（含 mklement0、SeeminglyScience、MartinGC94、GameMicrowave 等）、WG 总结留言、或提问者明确自认解决（PS-25193-1 "Figured it out"、PS-25208-1/2 "never mind - not a bug"、PS-25250-1 ".exe upgrade was successful"、PS-25298-2 明确确认步骤修好、PS-25131-1 "Now everything is as expected"）。medium/low 的理由与事实相符（如 PS-25199-2：SteveL-MSFT 明确说 WakeOnLan 模块"not a recommendation"，故只给 medium；PS-25252-2 等）。
- **点赞复核**：全批来源评论中仅 PS-25351-1 的一条来源 +1=5（jborean93 的 overload 分析，已是 high，无需升级）；其余 medium/low 记录无任何来源评论 +1≥3，故无 reactions 依据的升级。PS-25114-1 的 4 条来源 +1 均为 0（见改动 1）。
- **Enhancement 类型规则**：带 Issue-Enhancement 标签的 issue（#25115、#25170、#25190、#25199、#25234、#25252、#25255、#25261、#25291、#25349）记录类型均为 design_decision / known_limitation / workaround，0 违规。
- **同 issue 多 high 记录矛盾检查**：18 个 issue 含 ≥2 条 high 记录，逐一核对结论无矛盾。两处表面张力已在记录内妥善处理：#25130-2 明确写出 mndxt007（称 signtool 也不支持 HTTPS）与 maintainer jborean93（SignerSignEx API 支持 RFC 3161）之争并按"maintainer 说了算"取后者；#25351-1 采用 jborean93 对 iSazonov"按元数据顺序取首个合适方法"说法的纠正（ConversionRank 排序），未同时保留两版根因。
- **逐条核对的其余结论**：PS-25128-1/2/3、PS-25130-1/2/3、PS-25146-1/2、PS-25147-2、PS-25148-1（跨 issue 引用 #4543 中 lzybkr 原话，系逐字转引，保留 high）、PS-25150-1、PS-25162-1、PS-25167-1、PS-25170-1、PS-25187-1/2、PS-25190-3、PS-25194-1/2、PS-25199-1/2、PS-25200-1/2/3、PS-25202-1/2、PS-25203-1/2/3、PS-25208-1/2、PS-25239-1、PS-25250-1/2、PS-25252-1/2、PS-25259-1/2/3/4、PS-25262-1/2/3、PS-25263-1/2/3、PS-25264-1/2、PS-25276-1/2、PS-25287-1、PS-25291-1、PS-25293-1、PS-25297-1/2、PS-25298-1/2/3、PS-25299-1、PS-25300-1/2、PS-25349-1、PS-25351-1/2/3——命令、代码、版本号（如 7.6.0-preview.3/5、7.4.7/7.4.10、3.6.0/3.7.1）均与原文逐字核对无误（其中 PS-25261-1/2/3/4、PS-25262-1/3、PS-25263-1/3、PS-25115-1、PS-25117-1 等长评论均读了全文而非截断版）。

## 零记录 issue 抽查（7 个，全部合理，无漏录）

| issue | 结论 |
|---|---|
| #25136 Extra code in ScriptAnalysis.cs | 合理。iSazonov 贴了一个代码行指针，无讨论、无结论，仅 bot 反馈评论。无可抽知识。 |
| #25155 zcxc | 合理。正文仅 "zcxc" 及一条无意义链接，垃圾内容。 |
| #25183 String Error: Unterminated String | 合理。仅 rhubarb-geek-nz 一条未验证猜测（PS 5.1、疑似缺引号），无脚本、无确认。注意：该 issue 标签含 Resolution-Answered，系 bot 以 answered 关闭，标签不等于真有答案。 |
| #25249 Leftover progress output from Remove-Item | 合理。仅 kilasuit 一句 "dupe of #23875"，知识在 #23875，不应在本 issue 重复建记录。 |
| #25253 check in/out qualifier | 合理。正文仅一个文件路径指针，无问题陈述、无讨论。 |
| #25254 Move this class to src/cimSupport/other directory | 合理。同上，仅文件指针。 |
| #25255 xvv | 合理。正文 "fgdfsg / xcvcxcxvcxvc" 垃圾内容。 |

## 疑似漏掉的知识清单（未自行补录，供主审定夺）

1. **#25259-3 的补充**：flawrist 在 2025-06-15 称"there is a way to run the latest Pwsh on Windows 7"，贴出 7.5.1 在 Win7 上的 `$PSVersionTable`（引自 #19816 的评论）。PS-25259-3 现写"7.2.24 是 Win7 上最新/最后版本"，与该非官方绕法存在张力。价值低（单人 NONE 用户、跨 issue 引用、属不受支持的 hack），是否补一条 low 记录或在 PS-25259-3 加一句 caveat，请主审决定。
2. **#25199 的后续引用**：miguel639 在 issue 关闭后（2025-06-10）只留了一句 "#25546"，无实质内容，不构成知识，列出仅为说明已看过。
3. 其余 5 个零记录 issue 与所有有记录 issue 均无明显遗漏（长串如 #25351 的 WG 标签元讨论、#25262 引用的 #10996/#20921/#15555 均属相关链接而非本串结论，不建记录）。

## 提请主审注意（未改动、需判断）

1. **PS-25130-3 的内在张力**：detail 末句引 SydneyhSmith（CONTRIBUTOR）"We rely on the same api as signtool.exe"，而 jborean93 在同串明确说 signtool 用的是不同的 SignerSignEx API。记录忠实引用了各自来源，未作调和；若认为 SydneyhSmith 的说法与 maintainer 的说法冲突，应由主审决定是否在 PS-25130-3 加注。
2. **PS-25205-1 的 resolved 依据较弱**：串内只有 iSazonov 提议 revert #19830/#21143 的改动，未命名 revert PR；status resolved 依赖 issue 关闭＋In-PR 标签。已保留，未降级。
3. **PS-25297-2 的 status**：HKCU/HKLM 键位置与"须重启 Explorer"属文档事实，现有 status by_design 略显勉强（枚举中无更贴切值），已保留。

## 系统性问题（供规则层修正，不只改单条）

1. **"提问者明确回复'解决了'"被放得过宽**：本次 PS-25114-1 把提问者一句致谢（且随后继续追问）当作 high 依据。建议规则层明确：致谢、"明白了"、"我会注意"不等于确认解决；high 须有明确的 "fixed / solved / works / as expected" 类表述，或提问者明确采纳了解法并报告结果。同批 PS-25293-1 的处理（提问者仅致谢 → medium）与此标准一致，可作对照。
2. **detail 混入来源未覆盖的断言**：本批 3 起（PS-25125-2 的报错文本来自正文、PS-25261-4 的 LTS 取值来自提问者评论、PS-25190-1 的末句来自另一条 NONE 评论），均为"结论正确但 sources 没列全"。建议抽取规则加一条：detail 每个事实断言都须能在所列 sources 中找到出处；正文内容须把 issue 本身列为来源。
3. **跨 issue 引用与同串纠正**：PS-25148-1（转引 #4543 的 maintainer 原话）与 #25351（jborean93 在同串纠正 iSazonov 的说法）本次处理正确；建议规则层明文：跨 issue 转引须注明"转引自 #XXXX"（本批已做到），同串内后出现的 maintainer 纠正优先于先前的 maintainer 说法。

## 程序自查结果

- record_id 唯一：通过（83 条）
- 14 字段齐全：通过（0 条字段缺失/多余）
- sources 非空：通过（0 条空来源）
- 无 bot 来源：通过（0 条）
- Enhancement 类型规则：通过（0 违规）
- JSON 格式有效，记录总数仍为 83 条
