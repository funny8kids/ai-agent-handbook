---
tags: [index, freshness]
type: index
status: published
updated: 2026-12-22
review_by: 2027-03-22
---

# 内容时效与复核

这本手册不再维护逐轮公开的「更新日志」，改用**可执行的时效承诺**：每个已发布页面在 frontmatter 里带一个 `review_by` 复核截止日；数据截点是 **2026-12-22**。到期不更新，`tools/checks/check_freshness.py` 会直接判红，阻止继续把旧知识当新知识发布。

## 时间期限

| 层级 | 覆盖范围 | 最长有效期 | 本轮截止日 |
|---|---|---|---|
| **快变前沿** | 首页、2026 前沿章、MCP / A2A 协议页、本页 | 90 天 | **2027-03-22** |
| **生态与工具** | 工具协议、框架、应用案例、资源库、AI 基础设施 | 180 天 | **2027-06-20** |
| **稳定基础** | 其余原理、工程、实验、面试、术语与模板页 | 365 天 | **2027-12-22** |

**当前有效期的硬期限：内容有效期至 2027-03-22。** 这不是建议阅读日期，而是自动检查的到期日：到期后必须先核对模型、价格、协议版本和一手来源，再更新页面与 `review_by`；只改日期不动内容不算复核。

## 到期后怎么迭代

1. 跑 `python3 tools/checks/check_freshness.py`，看哪些页面进入 `EXPIRED`（已过期）或 `DUE-SOON`（14 天内到期）。
2. 按页面「参考资料」逐条回查一手来源；前沿页重点核对模型名、价格、上下文窗口、协议版本和系统卡结论。
3. 更新正文与 `updated:`，把该页 `review_by:` 顺延到复核日之后的新期限；然后重跑 `check_freshness.py`、结构轴与链接轴。
4. `review_by` 不得小于或等于 `updated`，也不得超过所属层级的最长有效期；不能靠把日期一次性推远来绕过复核。

## 自动检查 · CI

- 工作流：`.github/workflows/freshness.yml`，支持 GitHub Actions 页面手动 `workflow_dispatch`。
- 定时：每日 **01:00 UTC（北京时间 09:00）** 自动运行 `check_freshness.py --selftest` 与正式检查。
- 失败处理：Actions 运行直接变红并发送 GitHub 失败通知，同时自动创建一个提醒 Issue；若已有打开的同名提醒 Issue，不重复创建。
- 运行摘要会写入 Actions 的 Step Summary，包含页面层级统计、到期数量和 `EXPIRED` 页面列表。

## 为什么删掉更新日志

旧更新日志原本按轮次记录每次改动，后来膨胀成数千行、近 30 MB 的平台渲染页，既拖慢页面又不直接回答读者最关心的问题：**这条信息现在还有效吗？** 删掉更新日志后，导航只保留「内容时效与复核」这一页；读者看每页的 `review_by` 与数据截点，维护者看 `check_freshness.py` 的到期闸门。

## 相关页面

- [总导航](README.md)
- [2026 前沿章](../18-frontier-2026/README.md)
- [2026 Q4 AI 技术雷达](../18-frontier-2026/q4-2026-ai-radar.md)
- [Agent 协议与运行时 2026 Q4](../18-frontier-2026/agent-runtime-protocols-q4-2026.md)
