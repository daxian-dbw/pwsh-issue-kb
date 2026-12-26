# 2016–2023 知识库时效性审核：归档审计报告（2026-12-24）

**状态：QA12 后达到停止条件；自动审核和 24 条 UNCERTAIN 的人工复核均已结束。用户已批准并执行 1,935 条删除。**
**基线**：PowerShell **7.6.11 / 7.7.1**（7.4 / 7.5 已 EOL，不再作为保留理由）。
**审核对象**：`data/knowledge_base_2016-2023.json` @ `d54a6df`，7,802 条。
**标准**：[`docs/APPLICABILITY_REVIEW_STANDARD.md`](APPLICABILITY_REVIEW_STANDARD.md)。

## 当前快照（人工复核全部完成）

| 判定 | 条数 | 占比 |
|---|---:|---:|
| CURRENT | **5,867** | 75.2% |
| HISTORICAL_ONLY（已删除） | **1,935** | 24.8% |
| UNCERTAIN | **0** | 0% |

**删除已执行。** 对 QA9 中 **867 条**曾由 HISTORICAL_ONLY 恢复为 CURRENT 的记录做全量独立复核后：

- 保留 CURRENT：778；
- 改为 HISTORICAL_ONLY：88；
- 改为 UNCERTAIN：1。

随后 QA10 使用新种子 `2026122410`，H/C 各盲抽 300 条。原始盲审结果为：

- HISTORICAL_ONLY → CURRENT/UNCERTAIN（误删候选）：**10 / 300 = 3.33%**
  （其中 CURRENT 8、UNCERTAIN 2；Wilson 95% CI 1.82%–6.03%）；
- CURRENT → HISTORICAL_ONLY/UNCERTAIN（漏删候选）：**30 / 300 = 10.0%**
  （其中 HISTORICAL_ONLY 27、UNCERTAIN 3；Wilson 95% CI 7.09%–13.92%）。

40 条分歧全部交第三方/lead 裁决。裁决后：

- H 侧误删：**3 / 300 = 1.0%**，Wilson 95% CI **0.34%–2.90%**；
- C 侧严格漏删：**9 / 300 = 3.0%**，Wilson 95% CI **1.59%–5.60%**；
- C 侧把 2 条保守保留的 UNCERTAIN 也计入：**11 / 300 = 3.67%**，
  Wilson 95% CI **2.06%–6.45%**。

H 侧已达点估计目标，但 C 侧只在严格口径等于 3%，保守口径仍高于 3%；同时仅完成一轮，
还不满足“连续两轮”要求。因此仍未通过。

QA11 使用新种子 `202612241643`，H/C 仍各盲抽 300 条。原始盲审结果为：

- H 侧误删候选：**15 / 300 = 5.0%**（其中 CURRENT 13、UNCERTAIN 2；
  Wilson 95% CI 3.05%–8.08%）；
- C 侧漏删候选：**24 / 300 = 8.0%**（全部 HISTORICAL_ONLY；
  Wilson 95% CI 5.43%–11.63%）。

39 条分歧全部交第三方裁决。裁决后：

- H 侧严格误删：**5 / 300 = 1.67%**，Wilson 95% CI **0.71%–3.84%**；
- H 侧含 3 条 UNCERTAIN：**8 / 300 = 2.67%**，CI **1.36%–5.17%**；
- C 侧漏删：**9 / 300 = 3.0%**，CI **1.59%–5.60%**，无 UNCERTAIN。

QA11 的双侧点估计均 ≤3%，但 C 侧恰好为上限；QA10 保守 C 侧为 3.67%。为获得明确的
连续两轮保守口径达标，还需 QA12。

QA12 使用新种子 `202612241736`，H/C 各盲抽 300 条。原始盲审结果为：

- H 侧误删候选：**31 / 300 = 10.33%**（CURRENT 22、UNCERTAIN 9；CI 7.38%–14.29%）；
- C 侧漏删候选：**17 / 300 = 5.67%**（HISTORICAL_ONLY 16、UNCERTAIN 1；
  CI 3.57%–8.89%）。

48 条分歧全部交第三方裁决。裁决后：

- H 侧严格误删：**6 / 300 = 2.0%**，CI **0.92%–4.29%**；
- H 侧含 3 条 UNCERTAIN：**9 / 300 = 3.0%**，CI **1.59%–5.60%**；
- C 侧严格漏删：**5 / 300 = 1.67%**，CI **0.71%–3.84%**；
- C 侧含 1 条 UNCERTAIN：**6 / 300 = 2.0%**，CI **0.92%–4.29%**。

QA11 与 QA12 使用相同的“裁决后、含 UNCERTAIN 保守计数”口径后均满足双侧≤3%：

- QA11：H 2.67%、C 3.0%；
- QA12：H 3.0%、C 2.0%。

因此已满足连续两轮停止门槛。QA12 为本次自动审核的结束点；随后 24 条 UNCERTAIN
已由用户人工复核，最终删除候选获得批准并执行。

### 第一批 UNCERTAIN 人工复核

用户于 2026-12-24 审查以下 6 条并决定判为 HISTORICAL_ONLY：

- `PS-11989-1`：7.0 RC3 时的 ActiveDirectory/WinCompat impersonation 场景已不代表当前默认进程内加载路径。
- `PS-11575-1`：原记录仅为低置信度、未验证的 PSModulePath 构造猜测。
- `PS-12476-1`：旧 Windows Server 2016/`sv-SE` 自报 workaround 缺少可保留的当前答案。
- `PS-12522-1`：只适用于 Microsoft.PowerShell.SDK 7.0 + .NET Core 3.1 的旧 RID/MMI 打包。
- `PS-12679-1`：RHEL 7/SecureCRT 下 PowerShell 7.0 的旧 terminfo/.NET console 报告，无后续类似报告。
- `PS-12795-1`：UNC/SMB 逐项查询慢与 #27088 同类；PR #28038 已于 2026-10-09 合并。

第一批处理后为 CURRENT 5,865 / HISTORICAL_ONLY 1,919 / UNCERTAIN 18。

### 第二批 UNCERTAIN 人工复核

用户进一步审查 3 条：

- `PS-1088-1` → HISTORICAL_ONLY：Windows 已提供官方 Win32 OpenSSH，旧 PuTTY/TERM workaround 已失去当前价值。
- `PS-10941-1` → CURRENT：仅确认 7.7.0 上似乎修复，7.6.11 尚未排除，MSIX 文件虚拟化机制仍需保留。
- `PS-11451-1` → CURRENT：ESXi/DCUI 的 `TERM=screen/linux` 等 SSH/termcap workaround 仍有排查价值。

第二批处理后为 CURRENT 5,867 / HISTORICAL_ONLY 1,920 / UNCERTAIN 15。

### 第三批 UNCERTAIN 人工复核

用户完成剩余 15 条：

- 14 条改为 HISTORICAL_ONLY：
  `PS-14280-1`、`PS-1522-1`、`PS-18165-2`、`PS-18588-1`、`PS-19419-1`、
  `PS-2364-1`、`PS-3162-1`、`PS-3503-1`、`PS-3941-1`、`PS-3941-2`、
  `PS-3961-4`、`PS-7909-1`、`PS-9147-1`、`PS-9173-1`。
- `PS-8064-1` 改为 CURRENT。
- 用户同时要求 `PS-3961-1`–`PS-3961-4` 全部删除；其中 `-1` 由 CURRENT 改为
  HISTORICAL_ONLY，`-2` 与 `-3` 原本已是 HISTORICAL_ONLY。

人工复核全部完成后为 CURRENT 5,867 / HISTORICAL_ONLY 1,935 / UNCERTAIN 0。

## 已做轮次

- **全量/候选全量复核 7 轮**：首轮覆盖全部 7,802 条；之后 6 轮对剩余 HISTORICAL_ONLY
  候选做全量复评（不是抽样）。
- **独立 QA 12 轮**：每轮随机抽样、盲判，不给先前 verdict/reason；QA1 为 200 H / 100 C，
  QA2–QA8 为 300 H / 200 C，QA9–QA12 为 300 H / 300 C。每轮的分歧并入后，再进行下一轮。
- 逐轮数字、每轮 QA 的应保留/应删除数和标准依据见
  [`docs/APPLICABILITY_REVIEW_STANDARD.md` §7](APPLICABILITY_REVIEW_STANDARD.md#7-校准记录)。

关键轨迹（QA 并入后的中间状态）：

| 时点 | CURRENT | HISTORICAL_ONLY | UNCERTAIN |
|---|---:|---:|---:|
| 首轮全量 7,802 | 5,133 | 2,668 | 1 |
| QA1 + 第二轮全量 | 5,305 | 2,496 | 1 |
| QA2 | 5,324 | 2,476 | 2 |
| 第三轮 + QA3 | 5,519 | 2,275 | 8 |
| 第四轮 + QA4 | 5,665 | 2,125 | 12 |
| 第五轮 + QA5 | 5,829 | 1,960 | 13 |
| 第六轮 + QA6 | 5,919 | 1,869 | 14 |
| QA7 + 第七轮 | 5,988 | 1,800 | 14 |
| QA8 | 5,985 | 1,803 | 14 |
| QA9 | 5,966 | 1,822 | 14 |
| 867 restored 全量复核 | 5,877 | 1,910 | 15 |
| QA10 裁决后 | 5,869 | 1,916 | 17 |
| QA11 裁决后 | 5,865 | 1,917 | 20 |
| QA12 裁决后 | 5,865 | 1,913 | 24 |
| 人工复核第 1 批 | 5,865 | 1,919 | 18 |
| 人工复核第 2 批 | 5,867 | 1,920 | 15 |
| **人工复核 + 删除执行完成（当前）** | **5,867** | **1,935 已删除** | **0** |

## 当前状态与下一步

1. QA11–QA12 已连续两轮满足双侧≤3% 的停止门槛，自动 QA 迭代正式结束。
2. 24 条 UNCERTAIN 的人工复核已全部完成，当前 UNCERTAIN 为 0。
3. 用户已确认并应用 1,935 条 HISTORICAL_ONLY 删除；随后跨分区语义去重又移除
   2 条旧分区重复，`data/knowledge_base_2016-2023.json` 最终为 5,859 条。
   两个分区合并后的 active KB 为 7,880 条。
4. 最终人工复核 UNCERTAIN 清单为空：
   `data/generated/applicability_review_2026-12-24/applicability_uncertain_human_review_final_2026-12-24.txt`。

## 归档文件

> 以下 `data/generated/applicability_review_2026-12-24/` 内容是本地过程归档，
> 已被 `.gitignore` 排除；长期可提交的结论以本文、`docs/CLEANUP_LOG.md` 和
> active KB 的 diff/备份为准。

- 全量 7,802 条最终 verdict + 理由（人工复核完成）：
  `data/generated/applicability_review_2026-12-24/applicability_2016-2023_human_review_final_2026-12-24.json`
- 已执行的删除候选 1,935 条（record_id + 元数据 + 理由）：
  `data/generated/applicability_review_2026-12-24/applicability_delete_candidates_human_review_final_2026-12-24.csv`
- 第三批 18 条人工结论：
  `data/generated/applicability_review_2026-12-24/applicability_uncertain_human_review_batch3_2026-12-24.json`
- 第一批 6 条人工结论：
  `data/generated/applicability_review_2026-12-24/applicability_uncertain_human_review_batch1_2026-12-24.json`
- QA12 的 48 条第三方裁决：
  `data/generated/applicability_review_2026-12-24/applicability_qa12_adjudications_2026-12-24.json`
- QA11 的 39 条第三方裁决：
  `data/generated/applicability_review_2026-12-24/applicability_qa11_adjudications_2026-12-24.json`
- QA10 的 40 条第三方裁决：
  `data/generated/applicability_review_2026-12-24/applicability_qa10_adjudications_2026-12-24.json`
- 867 条 restored 全量复核快照：
  `data/generated/applicability_review_2026-12-24/applicability_2016-2023_restored_review_2026-12-24.json`
- 曾由 HISTORICAL_ONLY 恢复为 CURRENT 的 867 条（下一轮优先）：
  `data/generated/applicability_review_2026-12-24/applicability_current_restored_qa9.txt`
- QA12 原始最终快照保留：`data/generated/applicability_review_2026-12-24/applicability_2016-2023_qa12_2026-12-24.json`
- 最终 UNCERTAIN 清单（空）：
  `data/generated/applicability_review_2026-12-24/applicability_uncertain_human_review_final_2026-12-24.txt`
- 交接提示词已在审核完成后删除；本报告为长期审计来源。
- 原始中间产物（全量轮次、9 轮 QA、逐条 reason）：
  `/tmp/pwsh_kb_review_v2/`（`final_results_after_qa9.jsonl`、`qa1..qa9/`、
  `second/`…`seventh/`、`changelog/`）
- CHANGELOG 快照：PowerShell/PowerShell master `6460b241f9291c850a0df92000b3544191739748`
  的 `CHANGELOG/6.0.md`–`7.7.md`；运行验证用 7.6.11 / 7.7.1 osx-arm64 官方 tarball。

删除前数据来源文件 `knowledge_base_2016-2023.json` 的 SHA-256
（删除前）`f2d17e3cc4338bfb40f226addd7dac20c4ddd66462945d81a8303d5602ac238c`，
删除后 `63abdc950887d6bdead19e040644bee1d2fe0d6361130337a17802b8f281501f`。
删除前备份为 `data/generated/knowledge_base_2016-2023_pre_applicability_delete.json`。
后续跨分区语义去重又移除旧分区 2 条，历史分区最终为 5,859 条、SHA-256
为 `84308c7c50fd1effadb10c2e84590d14892fd7c3d755eec807464870032cc6b9`；
合并后的 active KB 为 7,880 条。
