# 知识库清理日志

本文件记录从 active `knowledge_base.json` 中移除或降级的知识，保留可审计的
理由、范围和命令。原始记录仍可从 git 历史或 `data/generated/knowledge_base_pre_prune.json`
恢复；删除后的记录不再参与检索/评估。

## 2026-12-25 — 2016–2023 时效性审核最终清理

- **依据**：用户批准 `data/generated/applicability_review_2026-12-24/applicability_2016-2023_human_review_final_2026-12-24.json`
  中的 1,935 条 HISTORICAL_ONLY 记录；QA12 达到停止条件，24 条 UNCERTAIN
  已全部由用户人工裁决，最终 UNCERTAIN 为 0。
- **范围**：仅 `data/knowledge_base_2016-2023.json`，未修改
  `data/knowledge_base.json`。
- **结果**：records **7,802 → 5,867**；issues **6,478 → 4,871**。
- **备份**：`data/generated/knowledge_base_2016-2023_pre_applicability_delete.json`
  （删除前 SHA-256 `f2d17e3cc4338bfb40f226addd7dac20c4ddd66462945d81a8303d5602ac238c`）。
- **删除后 SHA-256**：
  `63abdc950887d6bdead19e040644bee1d2fe0d6361130337a17802b8f281501f`。
- **验证**：删除前后 record_id 差集与最终 HISTORICAL_ONLY 集合完全一致；
  保留 ID 与最终 CURRENT 集合完全一致；14 字段、唯一 ID、非空 summary/detail/source
  校验通过。
- **候选与决议归档**：
  `data/generated/applicability_review_2026-12-24/applicability_delete_candidates_human_review_final_2026-12-24.csv`、
  `data/generated/applicability_review_2026-12-24/` 下的
  `applicability_uncertain_human_review_batch1_2026-12-24.json`、
  `batch2_2026-12-24.json`、`batch3_2026-12-24.json`。
- **命令来源**：`scripts/prune_records.py`，本次先 dry-run，随后用最终快照生成的
  1,935 个 record_id 执行原子替换。

## 2026-12-25 — 2016–2023 与 2023–2026 语义去重

- **依据**：用户批准跨分区重复合并映射
  `data/generated/merge_dedup_2016-2026_2026-12-25.json`。
- **删除 4 条重复记录**：
  - `PS-10306-1` → canonical `PS-26115-1`
  - `PS-20783-2` → canonical `PS-18469-2`
  - `PS-24662-1` → canonical `PS-18310-1`
  - `PS-19736-1` → canonical `PS-21322-1`
- **Canonical 修正**：`PS-18310-1` 保留 maintainer SteveL-MSFT 的证据，
  summary 明确 `where` 是 `Where-Object` alias 的 by-design 行为，并将
  status 从 `resolved` 改为 `by_design`。
- **边界确认**：旧分区截止 2023-11-26，新分区始于 2023-11-27；
  时间窗口无重叠，`PS-18469-2 / PS-20783-2` 是唯一跨边界内容重复。
- **结果**：2016–2023 records **5,867 → 5,865**；2023–2026 records
  **2,028 → 2,026**；两分区合计 **7,891**。
- **备份**：
  - 旧分区 edit 后 / prune 前：
    `data/generated/knowledge_base_2016-2023_pre_merge_dedup_prune.json`
  - 新分区 prune 前：`data/generated/knowledge_base_pre_merge_dedup_prune.json`
  - canonical edit 前的完整旧分区仍可从
    `data/generated/knowledge_base_2016-2023_pre_applicability_delete.json` 恢复。

## 2026-12-25 — 语义去重第二批

- **依据**：用户批准 `data/generated/merge_dedup_2016-2026_2026-12-25_batch2.json`。
- **后续证据补强**：`PS-3816-2` 保留后，合并进已删除 `PS-26295-2`
  的 maintainer daxian-dbw Ctrl+V workaround/source，并由 low 升为 high。
- **Canonical 更新**：
  - `PS-20742-1`：补充 PR #28242；PowerShell 7.6+ 已移除 Update Notification
    和 `POWERSHELL_UPDATECHECK` 配置，原 workaround 仅适用于 7.6 以前版本。
  - `PS-24137-1`：补充应优先使用直接 SMB；仅在无其他传输路径时使用
    `Copy-Item -ToSession`。
- **删除 11 条重复记录**：
  - Update Notification：`PS-19075-1`、`PS-19369-1`、`PS-20833-1`、
    `PS-26156-1` → `PS-20742-1`
  - Ctrl+V：`PS-26295-2` → `PS-3816-2`
  - Help pager：`PS-9189-1`、`PS-24136-2` → `PS-4962-2`
  - Tab completion：`PS-20973-1` → `PS-15126-1`
  - Invariant culture：`PS-13397-1` → `PS-23826-1`
  - Up Arrow：`PS-7670-2` → `PS-21197-1`
  - Copy-Item remoting：`PS-14646-1` → `PS-24137-1`
- **结果**：2016–2023 records **5,865 → 5,859**；2023–2026 records
  **2,026 → 2,021**；两分区合计 **7,880**。
- **备份**：
  - 旧分区 edit/prune 前：
    `data/generated/knowledge_base_2016-2023_pre_merge_dedup2_prune.json`
  - 新分区 edit/prune 前：
    `data/generated/knowledge_base_pre_merge_dedup2_prune.json`

## 2026-12-25 — 合并 2016–2026 active knowledge base

- **输入**：
  - `data/knowledge_base_2016-2023.json`：5,859 条
  - 合并前 `data/knowledge_base.json`：2,021 条
- **结果**：active `data/knowledge_base.json` 合计 **7,880** 条、
  **6,174** 个 issue；按 `record_id` 稳定排序。
- **保留分区**：`data/knowledge_base_2016-2023.json` 保持不变，用作
  2016–2023 分区归档与独立验证源。
- **备份**：`data/generated/knowledge_base_pre_final_merge_2026-12-25.json`
  是合并前 2023–2026 的 2,021 条。
- **SHA-256**：
  - merged active，含后续 `PS-3816-2` canonical 证据更新：
    `6c46343f7a3e7b13ec7bf5c86754e5b0a92e38e936dc4fe89a5a692d84dbef8e`
  - pre-merge 2023–2026：
    `a37df8e6d462bd0e2e97e59b3ba29931b740a1222be894c1ebfa2c899c9ed121`
  - retained 2016–2023：
    `84308c7c50fd1effadb10c2e84590d14892fd7c3d755eec807464870032cc6b9`
- **验证**：从 retained 2016–2023 分区与 pre-merge 2023–2026 备份可逐对象
  重建 merged 文件并完全相等；7,880 个 `record_id` 唯一，两个来源无交集，
  schema、sources、排序、JSON 与 diff check 均通过。

## 2026-12-05 — 删除 11 条过期/重复 workaround

- **范围**：按 `docs/CLEANUP_AUDIT.md` A 节删除 11 条高置信度过期/重复记录：
  `PS-20803-2`、`PS-21385-1`、`PS-21548-2`、`PS-23827-2`、`PS-25865-2`、
  `PS-25865-3`、`PS-20685-2`、`PS-21073-1`、`PS-21073-2`、`PS-24878-1`、
  `PS-24878-2`。
- **结果**：records 2,043 → **2,032**；issues 1,315 → **1,313**
  （`#21073`、`#24878` 已无记录）。备份：`data/generated/knowledge_base_pre_prune_11.json`。
- **未动**：`#26061` 合并、`PS-24435-2` 改写、C/D 节均由后续单独处理。
- **评估集同步**：`V-PQ-06` 的期望记录是已删除的 `PS-21073-2`，因此从
  `data/eval_vector_ext.json`（现合并进 `data/eval.json`）移除（50 → 49 条）；这不是检索 regression。
- **命令**：

  ```bash
  python3 scripts/prune_records.py \
      --remove PS-20803-2 PS-21385-1 PS-21548-2 PS-23827-2 PS-25865-2 \
               PS-25865-3 PS-20685-2 PS-21073-1 PS-21073-2 PS-24878-1 PS-24878-2 \
      --reason "Remove high-confidence EOL/duplicate workaround records" \
      --backup data/generated/knowledge_base_pre_prune_11.json
  ```

## 2026-12-05 — 第二轮：清理 #25865/#26061，改写 PS-24435-2

- **删除 4 条**：`PS-25865-4`、`PS-25865-5`、`PS-26061-2`、`PS-26061-3`。
- **改写 2 条**（英文）：
  - `PS-26061-1`：`root_cause`/`known_limitation` → `answer`/`resolved`；
    简要保留 Homebrew/Gatekeeper root cause，并加入 2026-05 起 macOS PKG
    notarized/signed、PKG 首选及 global tool / binary archive / Homebrew
    的当前安装知识；新增 Microsoft Learn 官方文档 source。
  - `PS-24435-2`：只保留升级 SentinelOne agent 的修复，删除 downgrade 7.4.7
    与 winget pin 信息。
- **结果**：records 2,032 → **2,028**；issues 1,313 不变。
- **备份**：`data/generated/knowledge_base_pre_prune_round2.json`、
  `data/generated/knowledge_base_pre_edit_round2.json`。
- **命令**：

  ```bash
  python3 scripts/prune_records.py \
      --remove PS-25865-4 PS-25865-5 PS-26061-2 PS-26061-3 \
      --reason "Remove obsolete Debian 13 workarounds and consolidate issue 26061" \
      --backup data/generated/knowledge_base_pre_prune_round2.json
  # The one-off reviewed manifest was not retained in data/.
  python3 scripts/apply_record_changes.py \
      --changes /path/to/reviewed-edits.json \
      --backup data/generated/knowledge_base_pre_edit_round2.json
  ```

## 2026-12-01 — #23197 的过期 7.4 安装 workaround

- **原因**：PowerShell 7.4 已 EOL；`#23197` 的 workaround 只适用于
  7.4.2–7.4.5 在 Ubuntu 24.04 上的安装问题，已是过期/有风险的操作建议。
- **移除**：
  - `PS-23197-2`：`dpkg --ignore-depends=libicu72` / 手动安装 libicu72
    （medium，workaround）
  - `PS-23197-3`：用 equivs 做假 libicu72 包（medium，workaround）
  - `PS-23197-4`：用 snap 安装绕过 `.deb` 依赖（low，workaround）
- **保留**：`PS-23197-1`（root_cause，high）——解释 7.4.2–7.4.5 依赖
  libicu72、7.4.6 改为 libicu74 的根因；它仍可作为历史根因/打包兼容性知识，
  不作为当前安装建议。
- **命令**：

  ```bash
  python3 scripts/prune_records.py \
      --remove PS-23197-2 PS-23197-3 PS-23197-4 \
      --reason "PowerShell 7.4 is EOL; these install workarounds are obsolete"
  ```

- **结果**：records 2,046 → **2,043**；issues 仍为 1,315；`#23197` 只剩
  `PS-23197-1`。原始 KB 备份在 `data/generated/knowledge_base_pre_prune.json`
  （本地，不提交）。
- **评估影响**：重跑后 issue-locked rerank 记录级 35/35、MRR 0.829；
  global rerank 仍是 33/35，说明清理只消除了同 issue 噪声，没有修好全局重排。
- **后续全库审计**：见 `docs/CLEANUP_AUDIT.md`（2026-12-01，只读）。
- **后续**：按同一规则审计其他 EOL 版本相关的安装 workaround；评估集也要
  分层，不能把过期知识当作当前可回答题。
