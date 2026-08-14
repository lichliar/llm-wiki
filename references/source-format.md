# Source 页面格式

一份外部资料（文章、论文、会议纪要等）在 wiki 中的摘要页。原始出处记入 frontmatter 的 `sources`，正文事实用脚注溯源。

```markdown
---
type: Source
title: 资料标题
description: 一句话概括资料核心内容
tags: [标签1, 标签2]
generated: { by: <harness>/<model>, at: 2026-08-14T10:00:00Z }
sources:
  - id: origin
    resource: https://example.com/article   # 原始出处：URL 或 raw/ 的相对路径
    title: 原始资料标题
---

# 资料标题

## 摘要
2-4 句话概括资料核心内容。[^origin]

## 关键声明
- 声明 1：资料中的核心观点或立场
- 声明 2：重要的论断或发现
- 声明 3：关键的数据或事实

## 关键引用
> "原文引用内容" —— 上下文说明

## 提取的概念
- [概念名](../concepts/概念名.md)

## 关联实体
- [实体名](../entities/实体名.md)

## 关联来源
- [其他来源](../sources/其他来源.md) —— 关联说明

## 矛盾与分歧
- 与 [其他概念](../concepts/其他概念.md) 矛盾：具体分歧点
- 与 [其他来源](../sources/其他来源.md) 不一致：差异说明

[^origin]: 原始资料标题
```
