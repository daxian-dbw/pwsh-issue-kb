# PowerShell issue 知识库 · 第一阶段采集报告（MVP）

采集时间：2026-11-27（美西）。仓库：`PowerShell/PowerShell`。
范围：3 年内已关闭的 issue（`closed:>2023-11-26`，即关闭于 2023-11-27 至 2026-11-26），不含 PR。
方法：只抓 `github.com` HTML 页面，**全程未调用 `api.github.com`**（匿名调用已被共享出口 IP 限流 403；脚本内 `api.github.com` 仅出现在注释中）。
脚本：`scripts/fetch_issues.py`（标准库 + `requests`，无重型依赖；请求间隔 1.5–2.0 秒、浏览器 UA、失败重试 3 次、每页/每条写盘 checkpoint，遇 429/403 立即停下保存进度并以退出码 2 退出）。

## 1. 结果总览

| 项目 | 数量 |
|---|---|
| 索引总数（全量，已关闭 issue） | **1627**，与 GitHub 搜索 `totalCount=1627` 完全吻合 |
| 详情样本数（评论数前 150） | **150**，解析成功 150，失败 0 |
| 样本评论覆盖 | 2888 / 3899 条（**74.1%**），76/150 个 issue 评论全覆盖 |
| 样本正文 | 150/150 非空；评论中 maintainer 发言 602 条 |
| 限流/封禁 | 全程未遇到 429/403 |

## 2. 全量索引：`data/issues_index.json`（1627 条，按 number 升序）

字段：`number, title, labels, author, state, state_reason, created_at, updated_at, closed_at, comment_count, comment_count_raw, url`。
关闭时间覆盖 2023-11-27T05:50:25Z 至 2026-11-25T14:44:21Z，issue 号 1218–28511；`closed_at` 缺失 0 条；`state_reason` 分布：COMPLETED 1480、NOT_PLANNED 90、DUPLICATE 57。
高频标签：Issue-Enhancement 362、Resolution-No Activity 269、Resolution-Answered 239、WG-Cmdlets 194、WG-Reviewed 186；311 条 issue 无标签。
评论数分布：0 条评论 46 个，≥10 条 348 个，≥15 条 172 个，最高 135 条（#20750）。

### 关键发现：GitHub 搜索有 1000 条上限，必须按日期分段

单次全量查询只返回前 1000 条（第 41 页为空），缺的是最早关闭的 627 条。解决办法是按关闭日期切成 5 段，每段 `totalCount` 均 <1000，五段之和恰好等于 1627：

| 关闭日期段 | 条数 |
|---|---|
| 2023-11-27..2024-04-09 | 342 |
| 2024-04-10..2024-12-31 | 431 |
| 2025-01-01..2025-06-30 | 235 |
| 2025-07-01..2025-12-31 | 269 |
| 2026-01-01..2026-11-26 | 350 |
| **合计** | **1627** |

脚本已支持 `--query` 指定任意查询、按查询分 checkpoint，写盘时与已有索引按 number 去重合并。另外两个实测细节已写入脚本注释：`pageInfo.totalPages=40` 与 `totalCount=1627` 自相矛盾（1627/25≈66 页），翻页以“结果为空”为准；列表 payload 里 `commentCount` 为 null 的 issue 实测为 0 条评论（全量索引中 46 条），已按 0 处理并保留 `comment_count_raw` 原值。

## 3. 详情样本：`data/issues_raw_sample.json`（150 条）

选取规则：按 `comment_count` 从高到低取前 150（门槛 ≥15 条评论；前 5 名：#20750 135 条、#3232 106 条、#19536 67 条、#24435 66 条、#11599 64 条；150 个样本评论总数 3899 条）。
字段：`number, title, state, state_reason, author, created_at, updated_at, closed_at, labels, body, body_source, total_comments, comments_extracted, timeline_total_count, timeline_has_next_page, timeline_fully_covered, timeline_windows_merged, comments[], closed_by_pr, linked_prs, url`。
评论字段：`author, author_association, is_maintainer, created_at, url, body`。

解析成功率 **150/150（100%），失败 0**。其中：正文 150/150 非空（正文总计约 40.6 万字符，评论总计约 179.9 万字符）；有标签 143/150；能解析到关闭 PR（`closed_by_pr`）35/150。

## 4. 解析问题与已知缺口

1. **评论中间段缺失（最主要缺口）。** 详情页初始 HTML 只内嵌时间线的前后两个窗口：`timelineItems`（前约 15 个事件）+ `backTimelineItems`（后约 16 个事件），两者基本不重叠。只取前者时评论覆盖率仅 43.6%（1700/3899）；合并双窗口后提升到 **74.1%（2888/3899）**，76/150 个 issue 全覆盖。剩余 74 个 issue 共缺 1011 条中间评论，集中在长讨论串：#20750 缺 109 条、#3232 缺 96 条、#11599 缺 45 条、#19536 缺 44 条、#10983 缺 43 条。样本中每条记录都用 `timeline_fully_covered` 标明是否全覆盖、`timeline_has_next_page` 标明前窗口是否分页（该字段为 True 不等于数据缺失，以 `timeline_fully_covered` 为准）。补齐中间评论需要带身份的 GraphQL 游标分页（不在本次匿名采集范围内）；知识抽取阶段应把“中间评论缺失”当作已知不完整来处理，长串 issue 的结论尤其要谨慎。
2. **`linked_prs` 全为空。** 详情 payload 的 `linkedPullRequests.nodes` 在 150 个样本里恒为空，而 `closedByPullRequestsReferences` 能解析到关闭 PR（35/150）。关联 PR 的交叉引用可能藏在时间线事件（CrossReferencedEvent）里，本次未抽取；如需关联 PR 图谱，需另行解析时间线事件或走 API。
3. **`is_maintainer` 是尽力判断。** 依据评论的 `authorAssociation`（`OWNER/MEMBER/COLLABORATOR` 判为 maintainer），不是成员名单核对；样本中 602/2888 条评论被标为 maintainer 发言。
4. **正文是 Markdown 原文，不是 HTML 转换。** 详情 payload 直接提供 `body` Markdown（150/150 均为此来源，`body_source=markdown`），代码块标记天然保留；`bodyHTML` 转纯文本只作为 `body` 为空时的回退路径，本次未触发。
5. **样本有偏。** 前 150 按评论数取，偏向争议大、讨论长的 issue，不代表 1627 条的整体分布；做 duplicate 检测评估时不要只用这个样本当测试集。

## 5. 文件清单

| 文件 | 内容 | 大小 |
|---|---|---|
| `scripts/fetch_issues.py` | 采集脚本（含 index / details / reparse 三种模式） | — |
| `data/issues_index.json` | 全量索引 1627 条 | 878 KB |
| `data/issues_raw_sample.json` | 详情样本 150 条 | 3.1 MB |
| `data/checkpoint_index*.json` | 各查询分段 checkpoint（6 个：1 个全量查询 + 5 个日期段） | — |
| `data/checkpoint_details.json` | 详情 checkpoint（已完成 150 个） | 3.2 MB |
| `raw/` | 原始 HTML：113 个列表页 + 150 个 issue 详情页 | 103 MB |
| `data/fetch_report.md` | 本报告 | — |

## 6. 续跑剩余 1477 个详情的方法

详情按评论数排序取，样本已覆盖第 1–150 名，剩余为第 151–1627 名（1477 个）。直接在 `~/workspace/powershell-kb` 下跑：

```bash
cd ~/workspace/powershell-kb
python3 scripts/fetch_issues.py details --limit 1477 --offset 150
```

说明：

- 该命令断点续跑：已完成的号会被跳过，中途被 429/403 打断也会保存进度，重复跑同一条命令即可继续；完成后 `data/issues_raw_sample.json` 会变成 1627 条全量详情（文件名仍为 sample，届时可改名）。
- 耗时估算：本次 150 条用时约 10 分钟（约 4 秒/条，含 1.5–2 秒请求间隔），1477 条约需 **1.5–2 小时**，建议后台跑或分批跑（例如每次 `--limit 300`，offset 依次取 150 / 450 / 750 / 1050 / 1350）。
- 长串 issue 的中间评论缺失问题在全量阶段依然存在（见第 4 节第 1 条），续跑不会自动补齐；如需补齐，需另做带身份的 GraphQL 游标分页采集。
- 如解析逻辑有改动，无需重新请求网络，用已存 `raw/` 重算即可：`python3 scripts/fetch_issues.py reparse`。
