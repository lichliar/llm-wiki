# 画布创建（create_canvas.py）

创建 Obsidian Canvas 文件，用于可视化概念关系。

## 使用方法

```bash
python3 scripts/create_canvas.py concept-map <output.canvas>
```

从标准输入读取概念和关系数据，生成 `.canvas` 文件。

## 方案 A：使用 create_canvas.py（推荐）

1. 分析概念之间的关系
2. 构建节点和边的数据结构
3. 调用 `create_canvas.py` 生成 `.canvas` 文件
4. 保存到 `outputs/` 或对应领域目录

## 方案 B：调用 obsidian skill

- 如果需要进行复杂的画布操作（如移动节点、更新链接）
- 使用 `obsidian-cli` 命令操作画布文件

## 画布内容类型

- **概念图谱** - 展示概念之间的关联关系
- **知识体系图** - 层级结构的知识分类
- **时间线** - 概念或事件的时间发展
- **流程图** - 工作流程或决策路径

## 示例：创建概念图谱画布

```python
# 准备概念和关系数据
concepts = [
    {"name": "第四代住宅", "file": "architecture/concepts/第四代住宅.md"},
    {"name": "得房率", "file": "architecture/concepts/得房率.md"},
    {"name": "赠送面积", "file": "architecture/concepts/赠送面积.md"}
]

relationships = [
    {"from": "第四代住宅", "to": "得房率"},
    {"from": "得房率", "to": "赠送面积"}
]

# 生成画布
create_canvas.create_concept_map(concepts, relationships, "outputs/住宅概念图谱.canvas")
```
