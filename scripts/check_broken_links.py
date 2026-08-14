#!/usr/bin/env python3
"""
检查损坏的链接
支持 Obsidian 风格 [[wikilink]] 和标准 markdown 链接 [文本](路径.md)
wikilink 旧格式: [[中文 英文]] 或 [[path/中文 英文]]
wikilink 新格式: [[中文]] 或 [[path/中文]]
"""

import os
import re
import sys
import json
import argparse
from pathlib import Path
from collections import defaultdict

# 运行时由 main() 解析赋值
WIKI_DIR = None
OUTPUT_DIR = None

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

def get_all_md_files():
    """获取所有 md 文件"""
    files = []
    for f in WIKI_DIR.rglob("*.md"):
        if f.is_file() and not f.name.startswith('.'):
            files.append(f)
    return files

def extract_wikilinks(content):
    """提取所有 wikilinks [[...]]"""
    # 匹配 [[link|alias]] 或 [[link]]
    pattern = r'\[\[([^\]]+)\]\]'
    matches = re.findall(pattern, content)
    links = []
    for match in matches:
        # 如果有 |，取前面部分
        link = match.split('|')[0].strip()
        links.append(link)
    return links

def extract_markdown_links(content):
    """提取标准 markdown 链接 [文本](路径.md)，忽略 http/https 外链和锚点"""
    pattern = r'\[[^\]]*\]\(([^)]+)\)'
    matches = re.findall(pattern, content)
    links = []
    for match in matches:
        link = match.strip()
        if link.startswith(('http://', 'https://', '#')):
            continue
        # 去掉锚点部分
        link = link.split('#')[0]
        if link.endswith('.md'):
            links.append(link)
    return links

def file_exists_for_link(link, all_files):
    """
    检查链接对应的文件是否存在
    支持多种匹配方式
    """
    # 提取文件名（最后一部分）
    parts = link.split('/')
    filename = parts[-1]
    
    # 1. 精确匹配文件名（不含后缀）
    for f in all_files:
        if f.stem == filename:
            return True
    
    # 2. 检查是否是旧格式（包含空格和英文）
    # 如果是 "中文 英文" 格式，检查 "中文" 是否存在
    if ' ' in filename:
        chinese_name = filename.split(' ')[0]
        for f in all_files:
            if f.stem == chinese_name:
                return True
    
    return False

def main():
    global WIKI_DIR, OUTPUT_DIR
    parser = argparse.ArgumentParser(description='检查损坏的 wiki 链接')
    parser.add_argument('--wiki-root', default=None,
                        help='Wiki 根目录路径（也可用 WIKI_ROOT 环境变量或 config.json 指定）')
    args = parser.parse_args()
    WIKI_DIR = resolve_wiki_root(args.wiki_root)
    OUTPUT_DIR = WIKI_DIR / "outputs"
    
    print("🔗 检查损坏的 Wiki 链接...")
    print("="*60)
    
    all_files = get_all_md_files()
    print(f"📄 找到 {len(all_files)} 个 md 文件")
    
    # 收集所有链接
    broken_links = defaultdict(list)  # file -> [broken_link, ...]
    
    for md_file in all_files:
        content = md_file.read_text(encoding='utf-8')
        rel_path = md_file.relative_to(WIKI_DIR)
        
        # Obsidian 风格 [[wikilink]]
        links = extract_wikilinks(content)
        for link in links:
            if not file_exists_for_link(link, all_files):
                broken_links[str(rel_path)].append(link)
        
        # 标准 markdown 链接，按相对路径校验
        md_links = extract_markdown_links(content)
        for link in md_links:
            target = (md_file.parent / link).resolve()
            if not target.exists():
                broken_links[str(rel_path)].append(link)
    
    # 显示结果
    if broken_links:
        print(f"\n⚠️ 发现 {len(broken_links)} 个文件包含损坏链接：\n")
        
        for file, links in sorted(broken_links.items()):
            print(f"📄 {file}")
            for link in links:
                # markdown 链接直接显示原始路径
                if link.endswith('.md'):
                    print(f"   ❌ {link} (markdown 链接目标不存在)")
                # 检查是否是旧格式（中文 英文）
                elif ' ' in link.split('/')[-1]:
                    parts = link.split('/')
                    filename = parts[-1]
                    chinese_name = filename.split(' ')[0]
                    new_link = '/'.join(parts[:-1] + [chinese_name]) if len(parts) > 1 else chinese_name
                    print(f"   ❌ [[{link}]] → 建议改为: [[{new_link}]]")
                else:
                    print(f"   ❌ [[{link}]]")
            print()
    else:
        print("\n✅ 没有发现损坏的链接")
    
    # 生成报告
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    report_file = OUTPUT_DIR / 'broken-links-report.md'
    
    report = """---
type: broken-links-report
date: """ + str(Path().stat().st_mtime) + """
---

# 损坏链接检查报告

生成时间: 刚刚

## 问题说明

由于文件名从"中文 英文.md"格式修改为"中文.md"格式，原有的 wiki 链接可能失效。

## 检查结果

"""
    
    if broken_links:
        report += f"发现 {len(broken_links)} 个文件包含损坏链接\n\n"
        for file, links in sorted(broken_links.items()):
            report += f"### {file}\n\n"
            for link in links:
                if link.endswith('.md'):
                    report += f"- `{link}` (markdown 链接目标不存在)\n"
                elif ' ' in link.split('/')[-1]:
                    parts = link.split('/')
                    filename = parts[-1]
                    chinese_name = filename.split(' ')[0]
                    new_link = '/'.join(parts[:-1] + [chinese_name]) if len(parts) > 1 else chinese_name
                    report += f"- `[[{link}]]` → 建议改为 `[[{new_link}]]`\n"
                else:
                    report += f"- `[[{link}]]` (链接目标不存在)\n"
            report += "\n"
        
        report += """## 修复建议

### 自动修复方案

运行以下命令批量替换（请谨慎操作，先备份）：

```bash
# 在 llm-wiki 目录下执行
find . -name "*.md" -exec sed -i '' 's/\[\[\([^|]*\) [^]]*\(|[^]]*\)\?\]\]/[[\1\2]]/g' {} +
```

或手动替换：
1. 在 Obsidian 中使用全局搜索替换
2. 搜索: `[[(*)* ]]` (正则)
3. 替换为: `[[$1]]`

### 注意事项
- 先备份重要文件
- 逐个检查修改结果
- 确保别名部分 `|显示文本` 保留
"""
    else:
        report += "✅ 没有发现损坏的链接\n"
    
    report_file.write_text(report, encoding='utf-8')
    print(f"\n📝 详细报告已保存: {report_file}")

if __name__ == "__main__":
    main()
