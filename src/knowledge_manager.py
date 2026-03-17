#!/usr/bin/env python3
"""
知识库管理工具 v2.0
- 支持直接添加清洗后的文件（自动读取ID）
- 简化工作流程
"""

import json
import shutil
import re
from pathlib import Path
from typing import Dict, List, Optional, Union
from datetime import datetime
import hashlib


def extract_id_from_markdown(content: str) -> Optional[str]:
    """从Markdown内容中提取ID"""
    # 匹配YAML frontmatter中的id字段
    pattern = r'^---\s*\n.*?^id:\s*"([^"]+)".*?\n---'
    match = re.search(pattern, content, re.MULTILINE | re.DOTALL)
    if match:
        return match.group(1)
    return None


def extract_title_from_markdown(content: str) -> Optional[str]:
    """从Markdown内容中提取标题"""
    # 尝试从YAML frontmatter中提取title
    pattern = r'^---\s*\n.*?^title:\s*"([^"]+)".*?\n---'
    match = re.search(pattern, content, re.MULTILINE | re.DOTALL)
    if match:
        return match.group(1)
    # 如果没有title字段，尝试从第一个##提取
    pattern = r'^##\s+(.+)$'
    match = re.search(pattern, content, re.MULTILINE)
    if match:
        return match.group(1)
    return None


def extract_type_from_markdown(content: str) -> Optional[str]:
    """从Markdown内容中提取类型"""
    # 尝试匹配带引号的类型
    pattern = r'^---\s*\n.*?^type:\s*"([^"]+)".*?\n---'
    match = re.search(pattern, content, re.MULTILINE | re.DOTALL)
    if match:
        return match.group(1)
    # 尝试匹配不带引号的类型
    pattern = r'^---\s*\n.*?^type:\s*(\w+).*?\n---'
    match = re.search(pattern, content, re.MULTILINE | re.DOTALL)
    if match:
        return match.group(1)
    return None


class KnowledgeBase:
    """知识库管理类 v2.0"""
    
    def __init__(self, base_path: Union[str, Path]):
        self.base_path = Path(base_path).expanduser()
        self.cleaned_dir = self.base_path / "cleaned"
        self.jsonl_dir = self.base_path / "jsonl"
        self.index_file = self.base_path / "kb_index.json"
        
        # 确保目录存在
        self._ensure_directories()
        
        # 加载索引
        self.index = self._load_index()
    
    def _ensure_directories(self):
        """确保必要的目录结构存在"""
        self.cleaned_dir.mkdir(parents=True, exist_ok=True)
        self.jsonl_dir.mkdir(parents=True, exist_ok=True)
    
    def _load_index(self) -> Dict:
        """加载知识库索引"""
        if self.index_file.exists():
            with open(self.index_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {'items': {}, 'stats': {'total': 0, 'cleaned': 0, 'converted': 0}}
    
    def _save_index(self):
        """保存知识库索引"""
        with open(self.index_file, 'w', encoding='utf-8') as f:
            json.dump(self.index, f, ensure_ascii=False, indent=2, default=str)
    
    def _calculate_checksum(self, file_path: Path) -> str:
        """计算文件校验和"""
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def add(self, cleaned_file: Union[str, Path], 
            doc_id: Optional[str] = None,
            doc_type: Optional[str] = None) -> str:
        """
        添加清洗后的Markdown文件到知识库
        
        Args:
            cleaned_file: 清洗后的Markdown文件路径
            doc_id: 可选，指定文档ID（如不指定则自动从文件中读取）
            doc_type: 可选，指定文档类型（如不指定则自动从文件中读取）
        
        Returns:
            文档ID
        """
        cleaned_file = Path(cleaned_file)
        
        if not cleaned_file.exists():
            raise FileNotFoundError(f"文件不存在: {cleaned_file}")
        
        # 读取文件内容
        content = cleaned_file.read_text(encoding='utf-8')
        
        # 自动提取ID（如果未提供）
        if doc_id is None:
            doc_id = extract_id_from_markdown(content)
            if doc_id is None:
                # 生成新ID
                file_hash = self._calculate_checksum(cleaned_file)
                doc_id = f"doc_{file_hash[:16]}"
                print(f"警告: 文件中未找到ID，已生成新ID: {doc_id}")
        
        # 检查是否已存在
        if doc_id in self.index['items']:
            print(f"文档已存在，将更新: {doc_id}")
        
        # 自动提取类型（如果未提供）
        if doc_type is None:
            doc_type = extract_type_from_markdown(content)
            if doc_type is None:
                doc_type = "unknown"
        
        # 自动提取标题
        title = extract_title_from_markdown(content)
        if title is None:
            title = cleaned_file.stem
        
        # 复制到cleaned目录
        target_path = self.cleaned_dir / f"{doc_id}.md"
        shutil.copy2(cleaned_file, target_path)
        
        # 创建/更新条目
        item = {
            'id': doc_id,
            'title': title,
            'type': doc_type,
            'cleaned_path': str(target_path),
            'jsonl_path': None,
            'status': 'cleaned',
            'created_at': datetime.now().isoformat() if doc_id not in self.index['items'] 
                         else self.index['items'][doc_id].get('created_at', datetime.now().isoformat()),
            'updated_at': datetime.now().isoformat(),
            'checksum': self._calculate_checksum(target_path),
        }
        
        self.index['items'][doc_id] = item
        self._update_stats()
        self._save_index()
        
        print(f"✓ 已添加到知识库: {doc_id}")
        print(f"  标题: {title}")
        print(f"  类型: {doc_type}")
        return doc_id
    
    def convert(self, item_id: Optional[str] = None, 
                output_name: Optional[str] = None) -> Path:
        """
        将Markdown转换为JSONL
        
        Args:
            item_id: 可选，指定文档ID（不指定则转换所有cleaned状态的文档）
            output_name: 可选，输出文件名
        
        Returns:
            输出文件路径
        """
        from converter import MarkdownToJsonlConverter
        
        converter = MarkdownToJsonlConverter()
        
        if item_id:
            # 转换单个文件
            if item_id not in self.index['items']:
                raise ValueError(f"条目不存在: {item_id}")
            
            item = self.index['items'][item_id]
            if not item.get('cleaned_path'):
                raise ValueError(f"条目未找到cleaned文件: {item_id}")
            
            records = converter.convert_file(item['cleaned_path'])
            
            output_path = self.jsonl_dir / f"{item_id}.jsonl"
            converter.save_to_jsonl(records, output_path)
            
            item['jsonl_path'] = str(output_path)
            item['status'] = 'converted'
            item['updated_at'] = datetime.now().isoformat()
            self._save_index()
            
            print(f"✓ 已转换: {item_id} -> {output_path.name}")
            return output_path
        else:
            # 批量转换所有cleaned文件
            all_records = []
            converted_count = 0
            
            for item_id, item in self.index['items'].items():
                if item.get('cleaned_path') and item['status'] == 'cleaned':
                    try:
                        records = converter.convert_file(item['cleaned_path'])
                        all_records.extend(records)
                        item['status'] = 'converted'
                        item['updated_at'] = datetime.now().isoformat()
                        converted_count += 1
                    except Exception as e:
                        print(f"✗ 转换失败 {item_id}: {e}")
            
            if converted_count == 0:
                print("没有找到可转换的文档")
                return None
            
            output_name = output_name or f"corpus_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            output_path = self.jsonl_dir / f"{output_name}.jsonl"
            converter.save_to_jsonl(all_records, output_path)
            
            self._save_index()
            print(f"✓ 批量转换完成: {converted_count} 个文档 -> {output_path.name}")
            return output_path
    
    def restore(self, jsonl_path: Union[str, Path], 
                output_subdir: Optional[str] = None) -> List[Path]:
        """从JSONL还原Markdown"""
        from converter import JsonlToMarkdownConverter
        
        jsonl_path = Path(jsonl_path)
        
        if not jsonl_path.exists():
            raise FileNotFoundError(f"JSONL文件不存在: {jsonl_path}")
        
        output_dir = self.cleaned_dir
        if output_subdir:
            output_dir = output_dir / output_subdir
        
        converter = JsonlToMarkdownConverter()
        contents = converter.convert_file(jsonl_path)
        saved_files = converter.save_markdown(contents, output_dir)
        
        # 自动添加到知识库
        for file_path in saved_files:
            try:
                self.add(file_path)
            except Exception as e:
                print(f"✗ 添加到知识库失败 {file_path}: {e}")
        
        print(f"✓ 还原完成: {len(saved_files)} 个文件")
        return saved_files
    
    def get(self, item_id: str) -> Optional[Dict]:
        """获取单个条目信息"""
        return self.index['items'].get(item_id)
    
    def list(self, status: Optional[str] = None, 
             doc_type: Optional[str] = None) -> List[Dict]:
        """列出品目"""
        items = []
        for item in self.index['items'].values():
            if status and item['status'] != status:
                continue
            if doc_type and item['type'] != doc_type:
                continue
            items.append(item)
        return items
    
    def search(self, keyword: str) -> List[Dict]:
        """搜索条目"""
        results = []
        keyword = keyword.lower()
        for item in self.index['items'].values():
            if (keyword in item['title'].lower() or 
                keyword in item['id'].lower() or
                keyword in item['type'].lower()):
                results.append(item)
        return results
    
    def delete(self, item_id: str, keep_files: bool = False):
        """删除条目"""
        if item_id not in self.index['items']:
            raise ValueError(f"条目不存在: {item_id}")
        
        item = self.index['items'][item_id]
        
        if not keep_files:
            # 删除关联文件
            for key in ['cleaned_path', 'jsonl_path']:
                path = item.get(key)
                if path:
                    path_obj = Path(path)
                    if path_obj.exists():
                        path_obj.unlink()
                        print(f"  删除文件: {path_obj.name}")
        
        del self.index['items'][item_id]
        self._update_stats()
        self._save_index()
        
        print(f"✓ 已删除: {item_id}")
    
    def stats(self) -> Dict:
        """获取统计信息"""
        return self.index['stats']
    
    def _update_stats(self):
        """更新统计信息"""
        stats = {'total': 0, 'cleaned': 0, 'converted': 0}
        for item in self.index['items'].values():
            stats['total'] += 1
            stats[item['status']] += 1
        self.index['stats'] = stats
    
    def export_catalog(self, output_path: Optional[Union[str, Path]] = None) -> Path:
        """导出目录清单"""
        if output_path is None:
            output_path = self.base_path / f"catalog_{datetime.now().strftime('%Y%m%d')}.md"
        else:
            output_path = Path(output_path)
        
        lines = [
            "# 知识库目录",
            "",
            f"生成时间: {datetime.now().isoformat()}",
            "",
            "## 统计信息",
            "",
            f"- 总数: {self.index['stats']['total']}",
            f"- 已清洗: {self.index['stats']['cleaned']}",
            f"- 已转换: {self.index['stats']['converted']}",
            "",
            "## 文档列表",
            "",
            "| ID | 标题 | 类型 | 状态 | 更新时间 |",
            "|---|---|---|---|---|",
        ]
        
        for item in sorted(self.index['items'].values(), 
                          key=lambda x: x['updated_at'], reverse=True):
            # 完整打印ID / Print full ID
            title = item['title'][:40] if len(item['title']) > 40 else item['title']
            lines.append(
                f"| {item['id']} | {title} | {item['type']} | {item['status']} | {item['updated_at'][:10]} |"
            )
        
        output_path.write_text('\n'.join(lines), encoding='utf-8')
        print(f"✓ 目录已导出: {output_path}")
        return output_path


# CLI接口
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description='知识库管理工具 v2.0',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  # 添加清洗后的文件（自动读取ID）
  python knowledge_manager.py -b ~/llm-corpus add cleaned.md

  # 批量转换
  python knowledge_manager.py -b ~/llm-corpus convert

  # 查看统计
  python knowledge_manager.py -b ~/llm-corpus stats
        '''
    )
    
    parser.add_argument(
        '--base', '-b',
        default='~/llm-corpus/knowledge_base',
        help='知识库根目录 (默认: ~/llm-corpus/knowledge_base)'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # add命令（简化版，直接添加清洗文件）
    add_parser = subparsers.add_parser(
        'add',
        help='添加清洗后的Markdown文件（自动读取ID）'
    )
    add_parser.add_argument('file', help='清洗后的Markdown文件')
    add_parser.add_argument('--id', help='手动指定文档ID（可选）')
    add_parser.add_argument('--type', '-t', help='手动指定文档类型（可选）')
    
    # convert命令
    convert_parser = subparsers.add_parser(
        'convert',
        help='转换为JSONL'
    )
    convert_parser.add_argument('--id', '-i', help='指定文档ID（不指定则转换所有）')
    convert_parser.add_argument('--output', '-o', help='输出文件名')
    
    # restore命令
    restore_parser = subparsers.add_parser(
        'restore',
        help='从JSONL还原并添加到知识库'
    )
    restore_parser.add_argument('jsonl', help='JSONL文件路径')
    restore_parser.add_argument('--subdir', '-s', help='输出子目录')
    
    # list命令
    list_parser = subparsers.add_parser(
        'list',
        help='列出品目'
    )
    list_parser.add_argument('--status', choices=['cleaned', 'converted'])
    list_parser.add_argument('--type', '-t', help='按类型过滤')
    
    # search命令
    search_parser = subparsers.add_parser(
        'search',
        help='搜索知识库'
    )
    search_parser.add_argument('keyword', help='搜索关键词')
    
    # delete命令
    delete_parser = subparsers.add_parser(
        'delete',
        help='删除条目'
    )
    delete_parser.add_argument('id', help='文档ID')
    delete_parser.add_argument('--keep-files', action='store_true', help='保留文件')
    
    # stats命令
    stats_parser = subparsers.add_parser(
        'stats',
        help='显示统计信息'
    )
    
    # catalog命令
    catalog_parser = subparsers.add_parser(
        'catalog',
        help='导出目录清单'
    )
    catalog_parser.add_argument('--output', '-o', help='输出路径')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        exit(1)
    
    kb = KnowledgeBase(args.base)
    
    if args.command == 'add':
        kb.add(args.file, args.id, args.type)
    
    elif args.command == 'convert':
        kb.convert(args.id, args.output)
    
    elif args.command == 'restore':
        kb.restore(args.jsonl, args.subdir)
    
    elif args.command == 'list':
        items = kb.list(args.status, args.type)
        if items:
            print(f"\n{'ID':<22} {'标题':<35} {'类型':<15} {'状态':<10}")
            print("-" * 85)
            for item in items:
                id_short = item['id'][:20] + ".." if len(item['id']) > 20 else item['id']
                title = item['title'][:33] + ".." if len(item['title']) > 33 else item['title']
                print(f"{id_short:<22} {title:<35} {item['type']:<15} {item['status']:<10}")
            print(f"\n总计: {len(items)} 条")
        else:
            print("没有找到条目")
    
    elif args.command == 'search':
        results = kb.search(args.keyword)
        if results:
            print(f"\n搜索 '{args.keyword}' 找到 {len(results)} 条结果:")
            for item in results:
                print(f"  - {item['id'][:30]}... | {item['title']} | {item['type']}")
        else:
            print(f"未找到包含 '{args.keyword}' 的条目")
    
    elif args.command == 'delete':
        confirm = input(f"确定要删除 {args.id} 吗? [y/N]: ")
        if confirm.lower() == 'y':
            kb.delete(args.id, args.keep_files)
        else:
            print("已取消")
    
    elif args.command == 'stats':
        stats = kb.stats()
        print("\n知识库统计:")
        print(f"  总数:     {stats['total']}")
        print(f"  已清洗:   {stats['cleaned']}")
        print(f"  已转换:   {stats['converted']}")
    
    elif args.command == 'catalog':
        kb.export_catalog(args.output)
