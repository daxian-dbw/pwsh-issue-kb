# 知识库清理日志

本文件记录从 active `knowledge_base.json` 中移除或降级的知识，保留可审计的
理由、范围和命令。原始记录仍可从 git 历史或 `data/generated/knowledge_base_pre_prune.json`
恢复；删除后的记录不再参与检索/评估。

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
- **评估影响**：重跑后 issue-locked rerank 记录级 36/36、MRR 0.831；
  global rerank 仍是 34/36，说明清理只消除了同 issue 噪声，没有修好全局重排。
- **后续**：按同一规则审计其他 EOL 版本相关的安装 workaround；评估集也要
  分层，不能把过期知识当作当前可回答题。
