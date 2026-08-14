# 知识图谱可视化（build_graph.py）

构建交互式知识图谱，展示 wiki 中的概念关系。

## 使用方法

```bash
# 生成图谱（wiki 根目录通过参数、WIKI_ROOT 环境变量或 config.json 提供）
python3 scripts/build_graph.py --wiki-root <wiki_dir>

# 生成并自动打开浏览器
python3 scripts/build_graph.py --wiki-root <wiki_dir> --open
```

## 输出文件

- `graph/graph.json` - 图谱数据（节点、边、社区）
- `graph/graph.html` - 交互式可视化页面

## 触发条件

以下任一表达：
- "生成知识图谱"、"构建图谱"、"可视化 wiki"
- "查看概念关系"、"wiki 图谱"

## 执行步骤

1. **解析链接** - 扫描所有 wiki 页面，提取页面间的链接（相对路径 markdown 链接及 `[[wikilink]]`）
2. **构建节点** - 每个 wiki 页面作为一个节点（按类型着色）
3. **构建边** - 每个 wikilink 作为一条边（EXTRACTED 类型）
4. **社区检测** - 使用 Louvain 算法自动聚类相关主题
5. **生成可视化** - 输出 `graph/graph.html`（交互式 vis.js 图谱）

## 图谱特性

- **节点颜色** - 按类型区分（source/entity/concept/synthesis）
- **社区聚类** - 自动识别相关主题群组
- **交互功能** - 点击节点查看详情、搜索、缩放、拖拽
- **自包含** - 单 HTML 文件，无需服务器，浏览器直接打开

## 界面功能

- **搜索框** - 快速定位节点
- **图例** - 显示节点类型颜色
- **点击节点** - 查看页面详情和路径
- **拖拽/缩放** - 探索图谱结构
- **社区聚类** - 自动着色显示相关主题组
