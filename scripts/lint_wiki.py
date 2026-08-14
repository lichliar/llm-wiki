#!/usr/bin/env python3
"""
LLM-Wiki 矛盾检测工具
扫描 wiki 中的矛盾和不一致
"""

import os
import re
import sys
import json
import argparse
from pathlib import Path
from datetime import date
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

def extract_key_claims(content: str) -> list:
    """提取 Key Claims"""
    claims = []
    # 匹配 ## 关键声明 或 ## Key Claims 部分
    pattern = r'##\s*(?:关键声明|Key Claims)\s*\n((?:- .+\n?)+)'
    match = re.search(pattern, content, re.IGNORECASE)
    if match:
        claims_text = match.group(1)
        for line in claims_text.split('\n'):
            line = line.strip()
            if line.startswith('- ') or line.startswith('* '):
                claims.append(line[2:].strip())
    return claims

def extract_contradictions(content: str) -> list:
    """提取已标记的矛盾"""
    contradictions = []
    # 匹配 ## 矛盾与分歧 或 ## Contradictions 部分
    pattern = r'##\s*(?:矛盾与分歧|Contradictions)\s*\n((?:- .+\n?)+)'
    match = re.search(pattern, content, re.IGNORECASE)
    if match:
        contra_text = match.group(1)
        for line in contra_text.split('\n'):
            line = line.strip()
            if line.startswith('- ') or line.startswith('* '):
                contradictions.append(line[2:].strip())
    return contradictions

def extract_concept_definitions(content: str) -> dict:
    """提取概念定义"""
    definitions = {}
    # 匹配 ## 定义 部分
    pattern = r'##\s*定义\s*\n(.+?)(?=##|$)'
    match = re.search(pattern, content, re.DOTALL)
    if match:
        definitions['main'] = match.group(1).strip()
    return definitions

def get_all_pages() -> list:
    """获取 wiki 下所有 md 文件"""
    pages = []
    for md_file in WIKI_DIR.rglob('*.md'):
        if md_file.is_file() and not md_file.name.startswith('.'):
            pages.append(md_file)
    return pages

def get_frontmatter(content: str):
    """提取 frontmatter 块文本（--- 开头且有闭合 ---），没有则返回 None"""
    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            return parts[1]
    return None

def check_stale_pages(pages: list) -> list:
    """过期页面检查：frontmatter 中 stale_after 日期已到期（today >= stale_after）"""
    stale = []
    today = date.today().isoformat()  # ISO 日期可直接字符串比较
    for md_file in pages:
        content = md_file.read_text(encoding='utf-8')
        fm = get_frontmatter(content)
        if fm is None:
            continue
        # 只扫描 frontmatter 块内的 stale_after 字段
        match = re.search(r'^stale_after:\s*(\d{4}-\d{2}-\d{2})\s*$', fm, re.MULTILINE)
        if match and today >= match.group(1):
            rel_path = md_file.relative_to(WIKI_DIR)
            stale.append({
                'file': str(rel_path),
                'stale_after': match.group(1)
            })
    return stale

def check_okf_compliance(pages: list) -> tuple:
    """OKF §11 合规检查：每个页面应有 frontmatter 块且包含非空的顶层 type 字段"""
    missing_frontmatter = []
    missing_type = []
    for md_file in pages:
        # index.md 和 log.md 允许无 frontmatter
        if md_file.name in ('index.md', 'log.md'):
            continue
        content = md_file.read_text(encoding='utf-8')
        rel_path = str(md_file.relative_to(WIKI_DIR))
        fm = get_frontmatter(content)
        if fm is None:
            missing_frontmatter.append(rel_path)
            continue
        # 行扫描顶层 type: 且值非空（容忍流式 YAML 边角漏检，漏报比误报安全）
        if not re.search(r'^type:\s*\S', fm, re.MULTILINE):
            missing_type.append(rel_path)
    return missing_frontmatter, missing_type

def get_all_sources() -> list:
    """获取所有 source 页面"""
    sources = []
    for domain_dir in WIKI_DIR.iterdir():
        if domain_dir.is_dir() and not domain_dir.name.startswith('.'):
            sources_dir = domain_dir / 'sources'
            if sources_dir.exists():
                for md_file in sources_dir.glob('*.md'):
                    sources.append(md_file)
    return sources

def get_all_concepts() -> list:
    """获取所有 concept 页面"""
    concepts = []
    for domain_dir in WIKI_DIR.iterdir():
        if domain_dir.is_dir() and not domain_dir.name.startswith('.'):
            concepts_dir = domain_dir / 'concepts'
            if concepts_dir.exists():
                for md_file in concepts_dir.glob('*.md'):
                    concepts.append(md_file)
    return concepts

def detect_contradictions():
    """检测矛盾"""
    print("🔍 扫描 wiki 页面...")
    
    sources = get_all_sources()
    concepts = get_all_concepts()
    
    print(f"📄 找到 {len(sources)} 个来源，{len(concepts)} 个概念")
    
    issues = {
        'contradictions': [],
        'orphan_pages': [],
        'missing_entities': [],
        'data_gaps': [],
        'stale_pages': [],
        'missing_frontmatter': [],
        'missing_type': []
    }
    
    # 1. 收集所有已标记的矛盾
    print("\n📋 收集已标记的矛盾...")
    for source in sources:
        content = source.read_text(encoding='utf-8') if source.exists() else ""
        claims = extract_key_claims(content)
        marked_contra = extract_contradictions(content)
        
        if marked_contra:
            rel_path = source.relative_to(WIKI_DIR)
            issues['contradictions'].append({
                'file': str(rel_path),
                'type': 'marked',
                'details': marked_contra
            })
    
    # 2. 检测概念定义冲突
    print("🔍 检测概念定义冲突...")
    concept_definitions = {}
    for concept in concepts:
        content = concept.read_text(encoding='utf-8') if concept.exists() else ""
        defs = extract_concept_definitions(content)
        if defs:
            rel_path = concept.relative_to(WIKI_DIR)
            concept_name = concept.stem
            if concept_name not in concept_definitions:
                concept_definitions[concept_name] = []
            concept_definitions[concept_name].append({
                'file': str(rel_path),
                'definition': defs.get('main', '')
            })
    
    # 检查同一概念在不同来源中的定义是否冲突
    # （简化版本：只检查是否有多个定义）
    for concept_name, defs in concept_definitions.items():
        if len(defs) > 1:
            issues['contradictions'].append({
                'file': concept_name,
                'type': 'multiple_definitions',
                'details': [d['file'] for d in defs],
                'note': '该概念在多个页面中有定义，请检查是否一致'
            })
    
    # 3. 检测孤立页面
    print("🔍 检测孤立页面...")
    # 收集所有链接
    all_links = defaultdict(list)
    all_pages = sources + concepts
    
    for page in all_pages:
        content = page.read_text(encoding='utf-8') if page.exists() else ""
        rel_path = page.relative_to(WIKI_DIR)
        page_id = str(rel_path.with_suffix(''))
        
        # 提取所有 wikilinks
        links = re.findall(r'\[\[([^\]|]+)', content)
        for link in links:
            link_clean = link.strip().split('/')[-1]  # 取最后一部分
            all_links[link_clean].append(page_id)
        
        # 同时提取标准 markdown 链接 [文本](路径.md)，忽略外链和锚点
        md_links = re.findall(r'\[[^\]]*\]\(([^)]+)\)', content)
        for link in md_links:
            link = link.strip()
            if link.startswith(('http://', 'https://', '#')):
                continue
            link_clean = Path(link.split('#')[0]).stem  # 取文件名（不含后缀）
            if link_clean:
                all_links[link_clean].append(page_id)
    
    # 检查哪些页面没有被链接
    for page in all_pages:
        rel_path = page.relative_to(WIKI_DIR)
        page_id = str(rel_path.with_suffix(''))
        page_name = page.stem
        
        # 检查是否有入站链接
        inbound = all_links.get(page_name, [])
        if len(inbound) == 0 and page_id != 'index':
            issues['orphan_pages'].append({
                'file': str(rel_path),
                'type': 'orphan'
            })
    
    # 4. 过期页面检查（stale_after）
    print("🔍 检查过期页面...")
    all_md_pages = get_all_pages()
    issues['stale_pages'] = check_stale_pages(all_md_pages)
    
    # 5. OKF §11 合规检查（frontmatter 与 type 字段）
    print("🔍 检查 OKF §11 合规...")
    issues['missing_frontmatter'], issues['missing_type'] = check_okf_compliance(all_md_pages)
    
    # 生成报告
    print("\n📝 生成报告...")
    generate_report(issues)
    
    return issues

def generate_report(issues: dict):
    """生成 lint 报告"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    report_file = OUTPUT_DIR / 'lint-report.md'
    
    today = date.today().isoformat()
    
    report = f"""---
type: lint-report
date: {today}
---

# Wiki 健康检查报告

生成时间：{today}

---

## 📊 概览

| 检查项 | 数量 |
|--------|------|
| 已标记矛盾 | {len(issues['contradictions'])} |
| 孤立页面 | {len(issues['orphan_pages'])} |
| 缺失实体 | {len(issues['missing_entities'])} |
| 数据缺口 | {len(issues['data_gaps'])} |
| 过期页面 | {len(issues['stale_pages'])} |
| 缺 frontmatter | {len(issues['missing_frontmatter'])} |
| 缺 type 字段 | {len(issues['missing_type'])} |

---

## ⚠️ 矛盾与分歧

"""
    
    if issues['contradictions']:
        for i, contra in enumerate(issues['contradictions'], 1):
            report += f"### {i}. {contra['file']}\n\n"
            report += f"**类型**：{contra['type']}\n\n"
            if 'details' in contra:
                if isinstance(contra['details'], list):
                    for detail in contra['details']:
                        report += f"- {detail}\n"
                else:
                    report += f"{contra['details']}\n"
            if 'note' in contra:
                report += f"\n💡 {contra['note']}\n"
            report += "\n"
    else:
        report += "✅ 未发现明显矛盾\n\n"
    
    report += """---

## 🔗 孤立页面

（没有任何入站链接的页面）

"""
    
    if issues['orphan_pages']:
        for page in issues['orphan_pages']:
            report += f"- [[{page['file']}|{Path(page['file']).stem}]]\n"
        report += "\n💡 **建议**：从其他相关页面添加链接到这些页面\n"
    else:
        report += "✅ 未发现孤立页面\n"
    
    report += """
---

## ⏰ 过期页面

（frontmatter 中 stale_after 日期已到期的页面）

"""
    
    if issues['stale_pages']:
        for page in issues['stale_pages']:
            report += f"- [[{page['file']}|{Path(page['file']).stem}]]（stale_after: {page['stale_after']}）\n"
        report += "\n💡 **建议**：核实并更新这些页面的内容，或调整 stale_after 日期\n"
    else:
        report += "✅ 未发现过期页面\n"
    
    report += """
---

## 📐 OKF §11 合规

（每个页面应有 frontmatter 块，且包含非空的 type 字段；index.md 和 log.md 除外）

"""
    
    if issues['missing_frontmatter']:
        report += "### 缺少 frontmatter\n\n"
        for file in issues['missing_frontmatter']:
            report += f"- `{file}`\n"
        report += "\n"
    
    if issues['missing_type']:
        report += "### 缺少 type 字段\n\n"
        for file in issues['missing_type']:
            report += f"- `{file}`\n"
        report += "\n"
    
    if not issues['missing_frontmatter'] and not issues['missing_type']:
        report += "✅ 所有页面均符合 OKF §11 规范\n"
    else:
        report += "💡 **建议**：为这些页面补齐 frontmatter 和 type 字段\n"
    
    report += """
---

## 🔧 改进建议

### 高优先级
1. 解决已标记的矛盾
2. 为孤立页面添加入站链接

### 中优先级
3. 检查概念定义的一致性
4. 补充缺失的实体页面

### 低优先级
5. 定期运行健康检查
6. 更新过时信息

---

*此报告由 lint 工具自动生成*
"""
    
    report_file.write_text(report, encoding='utf-8')
    print(f"✅ 报告已保存：{report_file}")
    
    # 同时输出到控制台
    print("\n" + "="*50)
    print("📋 检查结果摘要")
    print("="*50)
    print(f"矛盾：{len(issues['contradictions'])} 个")
    print(f"孤立页面：{len(issues['orphan_pages'])} 个")
    print(f"缺失实体：{len(issues['missing_entities'])} 个")
    print(f"数据缺口：{len(issues['data_gaps'])} 个")
    print(f"过期页面：{len(issues['stale_pages'])} 个")
    print(f"缺 frontmatter：{len(issues['missing_frontmatter'])} 个")
    print(f"缺 type 字段：{len(issues['missing_type'])} 个")
    print("="*50)

def main():
    global WIKI_DIR, OUTPUT_DIR
    parser = argparse.ArgumentParser(description='LLM-Wiki 矛盾检测工具')
    parser.add_argument('--wiki-root', default=None,
                        help='Wiki 根目录路径（也可用 WIKI_ROOT 环境变量或 config.json 指定）')
    args = parser.parse_args()
    WIKI_DIR = resolve_wiki_root(args.wiki_root)
    OUTPUT_DIR = WIKI_DIR / "outputs"
    
    print("🔧 LLM-Wiki 矛盾检测工具")
    print("="*50)
    detect_contradictions()

if __name__ == "__main__":
    main()
