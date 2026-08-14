# 健康检查（Lint）

原则：确定性检查交给脚本，判断性检查收割已有记录——不做全量阅读。

1. **先跑脚本**（仅脚本不可用时才手工检查对应项）：
   - `python3 scripts/lint_wiki.py --wiki-root <wiki_dir>`：孤立页面、缺失实体、已记录矛盾的汇总、概念多重定义、过期页面（`stale_after`）、OKF §11 合规（缺 frontmatter / 缺 `type`）；
   - `python3 scripts/check_broken_links.py --wiki-root <wiki_dir>`：损坏链接。
2. **判断性检查**（收割已有记录，不泛读）：
   - 矛盾：以脚本汇总和来源页"矛盾与分歧"区块为底，只对新可疑交叉点抽查原文比对；
   - 摄入后未同步：对照 `log.md` 近期 ingest 记录，检查相关页面是否漏更新；
   - 数据缺口：汇总 `log.md` 中的 query-miss 记录，据此建议补充来源，不凭空猜测。
3. 输出 `outputs/lint-report.md`（问题清单 + 修复建议）。
4. 用户确认后修复；更新受影响页的 `generated.at`，`log.md` 追加 lint 记录。
