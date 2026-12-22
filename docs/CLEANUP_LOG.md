# 知识库清理日志

本文件记录从 active `knowledge_base.json` 中移除或降级的知识，保留可审计的
理由、范围和命令。原始记录仍可从 git 历史或 `data/generated/knowledge_base_pre_prune.json`
恢复；删除后的记录不再参与检索/评估。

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
