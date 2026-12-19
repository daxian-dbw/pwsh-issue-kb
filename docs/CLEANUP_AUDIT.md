# 知识库过期知识审计（2026-12-01）

> 范围：`data/knowledge_base.json` 的 2,043 条记录（审计时）；A 节 11 条已于
> 2026-12-05 删除，第二轮再删除 4 条，当前 KB 为 2,028 条。
> 对象：高置信度（`confidence=high`）的 323 条 `workaround`，以及少量相关的
> `answer` / `troubleshooting`。
> 方法：版本/平台关键词初筛 → 138 条候选 → 逐条读 summary/detail → 对关键 issue
> 用 `gh` 查看 state、labels 和评论中的修复/关闭信息。

## 时效口径

以 [PowerShell Support Lifecycle](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle)
为准（2026-12-01）：

- PowerShell **7.4 / 7.5**：2026-11-10 结束支持；当前 LTS 是 **7.6**。
- PowerShell **7.3**：2024-05-08；**7.2**：2024-11-08；**7.1**：2022-05-08；
  **7.0**：2022-12-03。
- 因此 7.0–7.5 的安装/绕过方法，只有在仍有“通用技术解释价值”时才保留；
  只对旧版本有意义的安装步骤应移出 active KB。

本库没有发现高置信度的 **RHEL 7 / CentOS 7** 安装 workaround；旧平台候选主要是
Ubuntu 24.04、Debian 13 和 .NET 8/SDK 7.4。

## A. 移除清单（已于 2026-12-05 执行）

这些记录都是 `confidence=high`（个别是整 issue 的 root cause），且结论只服务于
已 EOL 的版本/包、已修复的回归或重复 issue；删除后不会损失仍适用的知识。

| record | issue | 旧目标 | 为什么可移除 | 当前替代 |
|---|---|---|---|---|
| `PS-20803-2` | [#20803](https://github.com/PowerShell/PowerShell/issues/20803) | 7.4.0；workaround 是退回 7.3.10 或使用 7.5 | 7.3/7.4/7.5 都已 EOL；修复在 7.5/master，7.6 已包含 | 7.6 |
| `PS-21385-1` | [#21385](https://github.com/PowerShell/PowerShell/issues/21385) | 7.4.2–7.4.5 的 Ubuntu 24.04 libicu 安装 | 7.4 EOL；官方 Ubuntu 24.04 包和 7.4.6+ 已可用 | 7.6 官方包 |
| `PS-21548-2` | [#21548](https://github.com/PowerShell/PowerShell/issues/21548) | 7.4.2 手动装 libicu72 | 与 #21385 同类且更旧；7.4 EOL | 7.6 官方包 |
| `PS-23827-2` | [#23827](https://github.com/PowerShell/PowerShell/issues/23827) | 7.4.2 PUT 缺 `Content-Type` 的绕法 | 修复 PR [#23952](https://github.com/PowerShell/PowerShell/pull/23952) 已合入；7.4 EOL | 7.6 |
| `PS-25865-2` | [#25865](https://github.com/PowerShell/PowerShell/issues/25865) | Debian 13 上 7.5.x 用假 `libicu74` 包 | 7.5 EOL；修复 PR [#25866](https://github.com/PowerShell/PowerShell/pull/25866) 在 7.6 提供 | 7.6 |
| `PS-25865-3` | [#25865](https://github.com/PowerShell/PowerShell/issues/25865) | Debian 13 上 `dpkg --ignore-depends` + 手改 dpkg status | 同上；且手改包数据库风险高 | 7.6 |
| `PS-20685-2` | [#20685](https://github.com/PowerShell/PowerShell/issues/20685) | 7.4.0 global tool / .NET 8 workaround | 只保留 `PS-20685-1` 的 root cause（medium）；workaround 已随 7.4/.NET 8 EOL 失效 | 7.6 + WinGet |
| `PS-21073-1` | [#21073](https://github.com/PowerShell/PowerShell/issues/21073) | 7.4.1 `Start-Process -Credential` regression | 已由 PR #21393 修复；整个 issue 的回归记录没有持续价值 | 7.6 |
| `PS-21073-2` | [#21073](https://github.com/PowerShell/PowerShell/issues/21073) | 同上；含 downgrade 7.4.0 | 回归已修复；不要保留旧绕法 | 7.6 |
| `PS-24878-1` | [#24878](https://github.com/PowerShell/PowerShell/issues/24878) | 7.5.0 SentinelOne crash；duplicate of #24435 | 与 #24435 重复；保留 #24435 的 root cause/troubleshooting，删除重复记录 | #24435 canonical |
| `PS-24878-2` | [#24878](https://github.com/PowerShell/PowerShell/issues/24878) | 同上；含 downgrade 7.4.7 | 重复 issue 的 workaround；不应保留两份 | #24435 canonical |

### 备注

- `PS-26756-1`、`PS-20843-1` 经复核**保留**，见下一节 C；它们仍有安装/兼容性
  解释价值，不应按“版本 EOL”直接删除。

## A2. `#26061`：3 条记录合并成 1 条，保留 root cause + 当前安装知识

`#26061` 现在有 3 条记录，代表三个时间点：

- `PS-26061-1`：Homebrew 因为 PKG 未通过 Gatekeeper/notarization 而弃用 cask；
  这是仍然有价值的历史 root cause。
- `PS-26061-2`：7.5.3 PKG 的 `xattr` quarantine 绕法；7.5 已 EOL，维护者当时
  明确不推荐，应删除。
- `PS-26061-3`：Homebrew cask 删除后由社区 formula 替代；这是过渡态，已被
  官方 PKG notarization 取代。

已执行：只保留 `PS-26061-1`（`answer` / `resolved`），删除 `PS-26061-2/-3`。
这样同一个 issue 只有一条知识点，既保留当时的 root cause，又给出当前安装方式。

建议内容：

- **record_id**：`PS-26061-1`
- **type**：`answer`
- **status**：`resolved`
- **confidence**：`high`
- **summary**：Homebrew deprecated the `powershell` cask because the macOS PKG
  failed Gatekeeper checks; beginning with the May 2026 PowerShell releases the
  PKG is notarized and signed by Microsoft and is the preferred macOS
  installation method.
- **detail**：The old cask was removed and replaced by a community Homebrew
  formula; PKG is now preferred for most users. Other supported methods:
  .NET global tool (for developers with the .NET SDK), binary archive (advanced
  users who need control over the installation), and Homebrew (alternate
  method). Current LTS is PowerShell 7.6. The old Gatekeeper/`xattr` workaround
  is no longer needed for May 2026+ PKG packages.
- **sources**：
  - issue #26061 的 root-cause/cask 评论（历史上下文）
  - 官方文档 [Install PowerShell 7 on macOS](https://learn.microsoft.com/en-us/powershell/scripting/install/install-powershell-on-macos?view=powershell-7.6#choose-an-installation-method)

> 这会引入本库第一条 Microsoft Learn 文档 source。`docs/DESIGN.md` 3.5.1
> 已明确“官方产品文档可作为高置信来源”，并要求：记录至少保留一条本 issue/
> 评论/PR source，文档只补充当前状态，`confidence_reason` 写明具体章节与版本。

## B. 已改写（不删除）

`PS-24435-2` 已改写：

| record | 问题 | 建议 |
|---|---|---|
| `PS-24435-2` | SentinelOne 修复有效，但 fallback 是 downgrade 7.4.7 | 保留“升级 SentinelOne 到 24.1.5.277+”作为唯一修复；删除 downgrade 7.4.7 和 winget pin/降级步骤 |

`PS-24435-1` 的 root cause 和 `PS-24435-3` 的排查步骤保留；`#24878` 作为
duplicate 删除。为了让 `#24435` 的标题仍然能被“7.4.7 升级到 7.5.0 后崩溃”
检索到，建议在 `PS-24435-1` 的 `summary` 开头补一句该升级场景。

## C. 保留（有解释价值/仍适用）

**结论：C 节全部保留，不做删除/合并。** 需要标注版本时只加一句最短说明
（例如“7.4-era; retained for historical context”），不写长段背景。

- `PS-25541-2`：容器 `getfilesiginforedist.dll` 问题仍覆盖 7.6.2，7.6 尚未
  EOL；保留。
- `PS-26756-1`：tar.gz 解压后的 `pwsh.dll` 权限/symlink 是可复用的安装排障，
  不应仅因 7.4 EOL 删除；保留并补版本说明。
- `PS-20843-1`：SDK/EF Core 依赖 pin 对仍维护旧 SDK 组合的项目有兼容性参考
  价值；保留并标注 7.4/.NET 8 已 EOL，不作为当前推荐。
- `PS-20945-2`、`PS-25259-3`、`PS-26916-1`：分别是 7.2/.NET 6、Windows 7、
  7.0 EOL 的历史结论；它们明确说明了版本边界，保留。
- `PS-10874-1`、`PS-19868-1`、`PS-15403-2`：macOS quarantine、包管理器升级、
  side-by-side 安装脚本；不绑定某个 EOL 版本，保留。
- `PS-20469-2`：openSUSE Tumbleweed 当前仍适用；保留。
- `PS-21010-2`：用 Gentoo ebuild 说明如何从源码构建；不是旧版本安装步骤；
  保留。
- `PS-20210-1`：更新通知设置；当前 7.6.6 仍然有效，7.6.8 才移除该功能；
  保留。
- `PS-24237-2`、`PS-24499-1`、`PS-26325-2`：通用 winget 修复，不依赖旧版本；
  保留。
- `PS-26577-2`：升级 PSReadLine 2.4.5，仍可能适用于当前环境；保留。
- `PS-25261-1`：winget pin LTS 的通用方法仍然有效；按用户决定不做改动。
- `PS-14096-2`：7.1 的 Add-Type 历史 workaround；按用户决定保留，不做改动。
- `PS-27092-1`、`PS-27337-1`、`PS-28298-2`、`PS-28446-2`：7.6/7.7 当前
  安装问题；保留。

## D. 保持现状，不清理

以下记录按用户决定**不删除、不改写**，保持当前内容：

| record | 说明 |
|---|---|
| `PS-21604-1` | 7.4 multipart/Latin1 绕法；保留现状 |
| `PS-25250-1` | 7.5.0 MSI error 2755 的 `.exe` fallback；保留现状 |
| `PS-27904-1` | 7.4 EOL 与 7.6 LTS 的 answer；保留现状 |

## E. 本次高置信范围之外（未动）

`#25865` 还留下两条不在 high-confidence 审计范围的旧 Debian 13 workaround：

- `PS-25865-4`：low confidence；从 Debian/第三方镜像手动装旧 libicu，未获报告者确认，且第三方包有风险。
- `PS-25865-5`：medium confidence；用 Snap 安装 7.5.4，7.5 已 EOL，属于同一旧版本安装绕法。

它们与本轮已删的 `PS-25865-2/-3` 属于同一类，**已在第二轮删除**；`PS-25865-1`
root cause 保留。

## 结论

- **已删除 11 条**：`PS-20803-2`、`PS-21385-1`、`PS-21548-2`、
  `PS-23827-2`、`PS-25865-2`、`PS-25865-3`、`PS-20685-2`、`PS-21073-1`、
  `PS-21073-2`、`PS-24878-1`、`PS-24878-2`。
  - `#20685` 只保留 `PS-20685-1` root cause。
  - `#21073` 整 issue 删除：7.4.1 回归已由 PR #21393 修复。
  - `#24878` 整 issue 删除：duplicate of #24435；#24435 保留 root cause +
    troubleshooting，并在 summary 补“7.4.7 → 7.5.0 升级后崩溃”的症状。
- **已合并 1 组**：`#26061` 的 3 条记录合并为 1 条 `PS-26061-1`
  （`answer` / `resolved`，保留 root cause + 当前 macOS 安装方式）；删除
  `PS-26061-2/-3`。
- **已改写 1 条**：`PS-24435-2`，只保留升级 SentinelOne，删除 downgrade
  7.4.7 的信息。
- `PS-25261-1`、`PS-14096-2` 按用户决定保持不变。
- **C 节全部保留**；需要版本说明时只写一句短注。
- **D 节保持现状**：`PS-21604-1`、`PS-25250-1`、`PS-27904-1` 不删除、不改写。
- **保留**：`PS-26756-1`、`PS-20843-1`（复核后从删除清单移出），以及 C 节其余
  记录。
- 其余高置信 workaround 暂不动；没有发现高置信度的 RHEL 7/CentOS 7 安装
  workaround。
- **执行状态（2026-12-05）**：A 节 11 条已按 `scripts/prune_records.py` 删除；
  第一轮 KB 2,043 → 2,032；第二轮（#25865/#26061）后 **2,028**（issues 1,313）。
  `PS-26061-1` 已合并改写、`PS-24435-2` 已改写；C/D 按决定保持。

