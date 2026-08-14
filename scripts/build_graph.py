#!/usr/bin/env python3
"""
LLM-Wiki 知识图谱可视化生成器
扫描所有 wiki 页面，提取链接关系，生成交互式图谱
"""

import os
import re
import sys
import json
import argparse
from pathlib import Path
from collections import defaultdict


def resolve_wiki_root(cli_arg=None):
    """按优先级解析 wiki 根目录：命令行参数 > WIKI_ROOT 环境变量 > config.json"""
    if cli_arg:
        return Path(cli_arg)
    env_root = os.environ.get('WIKI_ROOT')
    if env_root:
        return Path(env_root)
    config_file = Path(__file__).resolve().parent.parent / 'config.json'
    if config_file.exists():
        try:
            config = json.loads(config_file.read_text(encoding='utf-8'))
        except (json.JSONDecodeError, OSError):
            config = {}
        wiki_dir = config.get('wiki_dir')
        if wiki_dir:
            wiki_path = Path(wiki_dir)
            # wiki_dir 为相对路径时，若配置了 vault_path 则拼接
            if not wiki_path.is_absolute() and config.get('vault_path'):
                wiki_path = Path(config['vault_path']) / wiki_path
            return wiki_path
    print("错误: 未指定 wiki 根目录。请通过以下任一方式提供：")
    print("  1. 命令行参数 --wiki-root <路径>")
    print("  2. 环境变量 WIKI_ROOT")
    print("  3. skill 根目录 config.json 中的 wiki_dir 键")
    sys.exit(1)

# 颜色配置 - 按类型区分节点
NODE_COLORS = {
    'source': '#FF6B6B',      # 红色 - 资料来源
    'concept': '#4ECDC4',     # 青色 - 概念
    'entity': '#95E1D3',      # 浅绿 - 实体
    'standard': '#F38181',    # 粉红 - 规范
    'synthesis': '#AA96DA',   # 紫色 - 综合
    'index': '#FCBAD3',       # 浅粉 - 索引
    'default': '#FFD93D'      # 黄色 - 默认
}

def extract_wikilinks(content):
    """提取 [[wikilink]] 链接"""
    # 匹配 [[path/to/page|显示文本]] 或 [[path/to/page]]
    pattern = r'\[\[([^\]|]+)(?:\|([^\]]*))?\]\]'
    matches = re.findall(pattern, content)
    return [match[0] for match in matches]

def parse_frontmatter(content):
    """解析 YAML frontmatter"""
    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            fm_text = parts[1]
            fm = {}
            for line in fm_text.strip().split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    fm[key.strip()] = value.strip()
            return fm, parts[2]
    return {}, content

def get_node_type(fm, filepath):
    """根据 frontmatter 和路径确定节点类型"""
    if 'type' in fm:
        return fm['type']
    if 'standards/' in filepath:
        return 'standard'
    if 'sources/' in filepath:
        return 'source'
    if 'concepts/' in filepath:
        return 'concept'
    if 'entities/' in filepath:
        return 'entity'
    if 'index.md' in filepath:
        return 'index'
    return 'default'

def get_node_title(content, filepath):
    """获取节点标题"""
    # 从 frontmatter 或第一个 # 标题获取
    fm, body = parse_frontmatter(content)
    
    # 尝试从文件名获取（中文名 english-name.md 格式）
    filename = Path(filepath).stem
    if ' ' in filename:
        parts = filename.split(' ')
        if len(parts) >= 2:
            return parts[0]
    
    # 从内容中提取第一个 # 标题
    match = re.search(r'^# (.+)$', body, re.MULTILINE)
    if match:
        return match.group(1).strip()
    
    return filename

def build_graph(wiki_root):
    """构建知识图谱"""
    wiki_root = Path(wiki_root)
    nodes = {}
    edges = []
    
    # 扫描所有 markdown 文件
    for md_file in wiki_root.rglob('*.md'):
        rel_path = md_file.relative_to(wiki_root)
        rel_path_str = str(rel_path).replace('.md', '')
        
        try:
            content = md_file.read_text(encoding='utf-8')
        except Exception as e:
            print(f"Warning: Cannot read {md_file}: {e}")
            continue
        
        fm, body = parse_frontmatter(content)
        node_type = get_node_type(fm, str(rel_path))
        title = get_node_title(content, str(rel_path))
        
        # 创建节点
        node_id = str(rel_path).replace('.md', '').replace('/', '_')
        nodes[node_id] = {
            'id': node_id,
            'label': title,
            'path': str(rel_path),
            'type': node_type,
            'color': NODE_COLORS.get(node_type, NODE_COLORS['default']),
            'group': rel_path.parts[0] if rel_path.parts else 'root'
        }
        
        # 提取链接
        links = extract_wikilinks(content)
        for link in links:
            # 规范化链接路径
            link_clean = link.replace('.md', '')
            link_id = link_clean.replace('/', '_')
            edges.append({
                'from': node_id,
                'to': link_id,
                'source_path': str(rel_path),
                'target_path': link_clean + '.md'
            })
    
    return nodes, edges

def detect_communities(nodes, edges):
    """使用简单的连通分量检测社区"""
    # 构建邻接表
    adj = defaultdict(set)
    for edge in edges:
        adj[edge['from']].add(edge['to'])
        adj[edge['to']].add(edge['from'])
    
    # BFS 找连通分量
    visited = set()
    communities = []
    
    for node_id in nodes:
        if node_id not in visited:
            community = []
            queue = [node_id]
            visited.add(node_id)
            
            while queue:
                current = queue.pop(0)
                community.append(current)
                
                for neighbor in adj[current]:
                    if neighbor not in visited:
                        visited.add(neighbor)
                        queue.append(neighbor)
            
            communities.append(community)
    
    return communities

def generate_html(nodes, edges, output_path):
    """生成交互式 HTML 图谱"""
    
    # 社区检测
    communities = detect_communities(nodes, edges)
    community_map = {}
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD', '#98D8C8', '#F7DC6F']
    
    for i, community in enumerate(communities):
        color = colors[i % len(colors)]
        for node_id in community:
            community_map[node_id] = color
    
    # 准备 vis.js 数据
    vis_nodes = []
    for node_id, node in nodes.items():
        vis_nodes.append({
            'id': node_id,
            'label': node['label'],
            'group': node['group'],
            'color': {
                'background': community_map.get(node_id, node['color']),
                'border': node['color'],
                'highlight': {'background': '#FFD93D', 'border': '#FF6B6B'}
            },
            'title': f"Type: {node['type']}<br>Path: {node['path']}",
            'path': node['path']
        })
    
    vis_edges = []
    for edge in edges:
        if edge['from'] in nodes and edge['to'] in nodes:
            vis_edges.append({
                'from': edge['from'],
                'to': edge['to'],
                'arrows': 'to',
                'color': {'color': '#848484', 'highlight': '#FF6B6B'}
            })
    
    html_content = f'''<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>LLM-Wiki 知识图谱</title>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style>
        body {{
            margin: 0;
            padding: 0;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f5f5f5;
        }}
        #header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            text-align: center;
        }}
        #header h1 {{
            margin: 0;
            font-size: 24px;
        }}
        #header p {{
            margin: 10px 0 0 0;
            opacity: 0.9;
        }}
        #controls {{
            background: white;
            padding: 15px 20px;
            border-bottom: 1px solid #e0e0e0;
            display: flex;
            gap: 15px;
            align-items: center;
            flex-wrap: wrap;
        }}
        #controls input {{
            padding: 8px 12px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 14px;
            min-width: 200px;
        }}
        #controls button {{
            padding: 8px 16px;
            border: none;
            border-radius: 4px;
            background: #667eea;
            color: white;
            cursor: pointer;
            font-size: 14px;
        }}
        #controls button:hover {{
            background: #5a6fd6;
        }}
        #legend {{
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
        }}
        .legend-item {{
            display: flex;
            align-items: center;
            gap: 5px;
            font-size: 12px;
            color: #666;
        }}
        .legend-color {{
            width: 12px;
            height: 12px;
            border-radius: 50%;
        }}
        #mynetwork {{
            width: 100%;
            height: calc(100vh - 180px);
            background: white;
        }}
        #info {{
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: white;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            max-width: 300px;
            display: none;
        }}
        #info h3 {{
            margin: 0 0 10px 0;
            font-size: 16px;
        }}
        #info p {{
            margin: 5px 0;
            font-size: 13px;
            color: #666;
        }}
    </style>
</head>
<body>
    <div id="header">
        <h1>🏛️ LLM-Wiki 知识图谱</h1>
        <p>共 {len(nodes)} 个节点，{len(vis_edges)} 条连接</p>
    </div>
    
    <div id="controls">
        <input type="text" id="search" placeholder="🔍 搜索节点...">
        <button onclick="resetZoom()">重置视图</button>
        <button onclick="togglePhysics()">切换物理模拟</button>
        
        <div id="legend">
            <div class="legend-item"><div class="legend-color" style="background:#FF6B6B"></div>资料</div>
            <div class="legend-item"><div class="legend-color" style="background:#4ECDC4"></div>概念</div>
            <div class="legend-item"><div class="legend-color" style="background:#95E1D3"></div>实体</div>
            <div class="legend-item"><div class="legend-color" style="background:#F38181"></div>规范</div>
        </div>
    </div>
    
    <div id="mynetwork"></div>
    
    <div id="info">
        <h3 id="info-title"></h3>
        <p id="info-type"></p>
        <p id="info-path"></p>
    </div>

    <script type="text/javascript">
        var nodes = new vis.DataSet({json.dumps(vis_nodes)});
        var edges = new vis.DataSet({json.dumps(vis_edges)});
        
        var container = document.getElementById('mynetwork');
        var data = {{nodes: nodes, edges: edges}};
        var options = {{
            nodes: {{
                shape: 'dot',
                size: 20,
                font: {{
                    size: 14,
                    face: 'sans-serif',
                    color: '#333'
                }},
                borderWidth: 2,
                shadow: true
            }},
            edges: {{
                width: 1,
                smooth: {{
                    type: 'continuous'
                }},
                arrows: {{
                    to: {{enabled: true, scaleFactor: 0.5}}
                }}
            }},
            physics: {{
                enabled: true,
                barnesHut: {{
                    gravitationalConstant: -8000,
                    springConstant: 0.04,
                    springLength: 150
                }}
            }},
            interaction: {{
                hover: true,
                tooltipDelay: 200,
                hideEdgesOnDrag: true
            }}
        }};
        
        var network = new vis.Network(container, data, options);
        
        // 搜索功能
        document.getElementById('search').addEventListener('input', function(e) {{
            var searchTerm = e.target.value.toLowerCase();
            var allNodes = nodes.get();
            var updateArray = [];
            
            for (var i = 0; i < allNodes.length; i++) {{
                var node = allNodes[i];
                if (searchTerm === '') {{
                    updateArray.push({{id: node.id, hidden: false}});
                }} else if (node.label.toLowerCase().includes(searchTerm)) {{
                    updateArray.push({{id: node.id, hidden: false}});
                }} else {{
                    updateArray.push({{id: node.id, hidden: true}});
                }}
            }}
            nodes.update(updateArray);
        }});
        
        // 点击节点显示详情
        network.on("click", function (params) {{
            if (params.nodes.length > 0) {{
                var nodeId = params.nodes[0];
                var node = nodes.get(nodeId);
                document.getElementById('info-title').textContent = node.label;
                document.getElementById('info-type').textContent = '类型: ' + node.group;
                document.getElementById('info-path').textContent = '路径: ' + node.path;
                document.getElementById('info').style.display = 'block';
            }} else {{
                document.getElementById('info').style.display = 'none';
            }}
        }});
        
        function resetZoom() {{
            network.fit({{
                animation: {{
                    duration: 1000,
                    easingFunction: 'easeInOutQuad'
                }}
            }});
        }}
        
        var physicsEnabled = true;
        function togglePhysics() {{
            physicsEnabled = !physicsEnabled;
            network.setOptions({{physics: {{enabled: physicsEnabled}}}});
        }}
        
        // 初始适配
        network.once("afterDrawing", function() {{
            network.fit();
        }});
    </script>
</body>
</html>'''
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    return len(nodes), len(vis_edges)

def main():
    parser = argparse.ArgumentParser(description='生成 LLM-Wiki 知识图谱')
    parser.add_argument('--wiki-root', default=None,
                        help='Wiki 根目录路径（也可用 WIKI_ROOT 环境变量或 config.json 指定）')
    parser.add_argument('--output', default=None,
                        help='输出 HTML 文件路径（默认 <wiki_root>/graph/graph.html）')
    parser.add_argument('--open', action='store_true',
                        help='生成后自动打开浏览器')
    
    args = parser.parse_args()
    
    wiki_root = resolve_wiki_root(args.wiki_root)
    output = args.output or str(wiki_root / 'graph' / 'graph.html')
    # 确保输出目录存在
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    
    print(f"🔍 扫描 Wiki: {wiki_root}")
    nodes, edges = build_graph(wiki_root)
    
    print(f"📊 发现 {len(nodes)} 个节点，{len(edges)} 条连接")
    
    print(f"🎨 生成图谱: {output}")
    node_count, edge_count = generate_html(nodes, edges, output)
    
    print(f"✅ 完成！共 {node_count} 个节点，{edge_count} 条边")
    
    if args.open:
        import webbrowser
        webbrowser.open(f'file://{output}')

if __name__ == '__main__':
    main()
