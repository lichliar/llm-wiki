#!/usr/bin/env python3
"""
LLM-Wiki 画布创建工具
创建 Obsidian Canvas 文件（.canvas）
"""

import sys
import json
from pathlib import Path
from datetime import datetime

def create_canvas(nodes, edges, output_path, title="知识图谱"):
    """
    创建 Obsidian Canvas 文件
    
    参数:
        nodes: 节点列表，每个节点包含 id, x, y, width, height, label, file(可选)
        edges: 边列表，每个边包含 fromNode, toNode
        output_path: 输出文件路径
        title: 画布标题
    """
    canvas_data = {
        "nodes": [],
        "edges": []
    }
    
    # 添加节点
    for node in nodes:
        node_data = {
            "id": node['id'],
            "type": "file" if 'file' in node else "text",
            "x": node.get('x', 0),
            "y": node.get('y', 0),
            "width": node.get('width', 300),
            "height": node.get('height', 200)
        }
        
        if 'file' in node:
            node_data['file'] = node['file']
        else:
            node_data['text'] = node.get('label', '')
        
        canvas_data['nodes'].append(node_data)
    
    # 添加边
    for edge in edges:
        canvas_data['edges'].append({
            "id": f"{edge['fromNode']}-{edge['toNode']}",
            "fromNode": edge['fromNode'],
            "toNode": edge['toNode']
        })
    
    # 保存画布文件
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(canvas_data, f, ensure_ascii=False, indent=2)
    
    print(f"画布已创建：{output_path}")
    return output_path

def create_concept_map(concepts, relationships, output_path):
    """
    从概念和关系创建概念图谱画布
    
    参数:
        concepts: 概念列表，每个概念包含 name, file(可选)
        relationships: 关系列表，每个关系包含 from, to
        output_path: 输出路径
    """
    nodes = []
    edges = []
    
    # 布局参数
    x_start = -400
    y_start = -300
    x_step = 400
    y_step = 250
    
    # 创建节点
    for i, concept in enumerate(concepts):
        row = i // 3
        col = i % 3
        
        node = {
            'id': concept['name'],
            'x': x_start + col * x_step,
            'y': y_start + row * y_step,
            'width': 280,
            'height': 180,
            'label': concept['name']
        }
        
        if 'file' in concept:
            node['file'] = concept['file']
        
        nodes.append(node)
    
    # 创建边
    for rel in relationships:
        edges.append({
            'fromNode': rel['from'],
            'toNode': rel['to']
        })
    
    return create_canvas(nodes, edges, output_path, "概念图谱")

def main():
    if len(sys.argv) < 3:
        print("用法: python3 create_canvas.py <mode> <output_path>")
        print("模式:")
        print("  concept-map  - 创建概念图谱（从标准输入读取概念和关系）")
        print("示例:")
        print('  echo \'{"concepts": [...], "relationships": [...]}\' | python3 create_canvas.py concept-map output.canvas')
        sys.exit(1)
    
    mode = sys.argv[1]
    output_path = sys.argv[2]
    
    if mode == 'concept-map':
        # 从标准输入读取 JSON 数据
        import sys
        data = json.load(sys.stdin)
        create_concept_map(
            data.get('concepts', []),
            data.get('relationships', []),
            output_path
        )
    else:
        print(f"错误：不支持的模式 {mode}")
        sys.exit(1)

if __name__ == '__main__':
    main()
