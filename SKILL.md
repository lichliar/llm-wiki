---
name: llm-wiki
description: 维护一个 OKF v0.2 格式、由 agent 持续写作的 markdown 知识库（wiki）。触发：摄入（"存到 wiki"、"摄入资料"、"整理进知识库"、"ingest to wiki"）、查询（"查 wiki"、"wiki 里关于…"、"知识库里有没有"）、健康检查（"整理 wiki"、"wiki 健康检查"、"lint wiki"）。用户分享 URL、粘贴长文本或上传文件时，主动询问是否摄入。
---

# LLM-Wiki

把资料编译进结构化、互链的 markdown 知识库并持续维护，而非每次查询重新检索。三层：`raw/`（原始素材，只读）→ `wiki/`（agent 全权写作，OKF v0.2 格式）→ 本 skill（schema/维护规则）。

仅依赖通用的文件读写与搜索能力，与具体 harness 无关。

## 初始化

无 `config.json` 时，询问用户 `wiki_dir`（wiki 目录）和 `raw_dir`（素材目录）并写入，格式见 `config.example.json`；已存在则直接读取。模糊指令（如"调整 llm-wiki"）先确认指本 skill 还是 wiki 知识库。

`wiki_dir` 已有内容时，不得强加默认结构：扫描现有目录布局，与用户确认归档约定（哪类页面放哪里），以一句话记入 `config.json` 的 `layout` 字段，之后摄入按此归档。

## 目录结构

wiki = OKF bundle。OKF 不规定目录布局（§3）——合规只要求页面带 frontmatter 和 `type`（§11），页面类型由 `type` 字段区分，与目录名无关。领域为子目录，按需创建。

新建 wiki 的默认约定（已有结构的 wiki 沿用其自身结构，按 `layout` 归档）：

```
<wiki_dir>/
  index.md            # 总索引，frontmatter 含 okf_version: "0.2"
  log.md              # 全局日志，只追加
  <领域>/             # index.md, log.md(可选), sources/, concepts/, entities/
  outputs/            # 查询产出与检查报告暂存
```

**嵌套 bundle**：OKF 无必需文件，满足 §11 的目录即是 bundle——因此每个含 `index.md` 的领域目录自身也是一个可单独分发的 bundle。为此：每个领域目录都建 `index.md`；链接一律用相对路径且优先限于本目录内；跨目录链接合法，但子 bundle 独立分发时目标不在包内，会成为断链（§6.1 允许断链，消费者必须容忍）。

**索引层级（最多三级）**：

- 一级：根 `index.md`（总索引）——只链接各子文件夹的 `index.md`，附一句话说明其收录范围；不直接堆放具体文章条目。
- 二级：领域/子文件夹 `index.md`——若其下还有含页面的子分类目录，同样只链接三级 `index.md`；否则直接列本目录（含更深散页）的文章条目。
- 三级：子分类 `index.md`——最末级索引，列具体文章条目；其下更深目录中的文章也归此级列出（用相对路径）。

原则：文章条目只出现在离它最近的末级 index，上级 index 只链下级 index，避免根索引随库膨胀。新建含页面的子目录时同步建 `index.md` 并在父 index 追加链接；尚无页面的目录不必建 index（断链合法）。

## 页面格式（OKF v0.2）

页面 = YAML frontmatter + markdown 正文。`type` 唯一必填：

```yaml
---
type: Source | Concept | Entity | Output | ...
title: ...
description: 一句话摘要                      # index.md 条目用
tags: [...]
status: draft | stable | deprecated         # 缺省 stable
stale_after: YYYY-MM-DD                     # 可选
aliases: [...]                              # 可选，外文名/别名
generated: { by: <harness>/<model>, at: <ISO 8601> }
verified: { by: human:<id>, at: <ISO 8601> }        # 可选
sources:
  - { id: xxx, resource: <URL|相对路径>, title: ... }
---
```

模板：`references/source-format.md`、`concept-format.md`、`entity-format.md`。

- 事实溯源：脚注 `[^id]` ↔ `sources[].id`。
- 链接：相对路径 markdown 链接，如 `[文本](../concepts/x.md)`。断链合法（代表未写作的知识）。
- 保留文件名：`index.md`、`log.md` 在任何层级不作概念页。

## 铁律

1. raw/ 只读；wiki 页面不链接 raw/ 文件，出处记 `sources[].resource`。页面需要的图片复制进 wiki（如 `<领域>/assets/`）后用相对路径引用。
2. 优先更新已有页面，禁建重复或近似主题页。
3. 不确定的内容标「待补充」，不写成确定结论。
4. 不删页面；废弃改 `status: deprecated`。
5. `index.md` / `log.md` 只追加，不整体覆盖。
6. 反向链接：A 页提及实体 B，须在 B 页补提及记录。
7. 输出全部为 Markdown；外文资料翻译成用户语言。

## 工作流

按需读取对应文件：

| 意图 | 文件 |
|------|------|
| 摄入 | `prompt/ingest.md` |
| 查询 | `prompt/query.md` |
| 健康检查 | `prompt/lint.md` |
| 可视化（图表/画布/图谱） | `prompt/visualization/` |

## index.md / log.md 格式

- index.md 文章条目（仅末级 index）：`* [标题](相对路径.md) - 取自 description 的一句话`
- index.md 子索引条目（指向下级 index.md）：`* [标题](子目录/index.md) - 一句话说明收录范围`
- log.md：`## YYYY-MM-DD` 日期分组、最新在上，条目如 `* **ingest**: 摄入 [X](...)，更新 3 页`

## 辅助脚本（可选）

`scripts/`：`lint_wiki.py`（健康检查）、`check_broken_links.py` / `fix_broken_links.py`、`build_graph.py`（图谱）、`stats.sh`。wiki 定位优先级：`--wiki-root` 参数 > `WIKI_ROOT` 环境变量 > `config.json`。无脚本环境时按工作流手工执行。
