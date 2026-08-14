# Entity 页面格式

实体页描述人、组织、项目等具体对象。"时间线"区块同时承担反向链接的职责：凡他页提及本实体，都要在此补一条记录。

```markdown
---
type: Entity
title: 实体名
description: 一句话说明
tags: [人物]                             # 或 组织、项目 等
aliases: [english-name]                  # 可选
generated: { by: <harness>/<model>, at: 2026-08-14T10:00:00Z }
sources:
  - id: src-a
    resource: ../sources/来源a.md
    title: 来源 A
---

# 实体名

## 基本信息
……[^src-a]

## 时间线

- **YYYY-MM-DD** | 事件摘要 — 相关链接或上下文
- **YYYY-MM-DD** | 被 [某页面](../sources/某页面.md) 提及 — 简要上下文

## 相关页面

- [相关概念](../concepts/相关概念.md)
- [相关资料](../sources/相关资料.md)

[^src-a]: 来源 A
```
