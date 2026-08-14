#!/usr/bin/env python3
"""
LLM-Wiki 图表绘制工具
基于 matplotlib 绘制数据图表
"""

import sys
import json
import csv
import matplotlib.pyplot as plt
import matplotlib
from pathlib import Path

# 设置中文字体
matplotlib.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False

def load_data(data_file):
    """加载数据文件（支持 JSON 和 CSV）"""
    file_path = Path(data_file)
    
    if not file_path.exists():
        print(f"错误：文件不存在 {data_file}")
        sys.exit(1)
    
    suffix = file_path.suffix.lower()
    
    if suffix == '.json':
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    elif suffix == '.csv':
        data = {'labels': [], 'values': []}
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            header = next(reader, None)
            for row in reader:
                if len(row) >= 2:
                    data['labels'].append(row[0])
                    data['values'].append(float(row[1]))
        return data
    else:
        print(f"错误：不支持的文件格式 {suffix}")
        sys.exit(1)

def plot_bar(data, output_path, title=""):
    """绘制柱状图"""
    labels = data.get('labels', [])
    values = data.get('values', [])
    
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(labels, values, color='steelblue', alpha=0.8)
    
    # 添加数值标签
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.1f}',
                ha='center', va='bottom', fontsize=9)
    
    ax.set_xlabel('类别', fontsize=12)
    ax.set_ylabel('数值', fontsize=12)
    ax.set_title(title or '柱状图', fontsize=14, fontweight='bold')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"图表已保存：{output_path}")

def plot_line(data, output_path, title=""):
    """绘制折线图"""
    labels = data.get('labels', [])
    values = data.get('values', [])
    
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(labels, values, marker='o', linewidth=2, markersize=6, color='steelblue')
    
    ax.set_xlabel('类别', fontsize=12)
    ax.set_ylabel('数值', fontsize=12)
    ax.set_title(title or '折线图', fontsize=14, fontweight='bold')
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"图表已保存：{output_path}")

def plot_pie(data, output_path, title=""):
    """绘制饼图"""
    labels = data.get('labels', [])
    values = data.get('values', [])
    
    fig, ax = plt.subplots(figsize=(8, 8))
    colors = plt.cm.Set3(range(len(labels)))
    
    wedges, texts, autotexts = ax.pie(values, labels=labels, autopct='%1.1f%%',
                                       colors=colors, startangle=90)
    
    ax.set_title(title or '饼图', fontsize=14, fontweight='bold')
    plt.tight_layout()
    
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"图表已保存：{output_path}")

def plot_scatter(data, output_path, title=""):
    """绘制散点图"""
    x_values = data.get('x', [])
    y_values = data.get('y', [])
    labels = data.get('labels', [])
    
    fig, ax = plt.subplots(figsize=(10, 6))
    scatter = ax.scatter(x_values, y_values, s=100, alpha=0.6, c='steelblue')
    
    # 添加标签
    for i, label in enumerate(labels):
        ax.annotate(label, (x_values[i], y_values[i]), 
                   xytext=(5, 5), textcoords='offset points', fontsize=8)
    
    ax.set_xlabel('X 轴', fontsize=12)
    ax.set_ylabel('Y 轴', fontsize=12)
    ax.set_title(title or '散点图', fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"图表已保存：{output_path}")

def main():
    if len(sys.argv) < 4:
        print("用法: python3 plot_chart.py <chart_type> <data_file> <output_path>")
        print("图表类型: bar, line, pie, scatter")
        print("数据格式: JSON 或 CSV")
        sys.exit(1)
    
    chart_type = sys.argv[1]
    data_file = sys.argv[2]
    output_path = sys.argv[3]
    title = sys.argv[4] if len(sys.argv) > 4 else ""
    
    # 加载数据
    data = load_data(data_file)
    
    # 根据类型绘制图表
    plotters = {
        'bar': plot_bar,
        'line': plot_line,
        'pie': plot_pie,
        'scatter': plot_scatter
    }
    
    if chart_type not in plotters:
        print(f"错误：不支持的图表类型 {chart_type}")
        print(f"支持的类型: {', '.join(plotters.keys())}")
        sys.exit(1)
    
    plotters[chart_type](data, output_path, title)

if __name__ == '__main__':
    main()
