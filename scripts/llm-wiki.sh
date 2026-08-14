#!/bin/bash
#
# llm-wiki CLI 工具
# 基于 Karpathy LLM-Wiki 模式的知识库管理
#

set -e

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(dirname "$SCRIPT_DIR")"

# 加载配置
CONFIG_FILE="$SKILL_DIR/config.json"
if [[ ! -f "$CONFIG_FILE" ]]; then
    echo "错误: 配置文件不存在: $CONFIG_FILE"
    exit 1
fi

# 解析配置
VAULT_PATH=$(cat "$CONFIG_FILE" | grep '"vault_path"' | cut -d'"' -f4)
WIKI_DIR=$(cat "$CONFIG_FILE" | grep '"wiki_dir"' | cut -d'"' -f4)
RAW_DIR=$(cat "$CONFIG_FILE" | grep '"raw_dir"' | cut -d'"' -f4)

WIKI_PATH="$VAULT_PATH/$WIKI_DIR"
RAW_PATH="$VAULT_PATH/$RAW_DIR"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 显示帮助
show_help() {
    cat << EOF
LLM-Wiki 知识库管理工具

用法: llm-wiki <命令> [选项]

命令:
  init                    初始化 wiki 目录结构
  ingest <文件> [选项]     摄取资料到 wiki
  query <问题> [选项]      查询 wiki
  lint [选项]             整理和检查 wiki
  search <关键词>          搜索 wiki 内容
  status                  显示 wiki 状态
  help                    显示此帮助

选项:
  --discuss               ingest: 与用户讨论关键要点
  --save <名称>           query: 将答案保存为新页面
  --fix                   lint: 自动修复发现的问题

示例:
  llm-wiki init
  llm-wiki ingest raw/article.md --discuss
  llm-wiki query "LLM 在建筑设计中的应用"
  llm-wiki lint --fix
  llm-wiki search "transformer"

配置:
  Vault 路径: $VAULT_PATH
  Wiki 目录:  $WIKI_PATH
  Raw 目录:   $RAW_PATH

EOF
}

# 初始化 wiki 目录结构
init_wiki() {
    echo -e "${BLUE}初始化 LLM-Wiki...${NC}"
    
    # 创建目录结构
    mkdir -p "$WIKI_PATH"/{entities,concepts,sources,synthesis}
    
    # 创建 index.md
    if [[ ! -f "$WIKI_PATH/index.md" ]]; then
        cat > "$WIKI_PATH/index.md" << 'EOF'
# Wiki Index

个人知识库目录 - 由 LLM 自动维护

## Sources
<!-- 资料摘要列表 -->

## Entities
<!-- 实体页面列表 -->

## Concepts
<!-- 概念页面列表 -->

## Synthesis
<!-- 综合分析页面列表 -->

---

*最后更新: $(date +%Y-%m-%d)*
EOF
        echo -e "${GREEN}✓ 创建 $WIKI_PATH/index.md${NC}"
    fi
    
    # 创建 log.md
    if [[ ! -f "$WIKI_PATH/log.md" ]]; then
        cat > "$WIKI_PATH/log.md" << 'EOF'
# Wiki Log

知识库操作日志 - 按时间顺序记录

EOF
        echo -e "${GREEN}✓ 创建 $WIKI_PATH/log.md${NC}"
    fi
    
    # 创建 SCHEMA.md
    if [[ ! -f "$WIKI_PATH/SCHEMA.md" ]]; then
        cat > "$WIKI_PATH/SCHEMA.md" << 'EOF'
# Wiki Schema

## 目录结构

```
llm-wiki/
├── index.md          # 内容目录
├── log.md            # 操作日志
├── SCHEMA.md         # 本文件 - 结构约定
├── entities/         # 实体页面 (人、公司、组织等)
├── concepts/         # 概念页面 (技术、理论、方法等)
├── sources/          # 资料摘要 (文章、论文、书籍等)
└── synthesis/        # 综合分析 (主题概览、对比分析等)
```

## 页面类型

### 实体页面 (entities/)
- 文件名: 小写，连字符连接
- Frontmatter: type, entity_type, created, updated, sources
- 内容: 基本信息、相关页面链接

### 概念页面 (concepts/)
- 文件名: 小写，连字符连接
- Frontmatter: type, created, updated, sources
- 内容: 定义、相关概念、相关实体

### 资料摘要 (sources/)
- 文件名: 小写，连字符连接
- Frontmatter: type, source_type, date, author, url
- 内容: 核心要点、提取的实体/概念、原文摘要、个人思考

### 综合分析 (synthesis/)
- 文件名: 小写，连字符连接
- Frontmatter: type, created, updated, sources
- 内容: 综合多个来源的分析、见解、结论

## 链接规范

- 使用 Obsidian wiki 链接: [[page-name]]
- 使用别名: [[page-name|显示文本]]
- 链接到特定标题: [[page-name#标题]]

## 命名约定

- 页面文件名使用小写字母和连字符
- 页面标题使用自然语言
- 保持简洁但具有描述性
EOF
        echo -e "${GREEN}✓ 创建 $WIKI_PATH/SCHEMA.md${NC}"
    fi
    
    echo -e "${GREEN}✓ Wiki 初始化完成!${NC}"
    echo ""
    echo "目录结构:"
    tree "$WIKI_PATH" 2>/dev/null || find "$WIKI_PATH" -type f | head -20
}

# 摄取资料
ingest_source() {
    local file="$1"
    local discuss="$2"
    
    if [[ ! -f "$file" ]]; then
        # 尝试在 raw 目录中查找
        if [[ -f "$RAW_PATH/$file" ]]; then
            file="$RAW_PATH/$file"
        else
            echo -e "${RED}错误: 文件不存在: $file${NC}"
            exit 1
        fi
    fi
    
    echo -e "${BLUE}摄取资料: $(basename "$file")${NC}"
    
    # 这里会调用 LLM 来处理资料
    # 实际实现由 LLM agent 执行摄入工作流
    echo -e "${YELLOW}提示: 请让你的 LLM agent 执行对应的摄入工作流（见 skill 的 prompt/ingest.md）${NC}"
    echo ""
    echo "你可以说:"
    echo "  '摄取资料 $file 到 wiki'"
    echo "  或"
    echo "  'llm-wiki ingest $file'"
}

# 查询 wiki
query_wiki() {
    local question="$1"
    local save_name="$2"
    
    echo -e "${BLUE}查询: $question${NC}"
    
    if [[ -n "$save_name" ]]; then
        echo -e "${BLUE}将保存为: synthesis/$save_name.md${NC}"
    fi
    
    # 这里会调用 LLM 来查询 wiki
    echo -e "${YELLOW}提示: 请让你的 LLM agent 执行对应的查询工作流（见 skill 的 prompt/query.md）${NC}"
    echo ""
    echo "你可以说:"
    echo "  '查询 wiki: $question'"
    if [[ -n "$save_name" ]]; then
        echo "  并保存为 '$save_name'"
    fi
}

# 整理 wiki
lint_wiki() {
    local fix="$1"
    
    echo -e "${BLUE}检查 wiki 健康状态...${NC}"
    
    # 检查目录结构
    echo ""
    echo "目录结构:"
    for dir in entities concepts sources synthesis; do
        count=$(find "$WIKI_PATH/$dir" -name "*.md" 2>/dev/null | wc -l)
        echo "  $dir/: $count 个页面"
    done
    
    # 检查 index.md
    echo ""
    echo "索引统计:"
    if [[ -f "$WIKI_PATH/index.md" ]]; then
        grep -c "^\- " "$WIKI_PATH/index.md" 2>/dev/null || echo "0"
    fi
    
    # 检查 log.md
    echo ""
    echo "日志条目:"
    if [[ -f "$WIKI_PATH/log.md" ]]; then
        grep -c "^## \[" "$WIKI_PATH/log.md" 2>/dev/null || echo "0"
    fi
    
    echo ""
    echo -e "${YELLOW}提示: 完整的 lint 功能请让你的 LLM agent 执行对应的整理工作流（见 skill 的 prompt/lint.md）${NC}"
    echo "你可以说: '整理 wiki' 或 'lint wiki'"
}

# 搜索 wiki
search_wiki() {
    local keyword="$1"
    
    echo -e "${BLUE}搜索: $keyword${NC}"
    
    # 使用 qmd 搜索（如果可用）
    if command -v qmd &> /dev/null; then
        qmd search "$keyword" "$WIKI_PATH"
    else
        # 回退到 grep
        echo "使用 grep 搜索..."
        grep -r "$keyword" "$WIKI_PATH" --include="*.md" -l 2>/dev/null | head -20
    fi
}

# 显示状态
show_status() {
    echo -e "${BLUE}LLM-Wiki 状态${NC}"
    echo ""
    echo "配置:"
    echo "  Vault 路径: $VAULT_PATH"
    echo "  Wiki 路径:  $WIKI_PATH"
    echo "  Raw 路径:   $RAW_PATH"
    echo ""
    
    if [[ -d "$WIKI_PATH" ]]; then
        echo "Wiki 统计:"
        echo "  实体页面:   $(find "$WIKI_PATH/entities" -name "*.md" 2>/dev/null | wc -l)"
        echo "  概念页面:   $(find "$WIKI_PATH/concepts" -name "*.md" 2>/dev/null | wc -l)"
        echo "  资料摘要:   $(find "$WIKI_PATH/sources" -name "*.md" 2>/dev/null | wc -l)"
        echo "  综合分析:   $(find "$WIKI_PATH/synthesis" -name "*.md" 2>/dev/null | wc -l)"
        echo ""
        echo "最近日志:"
        if [[ -f "$WIKI_PATH/log.md" ]]; then
            grep "^## \[" "$WIKI_PATH/log.md" 2>/dev/null | tail -5
        fi
    else
        echo -e "${YELLOW}Wiki 尚未初始化${NC}"
        echo "运行: llm-wiki init"
    fi
}

# 主命令处理
main() {
    local cmd="$1"
    shift || true
    
    case "$cmd" in
        init)
            init_wiki
            ;;
        ingest)
            if [[ $# -lt 1 ]]; then
                echo -e "${RED}错误: 请指定要摄取的文件${NC}"
                echo "用法: llm-wiki ingest <文件> [--discuss]"
                exit 1
            fi
            local file="$1"
            shift
            local discuss=""
            while [[ $# -gt 0 ]]; do
                case "$1" in
                    --discuss) discuss="true" ;;
                    *) echo -e "${YELLOW}警告: 未知选项: $1${NC}" ;;
                esac
                shift
            done
            ingest_source "$file" "$discuss"
            ;;
        query)
            if [[ $# -lt 1 ]]; then
                echo -e "${RED}错误: 请指定查询问题${NC}"
                echo "用法: llm-wiki query '<问题>' [--save <名称>]"
                exit 1
            fi
            local question="$1"
            shift
            local save_name=""
            while [[ $# -gt 0 ]]; do
                case "$1" in
                    --save) shift; save_name="$1" ;;
                    *) echo -e "${YELLOW}警告: 未知选项: $1${NC}" ;;
                esac
                shift
            done
            query_wiki "$question" "$save_name"
            ;;
        lint)
            local fix=""
            while [[ $# -gt 0 ]]; do
                case "$1" in
                    --fix) fix="true" ;;
                    *) echo -e "${YELLOW}警告: 未知选项: $1${NC}" ;;
                esac
                shift
            done
            lint_wiki "$fix"
            ;;
        search)
            if [[ $# -lt 1 ]]; then
                echo -e "${RED}错误: 请指定搜索关键词${NC}"
                echo "用法: llm-wiki search <关键词>"
                exit 1
            fi
            search_wiki "$1"
            ;;
        status)
            show_status
            ;;
        help|--help|-h)
            show_help
            ;;
        "")
            show_help
            ;;
        *)
            echo -e "${RED}错误: 未知命令: $cmd${NC}"
            echo ""
            show_help
            exit 1
            ;;
    esac
}

main "$@"
