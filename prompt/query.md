# 查询（Query）

## Wiki-First

1. 先在 `wiki_dir` 内搜索核心概念（grep/glob 或 harness 自带搜索）；未命中再读根与相关领域 `index.md` 浏览查找。
2. 命中 → 基于 wiki 页面回答并引用页面链接；禁止用通用知识替代已有页面，禁止不查 wiki 直接回答。
3. 未命中 → 正常回答，末尾标注："wiki 未收录此内容，建议摄入 `<领域>/sources/`"；并在 `log.md` 追加 `* **query-miss**: <主题>`，供 lint 的数据缺口分析使用。

## 归档有价值的回答

对比表、综述、新发现的关联等，不停留在对话里：

1. 存 `outputs/<主题>.md`（frontmatter 带 `type: Output` 与 `generated`），请用户审阅。
2. 确认后并入相关 concept/entity 页（含反向链接），更新 `index.md`，`log.md` 追加记录。
