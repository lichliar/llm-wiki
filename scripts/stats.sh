#!/bin/bash
# LLM-Wiki 统计脚本
# 统计各领域的页面数量

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_FILE="$SCRIPT_DIR/../config.json"

# 解析 wiki 根目录：$1 > WIKI_ROOT 环境变量 > config.json 的 wiki_dir 键
if [ -n "$1" ]; then
    WIKI_DIR="$1"
elif [ -n "$WIKI_ROOT" ]; then
    WIKI_DIR="$WIKI_ROOT"
elif [ -f "$CONFIG_FILE" ]; then
    WIKI_DIR=$(grep '"wiki_dir"' "$CONFIG_FILE" | cut -d'"' -f4)
    # wiki_dir 为相对路径时，若配置了 vault_path 则拼接
    if [ -n "$WIKI_DIR" ] && [[ "$WIKI_DIR" != /* ]]; then
        VAULT_PATH=$(grep '"vault_path"' "$CONFIG_FILE" | cut -d'"' -f4)
        if [ -n "$VAULT_PATH" ]; then
            WIKI_DIR="$VAULT_PATH/$WIKI_DIR"
        fi
    fi
fi

if [ -z "$WIKI_DIR" ]; then
    echo "错误: 未指定 wiki 根目录。请通过以下任一方式提供："
    echo "  1. 命令行参数: $0 <wiki根目录>"
    echo "  2. 环境变量 WIKI_ROOT"
    echo "  3. skill 根目录 config.json 中的 wiki_dir 键"
    exit 1
fi

echo "=== LLM-Wiki 统计 ==="
echo ""

# 遍历 wiki root 下实际存在的领域目录
# （含 sources/concepts/entities 任一子目录的顶层目录都算一个领域）
for domain_dir in "$WIKI_DIR"/*/; do
    [ -d "$domain_dir" ] || continue
    if [ -d "$domain_dir/sources" ] || [ -d "$domain_dir/concepts" ] || [ -d "$domain_dir/entities" ]; then
        name=$(basename "$domain_dir")
        sources=$(find "$domain_dir/sources" -name "*.md" 2>/dev/null | wc -l)
        concepts=$(find "$domain_dir/concepts" -name "*.md" 2>/dev/null | wc -l)
        entities=$(find "$domain_dir/entities" -name "*.md" 2>/dev/null | wc -l)
        
        # standards 目录存在时才统计
        if [ -d "$domain_dir/standards" ]; then
            standards=$(find "$domain_dir/standards" -name "*.md" 2>/dev/null | wc -l)
            echo "$name: Sources=$sources, Concepts=$concepts, Entities=$entities, Standards=$standards"
        else
            echo "$name: Sources=$sources, Concepts=$concepts, Entities=$entities"
        fi
    fi
done

echo ""
echo "=== 总计 ==="
total_sources=$(find "$WIKI_DIR" -path "*/sources/*.md" -type f 2>/dev/null | wc -l)
total_concepts=$(find "$WIKI_DIR" -path "*/concepts/*.md" -type f 2>/dev/null | wc -l)
total_entities=$(find "$WIKI_DIR" -path "*/entities/*.md" -type f 2>/dev/null | wc -l)
total_standards=$(find "$WIKI_DIR" -path "*/standards/*.md" -type f 2>/dev/null | wc -l)

echo "Sources: $total_sources"
echo "Concepts: $total_concepts"
echo "Entities: $total_entities"
echo "Standards: $total_standards"
