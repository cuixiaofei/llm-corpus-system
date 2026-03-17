#!/usr/bin/env python3
"""
LLM语料准备系统 v1.0 - 主入口
LLM Corpus Preparation System v1.0 - Main Entry

提供统一的命令行接口，整合所有功能。
Provides a unified command-line interface integrating all functions.
"""

import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from converter import markdown_to_jsonl, jsonl_to_markdown
from knowledge_manager import KnowledgeBase

import yaml


def get_base_path() -> str:
    """
    从配置文件读取知识库基础路径
    Read knowledge base path from configuration file
    """
    config_path = Path(__file__).parent / "config" / "base.yaml"
    default_path = "~/llm-corpus/knowledge_base"
    
    if config_path.exists():
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
                return config.get('knowledge_base', default_path)
        except Exception:
            return default_path
    return default_path


def save_base_path(base_path: str):
    """
    保存知识库基础路径到配置文件
    Save knowledge base path to configuration file
    """
    config_path = Path(__file__).parent / "config" / "base.yaml"
    config = {'knowledge_base': base_path}
    
    with open(config_path, 'w', encoding='utf-8') as f:
        yaml.dump(config, f, allow_unicode=True, default_flow_style=False)


def setup_parser() -> argparse.ArgumentParser:
    """设置命令行参数解析器 / Setup command-line argument parser"""
    parser = argparse.ArgumentParser(
        prog='llm_corpus',
        description='LLM语料准备系统 v1.0 - 管理知识库和转换训练数据 / LLM Corpus Preparation System v1.0 - Manage knowledge base and convert training data',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
快速开始 / Quick Start:
  1. 初始化知识库 / Initialize knowledge base
     python llm_corpus.py init -p ~/llm-corpus

  2. 验证文件格式 / Validate file format
     python llm_corpus.py validate cleaned.md

  3. 添加到知识库（自动读取ID）/ Add to knowledge base (auto-read ID)
     python llm_corpus.py add cleaned.md

  4. 转换为JSONL / Convert to JSONL
     python llm_corpus.py convert -o my_corpus

  5. 查看统计 / View statistics
     python llm_corpus.py stats

更多信息 / More info: https://github.com/yourusername/llm-corpus-system
        '''
    )
    
    parser.add_argument(
        '--version', '-v',
        action='version',
        version='%(prog)s 1.0.0'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令 / Available commands')
    
    # init命令 / init command
    init_parser = subparsers.add_parser(
        'init',
        help='初始化知识库目录结构 / Initialize knowledge base directory structure'
    )
    init_parser.add_argument(
        '-p', '--path',
        default='~/llm-corpus/knowledge_base',
        help='初始化路径 (默认: ~/llm-corpus/knowledge_base) / Initialize path (default: ~/llm-corpus/knowledge_base)'
    )
    
    # validate命令 / validate command
    validate_parser = subparsers.add_parser(
        'validate',
        help='验证Markdown文件格式 / Validate Markdown file format'
    )
    validate_parser.add_argument('file', help='要验证的文件 / File to validate')
    
    # add命令 / add command
    add_parser = subparsers.add_parser(
        'add',
        help='添加清洗后的Markdown文件（自动读取ID）/ Add cleaned Markdown file (auto-read ID)'
    )
    add_parser.add_argument('file', help='清洗后的Markdown文件 / Cleaned Markdown file')
    add_parser.add_argument('--id', help='手动指定文档ID（可选）/ Manually specify document ID (optional)')
    add_parser.add_argument('-t', '--type', help='手动指定文档类型（可选）/ Manually specify document type (optional)')
    
    # convert命令 / convert command
    convert_parser = subparsers.add_parser(
        'convert',
        help='将Markdown转换为JSONL / Convert Markdown to JSONL'
    )
    convert_parser.add_argument('-i', '--id', help='指定文档ID（不指定则转换所有）/ Specify document ID (convert all if not specified)')
    convert_parser.add_argument('-o', '--output', help='输出文件名 / Output filename')
    
    # restore命令 / restore command
    restore_parser = subparsers.add_parser(
        'restore',
        help='从JSONL还原并添加到知识库 / Restore from JSONL and add to knowledge base'
    )
    restore_parser.add_argument('jsonl', help='JSONL文件路径 / JSONL file path')
    restore_parser.add_argument('-s', '--subdir', help='输出子目录 / Output subdirectory')
    
    # list命令 / list command
    list_parser = subparsers.add_parser(
        'list',
        help='列出品目 / List items'
    )
    list_parser.add_argument('--status', choices=['cleaned', 'converted'], help='按状态过滤 / Filter by status')
    list_parser.add_argument('-t', '--type', help='按类型过滤 / Filter by type')
    
    # search命令 / search command
    search_parser = subparsers.add_parser(
        'search',
        help='搜索知识库 / Search knowledge base'
    )
    search_parser.add_argument('keyword', help='搜索关键词 / Search keyword')
    
    # delete命令 / delete command
    delete_parser = subparsers.add_parser(
        'delete',
        help='删除条目 / Delete item'
    )
    delete_parser.add_argument('id', help='文档ID / Document ID')
    delete_parser.add_argument('--keep-files', action='store_true', help='保留关联文件 / Keep associated files')
    
    # stats命令 / stats command
    stats_parser = subparsers.add_parser(
        'stats',
        help='显示统计信息 / Show statistics'
    )
    
    # catalog命令 / catalog command
    catalog_parser = subparsers.add_parser(
        'catalog',
        help='导出目录清单 / Export catalog'
    )
    catalog_parser.add_argument('-o', '--output', help='输出文件路径 / Output file path')
    
    # to-jsonl命令 / to-jsonl command
    to_jsonl_parser = subparsers.add_parser(
        'to-jsonl',
        help='Markdown转JSONL（独立工具）/ Markdown to JSONL (standalone tool)'
    )
    to_jsonl_parser.add_argument('input', help='输入Markdown文件或目录 / Input Markdown file or directory')
    to_jsonl_parser.add_argument('output', help='输出JSONL文件 / Output JSONL file')
    
    # to-markdown命令 / to-markdown command
    to_markdown_parser = subparsers.add_parser(
        'to-markdown',
        help='JSONL转Markdown（独立工具）/ JSONL to Markdown (standalone tool)'
    )
    to_markdown_parser.add_argument('input', help='输入JSONL文件 / Input JSONL file')
    to_markdown_parser.add_argument('output', help='输出目录 / Output directory')
    
    return parser


def init_knowledge_base(base_path: str):
    """
    初始化知识库目录结构
    Initialize knowledge base directory structure
    """
    base = Path(base_path).expanduser()
    
    # 创建目录结构 / Create directory structure
    dirs = [
        base / 'cleaned',
        base / 'jsonl',
    ]
    
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
        print(f"✓ 创建目录 / Created directory: {d}")
    
    # 保存路径到配置文件 / Save path to configuration file
    save_base_path(base_path)
    
    print(f"\n✓ 知识库初始化完成 / Knowledge base initialized: {base}")
    print(f"\n下一步 / Next steps:")
    print(f"  1. 将清洗后的Markdown文件放入 / Put cleaned Markdown files into: {base}/cleaned/")
    print(f"  2. 运行 / Run: python llm_corpus.py add <file>")


def validate_file(file_path: str) -> bool:
    """
    验证文件格式
    Validate file format
    """
    from validator import validate_file as _validate
    return _validate(file_path)


def main():
    """主函数 / Main function"""
    parser = setup_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # 初始化命令 / init command
    if args.command == 'init':
        init_knowledge_base(args.path)
        return
    
    # 验证命令 / validate command
    if args.command == 'validate':
        validate_file(args.file)
        return
    
    # 独立转换命令 / Standalone conversion commands
    if args.command == 'to-jsonl':
        count = markdown_to_jsonl(args.input, args.output)
        print(f"\n✓ 转换完成 / Conversion complete: {count} 条记录 / records")
        return
    
    if args.command == 'to-markdown':
        count = jsonl_to_markdown(args.input, args.output)
        print(f"\n✓ 还原完成 / Restore complete: {count} 个文件 / files")
        return
    
    # 知识库命令（从配置文件读取base路径）/ Knowledge base commands (read base path from config)
    base_path = Path(get_base_path()).expanduser()
    kb = KnowledgeBase(base_path)
    
    if args.command == 'add':
        kb.add(args.file, args.id, args.type)
    
    elif args.command == 'convert':
        kb.convert(args.id, args.output)
    
    elif args.command == 'restore':
        kb.restore(args.jsonl, args.subdir)
    
    elif args.command == 'list':
        items = kb.list(args.status, args.type)
        if items:
            print(f"\n{'ID':<40} {'标题':<35} {'类型':<15} {'状态':<10}")
            print("-" * 105)
            for item in items:
                title = item['title'][:33] + ".." if len(item['title']) > 33 else item['title']
                print(f"{item['id']:<40} {title:<35} {item['type']:<15} {item['status']:<10}")
            print(f"\n总计 / Total: {len(items)} 条 / items")
        else:
            print("没有找到条目 / No items found")
    
    elif args.command == 'search':
        results = kb.search(args.keyword)
        if results:
            print(f"\n搜索 '{args.keyword}' 找到 {len(results)} 条结果 / Found {len(results)} results:")
            for item in results:
                print(f"  - {item['id']} | {item['title']} | {item['type']}")
        else:
            print(f"未找到包含 '{args.keyword}' 的条目 / No items found containing '{args.keyword}'")
    
    elif args.command == 'delete':
        confirm = input(f"确定要删除 {args.id} 吗? [y/N] / Confirm deletion of {args.id}? [y/N]: ")
        if confirm.lower() == 'y':
            kb.delete(args.id, args.keep_files)
        else:
            print("已取消 / Cancelled")
    
    elif args.command == 'stats':
        stats = kb.stats()
        print("\n知识库统计 / Knowledge Base Statistics:")
        print(f"  总数 / Total:     {stats['total']}")
        print(f"  已清洗 / Cleaned:   {stats['cleaned']}")
        print(f"  已转换 / Converted:   {stats['converted']}")
    
    elif args.command == 'catalog':
        kb.export_catalog(args.output)


if __name__ == '__main__':
    main()
