# Timeline / PR 复核总报告（2026-11-27）

176 个已标记 issue、192 个标记全部裁决完毕。4 组 worker 各负责 44 个 issue，逐条核对分片原文、PR 正文与合入状态、timeline。改动清单见 `data/timeline_pr_changes.json`（20 条记录）；`knowledge_base.json` 与任何 batch 文件均未修改。

## 一、总览

| 组 | issue 数 | 标记数（A/B/C） | status 变更 | 措辞修正（纯） | 改动记录 | 未决 |
|---|---|---|---|---|---|---|
| A | 44 | 50（16/10/24） | 10（全为 →resolved） | 1（PS-8106-1；另 PS-16306-2 的 detail 改写随 status 变更同条） | 11 | 0 |
| B | 44 | 48（19/2/27） | 0 | 1（PS-21367-1） | 1 | 0 |
| C | 44 | 49（12/8/29） | 0 | 6 | 6 | 0 |
| D | 44 | 45 | 2（1 升 1 降） | 0 | 2 | 1（已由协调员裁决，见第四节） |
| **合计** | **176** | **192（A 67 / B 25 / C 100）** | **12** | **8** | **20** | **0** |

- 192 个标记中：status 变更 12 条、纯措辞修正 8 条、完全维持 172 条。
- 12 条 status 变更：11 条升为 resolved（10 条 A 组 + 1 条 D 组），1 条降为 known_limitation（D 组 PS-27346-1）。
- 置信度变动 2 条，均为 medium→high（PS-23950-1、PS-25203-1），随措辞修正同条。
- 各组报告：`data/timeline_pr_sweep_group_A.md`、`data/timeline_pr_sweep_group_B.md`、`data/timeline_pr_sweep_group_C.md`、`data/timeline_pr_sweep_group_D.md`。

## 二、改动清单（20 条，全部依据）

### status 变更（12 条）

| 记录 | issue | 原 status → 新 status | 依据 |
|---|---|---|---|
| PS-8106-2 | #8106 | workaround_available → resolved | PR #20451 正文 "Fixes #8106"，2023-12-19 合入；iSazonov 合入后 1 秒关闭 issue |
| PS-9552-2 | #9552 | known_limitation → resolved | PR #21115 正文 "Fixes #9552"，2024-12-27 合入；iSazonov 合入后 1 秒关闭；Resolution-Fixed 标签 |
| PS-9552-3 | #9552 | workaround_available → resolved | 同上（同 issue 另一条记录） |
| PS-14054-1 | #14054 | known_limitation → resolved | PR #25497 正文 "Fixes #24749. Closes #14054."，2025-05-13 合入；daxian-dbw 合入后 1 秒关闭 |
| PS-14054-3 | #14054 | known_limitation → resolved | 同上 |
| PS-16306-2 | #16306 | workaround_available → resolved | PR #25211 正文 "Fixes #16306"，2025-03-25 合入；iSazonov 合入后 1 秒关闭；detail 中 "Until Escape() is fixed" 已过时，一并改写 |
| PS-16886-1 | #16886 | workaround_available → resolved | PR #20420 正文 "Fixes #16886"，2024-05-07 合入；TravisEz13 合入后 2 秒关闭 |
| PS-20400-2 | #20400 | workaround_available → resolved | PR #20749 正文 "Fixing issue #20400…"，2023-12-07 合入；另有 7.4.1 backport #20866 于 2023-12-08 合入；Resolution-Fixed 标签 |
| PS-20747-2 | #20747 | workaround_available → resolved | PR #20997 正文 "Fixes #20747"，2024-03-14 合入；daxian-dbw 合入后 1 秒关闭 |
| PS-20768-2 | #20768 | workaround_available → resolved | PR #20913 正文 "Fix #20768"，2023-12-13 合入；作者即 maintainer daxian-dbw，合入后 2 秒关闭 |
| PS-27969-1 | #27969 | known_limitation → resolved | PR #28141 正文 "Fix #27969"，2026-10-09 合入；daxian-dbw 合入后 1 秒关闭；Resolution-Fixed 标签；detail 末句过时 caveat 与 confidence_reason 同步修正 |
| PS-27346-1 | #27346 | **resolved → known_limitation**（本次唯一降级） | 唯一引用的 PR #26565 是导致回归的 PR（2025-12-12 合入），而非修复 PR；记录自己写明 "no fixing PR named in-thread"；串内只有一个修复方向；搜索亦无 Fix #27346 的 PR |

### 纯措辞修正（8 条，status 不变）

| 记录 | issue | 改动内容 | 依据 |
|---|---|---|---|
| PS-8106-1 | #8106 | detail 删除 "no merged PR is referenced in the thread"，补实现 PR #20451 归因 | PR #20451 正文 "Fixes #8106"，2023-12-19 合入 |
| PS-21367-1 | #21367 | detail 修正：-AdditionalChildPath 的引入不再归于 PR #2014，改为 "#2014 评审讨论中决定的非破坏方案，#2014 本身未合入" | pr_merged_check.json：#2014 closed、未合入；实现 PR #24677 正文 "Fixes #21367"，2025-03-18 合入 |
| PS-23831-1 | #23831 | detail 补实现 PR #24013 归因 | PR #24013 正文 "Fix #23831"，2024-08-20 合入；iSazonov 合入后 1 秒关闭 |
| PS-23868-1 | #23868 | detail 补修复 PR #23869 归因 | PR #23869 正文 "Fixes: …/issues/23868"，2024-07-01 合入；Resolution-Fixed 标签 |
| PS-23950-1 | #23950 | detail 补修复 PR #24949 归因；confidence medium → high | PR #24949 正文 "Fixes #23950"，2025-02-10 合入；其描述复现同一行为并关闭本 issue，符合 §3.5 high 标准 |
| PS-24740-2 | #24740 | detail 补修复 PR #24963 归因 | PR #24963 正文 "Fix #24740"，2025-02-07 合入；iSazonov 合入后 2 秒关闭 |
| PS-24904-1 | #24904 | detail 补修复 PR #24909 归因 | PR #24909 正文 "Fix #24904"，2025-02-18 合入；daxian-dbw 合入后 2 秒关闭 |
| PS-25203-1 | #25203 | detail 补修复 PR #26491 归因；confidence medium → high | PR #26491 正文 "Fix #25203"，2025-11-24 合入；另有 backport #27139/#26822；符合 §3.5 high 标准 |

注：C 组原始清单里 6 条措辞修正都带了一个无实际作用的 `"status": "resolved"` 键（新值等于现值），合并时已由协调员剔除，`data/timeline_pr_changes.json` 里只剩真实改动。

## 三、最重大的几处改动

1. **PS-27346-1（唯一降级）**。这是本次唯一 resolved→known_limitation。教训与 PS-24257-1 同型：记录引用的 PR 存在，但它是回归的来源，不是修复。凡是"引用 PR 即修复 PR"的假设，在这里再次被证伪。
2. **PS-27969-1（搜索渠道独家捕获的反向升级）**。串内、timeline 均无修复 PR，只有搜索 API 在 PR 侧找到 #28141（"Fix #27969"，2026-10-09 合入）。这是 timeline/PR 三渠道互补最干净的一个实证。
3. **#14054 两条同改（PS-14054-1/-3）**。一个策略型 issue 由单一 PR #25497（"Closes #14054"）关闭，两条记录同升 resolved。
4. **C 组 6 条措辞修正的共同模式**。6 条记录都写着"实现/修复 PR 编号未在串内提及"，搜索 API 逐一找到了正文写明 Fix #N 的已合入 PR，且合入与 issue 关闭相差仅 1–2 秒。这不是 6 个孤立笔误，是抽取时的系统性盲点——串内无 PR 号时，记录把"未提及"写成了结论；搜索渠道恰好能批量修补这一盲点。
5. **PS-23950-1 / PS-25203-1 置信度上调**。两条 medium 的唯一理由都是"修复 PR 未在串内提及"；搜索补齐修复 PR 后，§3.5 high 标准的"结论由关闭该 issue 的 PR 描述印证"一条成立，升为 high。

## 四、协调员裁决（3 项口径 + 1 个未决 case）

### 4.1 PS-25615-2（#25615，troubleshooting，resolved）——维持

D 组唯一未决 case，协调员已复核分片（slice_24）原文后裁决：**维持 resolved**。

- 记录内容：mklement0（CONTRIBUTOR）指出报告者代码里的字符串插值错误——双引号内 `W=($bounds.Width)` 会把 `$bounds` 整体展开，应写 `W=$($bounds.Width)`。置信度已为 high，来源为该评论。
- 降级方的理由：四项 C.3 resolved 证据（已合入 PR、报告者确认已修复、Resolution-Fixed 标签、maintainer 点名已审 PR）全部缺席；报告者只回了 "Thank you for your reply" 后继续追问缩放问题，未确认、未采纳该提示；按 C 标记规则字面符合降级条件。
- 维持的理由（协调员采纳）：(1) 该记录是 troubleshooting 提示，不是 bug 修复 claim——C.3 的四项证据是为"代码是否被修复"设计的；硬套到一条排错提示上，降级目标只能是 known_limitation，会把一条正确的语法纠正歪曲成"PowerShell 的已知限制"，而 issue 本身的结论恰恰是问题在外部（Resolution-External，.NET WinForms 行为）；(2) 内容是可验证的语言事实（子表达式运算符），出自最高权重社区声音 mklement0，串内无人反驳；(3) 同 issue 的主结论已由 sibling 记录 PS-25615-1（by_design）承载，本记录只是其中的排错要点。
- **窄口径裁决（建议写入 DESIGN.md C.3，待主审确认）**：troubleshooting / answer 类记录的 resolved 可成立，当且仅当 (a) 内容是来自高权重 contributor 或 maintainer 的可验证事实性纠正/解答，(b) 串内无人反驳，(c) issue 已关闭。此口径不触及 bug 修复类记录——那里的 C.3 PR 分档线继续执行。

### 4.2 design_decision 记录的 resolved 可凭 WG 决定——维持（A 组提问）

#19888-1、#20158-1、#20418-1 三条 design_decision 记录的 resolved 目前依据 WG 决定而非已合入 PR。裁决：**维持**，沿用 PS-21367-1 先例（上轮 PR 横扫中的主审判定）：C.3 的 PR 分档线管的是"修复是否落地"的证据；design_decision 记录的是一项设计问题是否已有定论，WG 达成一致本身就是该问题的解决。A 组按此口径维持，未改动。

### 4.3 workaround 记录不因 bug 被修掉而翻转——维持（C 组提问）

B 类维持所依据的口径：workaround 记录的结论是"存在可用绕法"，bug 被修掉不改变绕法曾经/仍然可用；修复由同 issue 的 resolved 记录承载。先例：PS-20892-2、PS-28115-2、PS-18759-1；本次同型维持：PS-27969-2、PS-27994-2、PS-20782-1、PS-21367-2、PS-26049-2。裁决：**维持该口径**。若主审意为应翻转，C 组报告第四节已列出除 PS-25203-3 外的 7 条候选，修复 PR 证据已核实，可直接执行。

### 4.4 备注：最弱的维持（B 组）

PS-21197-1：单条 NONE 用户答案、无报告者回复、bot 按 answered 关闭。维持理由：答案是真实存在的 PSReadLine 选项、有 Resolution-Answered 标签、置信度已为 medium。如需对"无确认的单人答案"另立口径，建议全库统一处理，本次不单独动它。

## 五、未改动的有代表性例子（标记为何是噪音）

- **#20706（A 标记）**：#24568 确未合入，但修复来自 #26565（2025-12-12 合入），kilasuit 明确确认并亲自关闭 issue。A 标记只看了记录引用的第一个 PR。
- **#19742（C 标记）**：Resolution-Fixed 标签 + kilasuit 两次确认；搜索到的 #19744 未合入，不是修复依据；bot 只做了最后的关闭动作。C 标记是最弱的信号——100 个 C 标记 0 条 status 变更。
- **#26277 / #26458 / #26665 / #26713（D 组先例）**：均按既有定论维持——#26277 靠 #26291（2025-10-23 合入）、#26458 靠 #26457（2025-11-17 合入）、#26665 靠 #26669（2026-01-12 合入）、#26713 靠 daxian-dbw 亲手修复 + 报告者确认。
- **#25362（A 标记）**：#25421 确未合入，但真正修复是 #25438（"Fixes: #25362"，2025-04-28 合入），记录原文已写明——这正是上轮横扫的已知覆盖缺口（只查记录文本里提到的 PR），本次由搜索渠道补上。
- **A 标记的系统性噪音**：相当一部分被 flag 的 PR 实际已合入（B 组 19 条 A 标记中 12 条、D 组 11 条）；另一部分是跨仓库同号误查（见第六节）。

## 六、覆盖缺口与数据质量说明

1. **本次只覆盖 390 个 resolved 相关 issue**。其余 1,237 个 issue 的非 resolved 记录未做反向核查——那里可能还有搜索 API 能找到已合入修复 PR 的 known_limitation / workaround_available 记录。全量反向核查需要对全部 1,627 个 issue 跑搜索 PR 检查，尚未做。
2. **B 标记的发现能力取决于搜索 API**。只有正文写明 "Fix #N" 的 PR 才会被发现；无显式关联的修复 PR（如 #19742 的 #26120）对本次使用的全部三个渠道都不可见。
3. **timeline 不返回 cross-referenced 事件**（已核实：31,909 条 events 里 0 条）。PR 发现完全依赖搜索 API；timeline 只提供关闭者、关闭时间与标签历史。
4. **`data/pr_merged_check.json` 有跨仓库同号误查**。裸 `#N` 是按 PowerShell/PowerShell 查的，但记录引用的号可能属于其他仓库：#251326（homebrew-cask）、#13646（warp）、#389045（winget-pkgs）、#113/#115（PowerShell-Native）、dotnet/runtime #103551、PowerShell-Docker #829、MicrosoftDocs #11184、winget-pkgs #186064/#231998/#232947、conda #14246——查到的 404/未合入状态是误查，不代表本仓库 PR 未合入。本次裁决均以记录/串原文为准，未造成错改；但该文件不宜直接复用于其他用途。
5. **C 标记的信号强度**：100 个 C 标记 0 条 status 变更。stale-bot 做最后关闭动作是常态，不能单独作为降级依据。

## 七、应用说明（给主审）

- 应用 `data/timeline_pr_changes.json`（20 项，已按 record_id 排序；每项均与 `knowledge_base.json` 核对过 record_id 与 issue_number；change 键只含真实改动）。
- **注意 sources_add 的格式**：10 条改动含 `sources_add`，其值是 8 个不同的裸 PR 链接（如 `https://github.com/PowerShell/PowerShell/pull/20451`）。知识库 `sources` 字段的 schema 是对象 `{author, author_association, is_maintainer, url}`，且现有 2,027 条记录的 sources 里 0 条是 `/pull/` 链接。应用时需把每个 PR 链接转成 source 对象（author 取 PR 作者、association 按其 GitHub 身份），或改记入 confidence_reason；不要直接把裸 URL 塞进 sources 数组。
- 应用后建议重跑正式评估（55/60 基线）确认无回归，并重建 MVP。
- 待主审确认的事项：第四节 4.1 的窄口径裁决是否写入 DESIGN.md C.3；4.3 的 7 条 workaround 候选是否维持现状。

## 八、主审复核修正（2026-11-27，主审核验后追加）

### 8.1 撤销 A 组 7 条 workaround 记录的 status 翻转

协调员清单里的 12 条 status 变更，主审只应用了 5 条（PS-14054-1/-3、PS-9552-2、PS-27969-1 升 resolved，PS-27346-1 降 known_limitation）。A 组翻转的 7 条 workaround 记录（PS-8106-2、PS-9552-3、PS-16306-2、PS-16886-1、PS-20400-2、PS-20747-2、PS-20768-2）**不翻**，维持 workaround_available；其 sources_add 一并撤销（修复 PR 已由同 issue 的 resolved 兄弟记录承载）。其中 PS-16306-2 的 detail 改写保留（"Until Escape() is fixed" 已过时，与 status 无关）。

理由：status 按记录结论判定（§3.4）。workaround 记录的结论是"有绕法"，bug 修掉后该结论在受影响版本上仍为真；翻转会造成同 issue 双份 resolved，且绕法内容（"请用此绕法"）与 resolved 状态自相矛盾。核查确认 7 条翻转记录与 7 条 C 组候选每条都有同 issue 的 resolved 兄弟记录，修复信息无一丢失。本口径已写入 DESIGN.md 附录 C.3（按记录类型判定 status）。

### 8.2 其余主审核验

- 12 条 Fix-PR 依据逐一核对搜索 API 原始数据（merged_at + 正文 Fix #N + 作者）全部属实；#2014 未合入、#26565 为回归来源 PR 均已核对。
- PS-25203-1 的 detail 有一处笔误："one second after the merge"实为两秒（合入 20:05:03Z、关闭 20:05:05Z），应用时已更正。
- PS-23950-1 置信度上调的依据已核对：#23950 提问者确为 mklement0。
- 应用后全库：2,027 条记录，resolved 420、known_limitation 479、workaround_available 568、by_design 355、not_planned 205；正式评估重测 55/60（Recall@5 0.96、MRR 0.86），与基线一致；MVP 已重建重传。
