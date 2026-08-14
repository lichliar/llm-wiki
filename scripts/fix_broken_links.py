#!/usr/bin/env python3
"""
自动修复损坏的链接
将 [[中文 英文]] 格式改为 [[中文]]
同时支持标准 markdown 链接 [文本](中文 英文.md) → [文本](中文.md)
"""

import os
import re
import sys
import json
import argparse
from pathlib import Path

# 运行时由 main() 解析赋值
WIKI_DIR = None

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

def fix_links_in_file(md_file):
    """修复文件中的链接"""
    content = md_file.read_text(encoding='utf-8')
    original = content
    
    # 匹配 [[path/中文 英文|alias]] 或 [[中文 英文|alias]] 格式
    # 保留别名部分
    def replace_link(match):
        full_link = match.group(1)
        # 检查是否有别名
        if '|' in full_link:
            parts = full_link.split('|')
            link_part = parts[0].strip()
            alias_part = '|' + '|'.join(parts[1:])  # 保留后面的别名
        else:
            link_part = full_link
            alias_part = ''
        
        # 检查是否是 "中文 英文" 格式
        if ' ' in link_part:
            # 分割路径和文件名
            path_parts = link_part.split('/')
            filename = path_parts[-1]
            
            # 如果文件名包含空格，取第一部分（中文）
            if ' ' in filename:
                chinese_name = filename.split(' ')[0]
                new_path = '/'.join(path_parts[:-1] + [chinese_name]) if len(path_parts) > 1 else chinese_name
                return f'[[{new_path}{alias_part}]]'
        
        return match.group(0)  # 不变
    
    # 替换所有 wikilinks
    content = re.sub(r'\[\[([^\]]+)\]\]', replace_link, content)
    
    # 同时修复标准 markdown 链接中的 "中文 英文.md" 文件名
    def replace_md_link(match):
        text, url = match.group(1), match.group(2).strip()
        # 忽略 http/https 外链和锚点
        if url.startswith(('http://', 'https://', '#')):
            return match.group(0)
        anchor = ''
        if '#' in url:
            url, anchor_part = url.split('#', 1)
            anchor = '#' + anchor_part
        if ' ' in url:
            path_parts = url.split('/')
            filename = path_parts[-1]
            if ' ' in filename:
                suffix = '.md' if filename.endswith('.md') else ''
                chinese_name = filename.split(' ')[0] + suffix
                new_url = '/'.join(path_parts[:-1] + [chinese_name]) if len(path_parts) > 1 else chinese_name
                return f'[{text}]({new_url}{anchor})'
        return match.group(0)  # 不变
    
    content = re.sub(r'\[([^\]]*)\]\(([^)]+)\)', replace_md_link, content)
    
    if content != original:
        md_file.write_text(content, encoding='utf-8')
        return True
    return False

def main():
    global WIKI_DIR
    parser = argparse.ArgumentParser(description='修复损坏的 wiki 链接')
    parser.add_argument('--wiki-root', default=None,
                        help='Wiki 根目录路径（也可用 WIKI_ROOT 环境变量或 config.json 指定）')
    args = parser.parse_args()
    WIKI_DIR = resolve_wiki_root(args.wiki_root)
    
    print("🔧 修复损坏的 Wiki 链接...")
    print("="*60)
    
    fixed_count = 0
    checked_count = 0
    
    for md_file in WIKI_DIR.rglob("*.md"):
        if md_file.is_file() and not md_file.name.startswith('.'):
            checked_count += 1
            if fix_links_in_file(md_file):
                rel_path = md_file.relative_to(WIKI_DIR)
                print(f"✅ 已修复: {rel_path}")
                fixed_count += 1
    
    print("="*60)
    print(f"📊 检查文件: {checked_count}")
    print(f"🔧 修复文件: {fixed_count}")
    print("✅ 完成！")

if __name__ == "__main__":
    main()
