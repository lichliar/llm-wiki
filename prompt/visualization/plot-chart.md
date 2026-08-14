# 图表绘制（plot_chart.py）

使用 matplotlib 绘制数据图表。

## 使用方法

```bash
python3 scripts/plot_chart.py <chart_type> <data_file> <output_path> [title]
```

## 支持图表类型

- `bar` - 柱状图
- `line` - 折线图
- `pie` - 饼图
- `scatter` - 散点图

## 数据格式

**JSON:**
```json
{"labels": ["A", "B"], "values": [10, 20]}
```

**CSV:**
- 第一列：标签
- 第二列：数值

## 工作流程

1. **提取数据** - 从 wiki 概念页面中提取结构化数据
2. **保存数据** - 保存为 JSON 或 CSV 格式到临时目录
3. **绘制图表** - 调用 `plot_chart.py` 生成 PNG 图片
4. **插入文档** - 将图片插入到 obsidian 文档中（使用标准 markdown 图片语法）
