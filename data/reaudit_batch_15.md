# batch_15 作者权重规则复核报告（2026-11-27）

## 范围与方法
- 对象：`data/knowledge_full_batch_15.json`，63 条记录（原 high 29 / medium 34 / low 0）。
- 标准：与 batch_01–11 复核完全相同。升级条件：记录结论得到以下任一确认——(a) maintainer 确认（MEMBER/COLLABORATOR/OWNER 的 25 个账号；Committee 成员 lzybkr、joeyaiello 即使显示 CONTRIBUTOR 也算 maintainer）；(b) sdwheeler 的确认；(c) 任意非 bot CONTRIBUTOR 的确认；(d) 提问者本人明确回复"解决了/确认有效"。
- 判定细则：只有当留言确实确认了记录结论时才升级。仅仅参与讨论、提问、贴出方案但无人验证、推荐自家模块无独立验证、持反对意见、捆绑已确认+未确认两部分内容的，一律不升级。**附加执行规则：升级依据必须已在记录的 sources 中**——复核中发现有确认留言在讨论串里但不在 sources 中时，不擅自改 sources（本次任务不改 sources），该记录保持 medium 并在此报告中标出，交主审定夺。
- 数据源：`data/api_slices/slice_15.json`，34 条 medium 记录的原文讨论串已逐条读过。点赞（reactions）规则不在本次范围内。
- 操作：仅改 confidence 与 confidence_reason（原理由后追加复核依据）；不增删记录，不改 summary/detail/type/status/sources；无降级。

## 结果
- **升级 17 条 medium → high；未升级 17 条；降级 0 条。**
- 最终计数：**high 46 / medium 17 / low 0**，共 63 条。
- 校准依据：复核前先核对了 batch_01–11 复核后的状态——mklement0/SeeminglyScience 等 CONTRIBUTOR 的明确、有实质支撑的陈述（精确机制、代码引用、演示、复现验证）已被升为 high（如 PS-13376-1/2/3、PS-14553-1、PS-11999-2）；而措辞试探（"seems to"、"I believe"）、仅贴方案无人验证、议题正文内无讨论的分析未升级（如 PS-8224-1、PS-8606-2、PS-14264-2、PS-18659-1）。本次按同一尺度执行。

## 升级 17 条

| 记录 | issue | 确认者 | 确认内容摘要 | 来源链接 |
|---|---|---|---|---|
| PS-23826-1 | #23826 | mklement0 (CONTRIBUTOR) | 明确阐述不变文化用于字面量/转换/插值、当前文化用于显示的规则，含精确机制与文档引用 | https://github.com/PowerShell/PowerShell/issues/23826#issuecomment-2123501425；https://github.com/PowerShell/PowerShell/issues/23826#issuecomment-2179515696 |
| PS-23826-2 | #23826 | mklement0 (CONTRIBUTOR) | 明确指出二进制 cmdlet 参数绑定用当前文化、为向后兼容不修复，并引 #3348 | https://github.com/PowerShell/PowerShell/issues/23826#issuecomment-2179515696 |
| PS-23909-1 | #23909 | mklement0 (CONTRIBUTOR) | 明确诊断无限递归，并指出 PowerShell 不支持构造器链 | https://github.com/PowerShell/PowerShell/issues/23909#issuecomment-2158105444 |
| PS-23927-1 | #23927 | SeeminglyScience (CONTRIBUTOR) | 明确给出三种可用写法（"Any of these will work"） | https://github.com/PowerShell/PowerShell/issues/23927#issuecomment-2161571557 |
| PS-23944-1 | #23944 | bosesubham2011 (CONTRIBUTOR) | 明确确认"it is certain that there is no support for Microsoft Azure Linux"，并据此开了修复 PR #23955 | https://github.com/PowerShell/PowerShell/issues/23944#issuecomment-2168003196；https://github.com/PowerShell/PowerShell/issues/23944#issuecomment-2168065057 |
| PS-23949-1 | #23949 | mklement0 (CONTRIBUTOR) + 提问者 artemiux | mklement0 明确引用 #16350 的 by-design 声明；提问者确认该限制现已写入文档 | https://github.com/PowerShell/PowerShell/issues/23949#issuecomment-2165268941；https://github.com/PowerShell/PowerShell/issues/23949#issuecomment-2178527526 |
| PS-23961-1 | #23961 | SeeminglyScience (CONTRIBUTOR) + 提问者 SetTrend | SeeminglyScience 明确给出 lazy-property 模式并推荐 BeginProcessing + bound-params 检查；提问者接受答案并自行关闭 issue | https://github.com/PowerShell/PowerShell/issues/23961#issuecomment-2176526486；https://github.com/PowerShell/PowerShell/issues/23961#issuecomment-2180766292 |
| PS-23965-1 | #23965 | dwtaber (CONTRIBUTOR) | 跨终端复现并列表记录溢出的转义序列，定位到"Return Terminal ID"控制字符机制 | https://github.com/PowerShell/PowerShell/issues/23965#issuecomment-2179709182；https://github.com/PowerShell/PowerShell/issues/23965#issuecomment-2179747123 |
| PS-23969-1 | #23969 | 提问者 riverar + 用户 zrivkis | 提问者明确报告自行解决（删掉混装的 x64/ARM64、重装 ARM64）；第二位用户确认同一方法对他也有效 | https://github.com/PowerShell/PowerShell/issues/23969#issuecomment-2179288197；https://github.com/PowerShell/PowerShell/issues/23969#issuecomment-3302957954 |
| PS-23978-2 | #23978 | mklement0 (CONTRIBUTOR) + MartinGC94 (CONTRIBUTOR) | mklement0 明确给出路由指引并引用出处；MartinGC94 同意该 issue 本不属于本仓库 | https://github.com/PowerShell/PowerShell/issues/23978#issuecomment-2181520501 |
| PS-23979-2 | #23979 | 提问者 JamesSkemp | 提问者明确确认绕法有效（"I'm not experiencing PowerShell randomly crashing in Terminal"），并称之为自己的 workaround | https://github.com/PowerShell/PowerShell/issues/23979#issuecomment-2206937885 |
| PS-23993-2 | #23993 | kborowinski (CONTRIBUTOR，提问者) | 在正文与跟帖中精确描述 7.5.0 收紧 `using namespace` 校验的失效模式，并做 7.4.3/7.5.0-preview.3 对照 | https://github.com/PowerShell/PowerShell/issues/23993 |
| PS-23998-1 | #23998 | 提问者 khoda81 + MartinGC94 (CONTRIBUTOR) | MartinGC94 指出 WinGet 预测模块；提问者确认正是 $profile 里 PowerToys 的 Command Not Found 语句，并据此关闭 issue | https://github.com/PowerShell/PowerShell/issues/23998#issuecomment-2198340840；https://github.com/PowerShell/PowerShell/issues/23998#issuecomment-2198493838 |
| PS-24018-1 | #24018 | mklement0 (CONTRIBUTOR) + 提问者 MatejKafka (CONTRIBUTOR) | mklement0 明确引用 #17199 的 by-design 声明；提问者确认"You’re right" | https://github.com/PowerShell/PowerShell/issues/24018#issuecomment-2211843594；https://github.com/PowerShell/PowerShell/issues/24018#issuecomment-2212065384 |
| PS-24018-2 | #24018 | MatejKafka (CONTRIBUTOR，提问者) | 在正文本身的复现中演示绕法有效（`"{0:b}" -f [int]$n` 得 10000，对照组得 0x10） | https://github.com/PowerShell/PowerShell/issues/24018 |
| PS-24021-1 | #24021 | 提问者 diogo-rossi | 提问者明确确认诊断（"Yesss, that was the problem."） | https://github.com/PowerShell/PowerShell/issues/24021#issuecomment-2214391347 |
| PS-24023-1 | #24023 | mklement0 (CONTRIBUTOR) | 明确、详细的解释（自动枚举、表达式与管道的区别、.Count 检查、逗号运算符），提问者致谢并确认其重要性 | https://github.com/PowerShell/PowerShell/issues/24023#issuecomment-2215504774；https://github.com/PowerShell/PowerShell/issues/24023#issuecomment-2216302721 |

## 刻意未升级 17 条

| 记录 | issue | 未升级理由 |
|---|---|---|
| PS-23839-2 | #23839 | 绕法仅由提问者（NONE）在正文里自行演示，无高权重验证；串内唯一其他留言是 WG 对设计记录的决定，与绕法无关。 |
| PS-23877-1 | #23877 | MartinGC94 (CONTRIBUTOR) 的建议是试探性的（"It looks to be"、"Try... If that works"）；提问者只说了谢谢，未确认有效；maintainer theJasonHelmick 的关闭留言（"it seems this is resolved"）是通用措辞，未确认诊断。 |
| PS-23896-1 | #23896 | 捆绑：提问者确认断点可用是走 rhubarb-geek-nz（NONE）的 xunit 例子（且相关留言不在语料中），而 MartinGC94 的 consolehost 建议无人确认。 |
| PS-23899-2 | #23899 | **来源缺口，见下节。**串内确有 SeeminglyScience 的确认留言（2161231102，"I totally agree that it's still what I would recommend"），但它不在记录的 sources 中；本次不改 sources，故保持 medium。 |
| PS-23908-1 | #23908 | 唯一来源是 rhubarb-geek-nz（NONE）引用官方文档；无 maintainer/contributor/提问者确认。 |
| PS-23909-2 | #23909 | mklement0 贴出方案后无人验证；提问者只追问后续用法，未确认解决；mklement0 随后建议避免此类解法。贴出方案但无人验证。 |
| PS-23925-1 | #23925 | 来源全为 NONE，无高权重确认。 |
| PS-23925-2 | #23925 | 单一 NONE 用户 2026 年的报告，无高权重验证。 |
| PS-23949-2 | #23949 | 提问者自写的模拟代码，无他人验证。 |
| PS-23950-1 | #23950 | 议题正文内分析，串内零评论、无任何验证（同 PS-18659-1 低置信度先例的情形；本条原为 medium，维持）。 |
| PS-23950-2 | #23950 | 同上：正文内陈述，串内零评论、无独立验证。 |
| PS-23964-2 | #23964 | 提问者确认的是 WSL 内运行同一命令有效，而非记录中的 tail -f 替代方案；建议者 rhubarb-geek-nz 为 NONE。确认对象不是记录结论。 |
| PS-23968-2 | #23968 | 核心绕法（chmod +x pwsh）仅由 NONE 报告者确认；CONTRIBUTOR 留言（dkaszews）只确认 *.dll 附加部分；记录本身将 .dll 部分记为有争议。捆绑。 |
| PS-23975-2 | #23975 | 仅 NONE 提问者报告的 pin 到 7.4.2 绕法，无高权重验证（maintainer 修的是哈希文件本身，那是 PS-23975-1，已为 high）。 |
| PS-23996-1 | #23996 | maintainer SteveL-MSFT 的留言（"This seems like a bug particularly if it doesn't repro in WinPS5.1"）是试探性、有条件的分类，未确认删除行为本身；删除行为仅由 NONE 用户（237dmitry、shishini）复现；无修复确认。 |
| PS-24005-1 | #24005 | 来源全为 NONE（提问者一人）；调查虽细致（含阴性 C++ 对照试验），但无高权重确认。 |
| PS-24005-2 | #24005 | 同上：仅提问者验证的绕法，无高权重确认。 |

## 专项说明：两条带 maintainer 来源却仍为 medium 的记录
- **PS-23944-1（已升级）**：maintainer daxian-dbw 的留言只是询问创建 Azure VM 的复现步骤并指出该镜像为内部发行版，**并未确认**安装脚本的根因。升级的依据不是他，而是 bosesubham2011 (CONTRIBUTOR) 的明确确认（"it is certain that there is no support for Microsoft Azure Linux"）及据此开的 PR #23955。这一点已写进 confidence_reason。
- **PS-23996-1（未升级）**：maintainer SteveL-MSFT 的留言是试探性分类（"seems like a bug"），未确认记录结论（7.4.3 静默删除空文件夹、5.1 报错），故保持 medium。见上表。

## 需主审定夺：PS-23899-2 来源缺口
讨论串里 SeeminglyScience (CONTRIBUTOR) 有两条可作确认的留言：2153923246（"a simple assignment is better anyway"）和 2161231102（"I totally agree that it's still what I would recommend even if += becomes comparable"）。但记录的 sources 只收了他的另一条留言 2155269203（讲测量方法的澄清，未确认记录结论）。本次任务不改 sources，故未升级。建议主审把 2161231102 补进 sources 后将该记录升为 high（届时 high 46→47，medium 17→16）。

## 其他
- 未做任何降级。29 条原 high 记录在通读文件时顺带看过理由，未发现依据明显有问题者（未做逐条 high 记录审计，如需请另派任务）。
- 本次未涉及点赞（reactions）规则。
- 改动后文件完整性已校验：63 条记录，record_id 唯一，14 字段齐全，sources 非空。

## 最值得主审抽查的 3 条升级
1. **PS-23944-1**：升级依据是 contributor 对"无支持"这一结果的确认 + 他开的 PR，但修复 PR 经提问者测试未生效，且 maintainer 从未确认；"确认的是结论本身还是仅是现象"存在解释空间。
2. **PS-23969-1**：提问者的确认只有一句简短的"Disregard... Removed both and installed arm64 fresh"；升级依赖于将其解读为明确的解决报告（另有第二位用户的佐证）。
3. **PS-23979-2**：提问者的确认带有限定词（"potentially narrowed it down"、"I guess I have a workaround"），但结果陈述（"I'm not experiencing... crashing"）是明确的；措辞上是最勉强的一条。
