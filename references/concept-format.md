# Concept 页面格式

概念页沉淀跨来源的综合认知。它随新来源的摄入不断修订，`sources` 记录它综合了哪些资料。

```markdown
---
type: Concept
title: 概念名
description: 一句话定义
tags: [标签1, 标签2]
status: stable                           # draft | stable | deprecated
stale_after: 2026-12-31                  # 可选：过期日期
aliases: [english-name]                  # 可选：外文名/别名
generated: { by: <harness>/<model>, at: 2026-08-14T10:00:00Z }
verified: { by: human:<id>, at: 2026-08-15T09:00:00Z }   # 可选：确认记录
sources:
  - id: src-a
    resource: ../sources/来源a.md        # 可指向 wiki 内页面或外部 URL
    title: 来源 A
---

# 概念名

## 定义
……[^src-a]

## 要点
- ……

## 参考
- [来源 A](../sources/来源a.md)

[^src-a]: 来源 A
```

