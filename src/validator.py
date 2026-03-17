#!/usr/bin/env python3
"""
Markdown格式验证工具
用于验证清洗后的文件是否符合规范
"""

import re
import yaml
from pathlib import Path
from typing import List, Dict, Optional, Tuple


class MarkdownValidator:
    """Markdown格式验证器"""
    
    # 必需的元数据字段
    REQUIRED_FIELDS = ['id', 'title', 'type', 'domain', 'language', 'source']
    
    # 支持的文档类型
    VALID_TYPES = ['instruction', 'conversation', 'qa', 'code', 'article']
    
    def __init__(self):
        self.errors = []
        self.warnings = []
    
    def validate(self, content: str) -> Tuple[bool, List[str], List[str]]:
        """
        验证Markdown内容
        
        Returns:
            (是否通过, 错误列表, 警告列表)
        """
        self.errors = []
        self.warnings = []
        
        # 检查是否有代码块包裹
        if content.strip().startswith('```markdown'):
            self.errors.append("文件开头有多余的代码块标记 ```markdown，请删除")
        if content.strip().endswith('```'):
            self.errors.append("文件结尾有多余的代码块闭合标记 ```，请删除")
        
        # 解析frontmatter
        frontmatter, body = self._parse_frontmatter(content)
        
        if frontmatter is None:
            self.errors.append("缺少YAML frontmatter，文件必须以 --- 开头")
            return False, self.errors, self.warnings
        
        # 验证必需字段
        self._validate_required_fields(frontmatter)
        
        # 验证字段格式
        self._validate_field_formats(frontmatter)
        
        # 验证正文内容
        self._validate_body(body, frontmatter.get('type', 'unknown'))
        
        return len(self.errors) == 0, self.errors, self.warnings
    
    def validate_file(self, file_path: Path) -> Tuple[bool, List[str], List[str]]:
        """验证文件"""
        content = file_path.read_text(encoding='utf-8')
        return self.validate(content)
    
    def _parse_frontmatter(self, content: str) -> Tuple[Optional[Dict], str]:
        """解析YAML frontmatter"""
        pattern = r'^---\s*\n(.*?)\n---\s*\n(.*)$'
        match = re.match(pattern, content, re.DOTALL)
        
        if match:
            try:
                frontmatter = yaml.safe_load(match.group(1))
                body = match.group(2)
                return frontmatter, body
            except yaml.YAMLError as e:
                self.errors.append(f"YAML解析错误: {e}")
                return None, content
        return None, content
    
    def _validate_required_fields(self, frontmatter: Dict):
        """验证必需字段"""
        for field in self.REQUIRED_FIELDS:
            if field not in frontmatter:
                self.errors.append(f"缺少必需字段: {field}")
        
        # 检查source字段的子字段
        if 'source' in frontmatter:
            source = frontmatter['source']
            if not isinstance(source, dict):
                self.errors.append("source字段必须是对象类型")
            elif 'name' not in source:
                self.warnings.append("source字段缺少name子字段")
    
    def _validate_field_formats(self, frontmatter: Dict):
        """验证字段格式"""
        # 验证id格式（UUID格式）
        if 'id' in frontmatter:
            id_value = frontmatter['id']
            uuid_pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
            if not re.match(uuid_pattern, id_value, re.IGNORECASE):
                self.warnings.append(f"id字段不是标准UUID格式: {id_value}")
        
        # 验证type字段
        if 'type' in frontmatter:
            doc_type = frontmatter['type']
            if doc_type not in self.VALID_TYPES:
                self.errors.append(f"不支持的文档类型: {doc_type}，必须是 {self.VALID_TYPES} 之一")
        
        # 验证domain字段
        if 'domain' in frontmatter:
            domain = frontmatter['domain']
            if not isinstance(domain, list):
                self.errors.append("domain字段必须是数组类型")
        
        # 验证language字段
        if 'language' in frontmatter:
            lang = frontmatter['language']
            if lang not in ['zh', 'en', 'zh-en', 'en-zh']:
                self.warnings.append(f"不常见的语言标记: {lang}")
        
        # 验证quality_score
        if 'quality_score' in frontmatter:
            score = frontmatter['quality_score']
            if not isinstance(score, (int, float)) or score < 0 or score > 1:
                self.warnings.append(f"quality_score应在0-1之间: {score}")
    
    def _validate_body(self, body: str, doc_type: str):
        """验证正文内容"""
        if not body.strip():
            self.errors.append("正文内容为空")
            return
        
        # 根据类型验证
        if doc_type == 'instruction':
            if '### 指令' not in body:
                self.warnings.append("instruction类型建议包含'### 指令'部分")
            if '### 回答' not in body:
                self.warnings.append("instruction类型建议包含'### 回答'部分")
        
        elif doc_type == 'conversation':
            if '### 系统提示' not in body:
                self.warnings.append("conversation类型建议包含'### 系统提示'部分")
            if '**用户**:' not in body or '**助手**:' not in body:
                self.warnings.append("conversation类型应包含用户和助手的对话标记")
        
        elif doc_type == 'qa':
            if '### 问题' not in body:
                self.warnings.append("qa类型建议包含'### 问题'部分")
            if '### 答案' not in body:
                self.warnings.append("qa类型建议包含'### 答案'部分")
        
        elif doc_type == 'code':
            if '### 代码' not in body:
                self.warnings.append("code类型建议包含'### 代码'部分")


def validate_file(file_path: str) -> bool:
    """验证单个文件"""
    path = Path(file_path)
    if not path.exists():
        print(f"✗ 文件不存在: {file_path}")
        return False
    
    print(f"\n验证文件: {path.name}")
    print("-" * 50)
    
    validator = MarkdownValidator()
    is_valid, errors, warnings = validator.validate_file(path)
    
    if errors:
        print("\n错误:")
        for error in errors:
            print(f"  ✗ {error}")
    
    if warnings:
        print("\n警告:")
        for warning in warnings:
            print(f"  ⚠ {warning}")
    
    if is_valid and not warnings:
        print("✓ 验证通过，格式正确")
    elif is_valid:
        print("\n✓ 验证通过，但有警告")
    else:
        print("\n✗ 验证失败，请修复错误")
    
    return is_valid


def validate_directory(dir_path: str, recursive: bool = True) -> Dict:
    """验证目录中的所有Markdown文件"""
    path = Path(dir_path)
    if not path.exists():
        print(f"目录不存在: {dir_path}")
        return {}
    
    pattern = '**/*.md' if recursive else '*.md'
    files = list(path.glob(pattern))
    
    results = {'valid': 0, 'invalid': 0, 'warnings': 0}
    
    print(f"\n验证目录: {path}")
    print(f"找到 {len(files)} 个Markdown文件\n")
    
    for file_path in files:
        validator = MarkdownValidator()
        is_valid, errors, warnings = validator.validate_file(file_path)
        
        status = "✓" if is_valid else "✗"
        warn_mark = "⚠" if warnings else " "
        
        print(f"{status}{warn_mark} {file_path.name}")
        
        if is_valid:
            results['valid'] += 1
        else:
            results['invalid'] += 1
        
        if warnings:
            results['warnings'] += 1
    
    print(f"\n{'='*50}")
    print(f"验证完成: {results['valid']} 通过, {results['invalid']} 失败, {results['warnings']} 有警告")
    
    return results


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Markdown格式验证工具')
    parser.add_argument('path', help='要验证的文件或目录')
    parser.add_argument('--recursive', '-r', action='store_true', help='递归验证目录')
    
    args = parser.parse_args()
    
    path = Path(args.path)
    
    if path.is_file():
        validate_file(str(path))
    elif path.is_dir():
        validate_directory(str(path), args.recursive)
    else:
        print(f"路径不存在: {args.path}")
