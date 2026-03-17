#!/usr/bin/env python3
"""
LLM语料库转换器 v2.0
支持 Markdown ↔ JSONL 双向无损转换
"""

import json
import re
import uuid
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Union, Any
import yaml


class MarkdownParser:
    """Markdown文档解析器"""
    
    @staticmethod
    def parse_frontmatter(content: str) -> tuple:
        """解析YAML frontmatter"""
        pattern = r'^---\s*\n(.*?)\n---\s*\n(.*)$'
        match = re.match(pattern, content, re.DOTALL)
        
        if match:
            try:
                frontmatter = yaml.safe_load(match.group(1))
                body = match.group(2)
                return frontmatter, body
            except yaml.YAMLError as e:
                raise ValueError(f"YAML解析错误: {e}")
        else:
            # 没有frontmatter，生成默认的
            return None, content
    
    @staticmethod
    def parse_instruction_format(body: str) -> List[Dict]:
        """解析指令格式内容"""
        samples = []
        sample_pattern = r'##\s*样本\s*(\d+)\s*\n(.*?)(?=##\s*样本|\Z)'
        matches = re.findall(sample_pattern, body, re.DOTALL)
        
        for idx, sample_content in matches:
            sample = {}
            
            instruction_match = re.search(r'###\s*指令\s*\n(.*?)(?=###|\Z)', sample_content, re.DOTALL)
            if instruction_match:
                sample['instruction'] = instruction_match.group(1).strip()
            
            input_match = re.search(r'###\s*输入.*?\n(.*?)(?=###|\Z)', sample_content, re.DOTALL)
            if input_match:
                sample['input'] = input_match.group(1).strip()
            else:
                sample['input'] = ''
            
            output_match = re.search(r'###\s*回答\s*\n(.*?)(?=###|\Z)', sample_content, re.DOTALL)
            if output_match:
                sample['output'] = output_match.group(1).strip()
            
            samples.append(sample)
        
        return samples if samples else [{'content': body.strip()}]
    
    @staticmethod
    def parse_conversation_format(body: str) -> List[Dict]:
        """解析对话格式内容"""
        conversations = []
        conv_pattern = r'##\s*对话\s*(\d+)\s*\n(.*?)(?=##\s*对话|\Z)'
        matches = re.findall(conv_pattern, body, re.DOTALL)
        
        for idx, conv_content in matches:
            conversation = {'messages': []}
            
            # 提取系统提示
            system_match = re.search(r'###\s*系统提示\s*\n(.*?)(?=###|\Z)', conv_content, re.DOTALL)
            if system_match:
                conversation['messages'].append({
                    'role': 'system',
                    'content': system_match.group(1).strip()
                })
            
            # 提取对话轮次
            turn_pattern = r'###\s*轮次\s*(\d+)\s*\n(.*?)(?=###\s*轮次|###\s*对话元数据|\Z)'
            turn_matches = re.findall(turn_pattern, conv_content, re.DOTALL)
            
            for turn_idx, turn_content in turn_matches:
                user_match = re.search(r'\*\*用户\*\*:\s*(.*?)(?=\*\*助手|\Z)', turn_content, re.DOTALL)
                if user_match:
                    conversation['messages'].append({
                        'role': 'user',
                        'content': user_match.group(1).strip()
                    })
                
                assistant_match = re.search(r'\*\*助手\*\*:\s*(.*?)(?=\*\*用户|\Z)', turn_content, re.DOTALL)
                if assistant_match:
                    conversation['messages'].append({
                        'role': 'assistant',
                        'content': assistant_match.group(1).strip()
                    })
            
            conversations.append(conversation)
        
        return conversations if conversations else [{'content': body.strip()}]
    
    @staticmethod
    def parse_qa_format(body: str) -> List[Dict]:
        """解析问答格式内容"""
        qa_pairs = []
        qa_pattern = r'##\s*问答对\s*(\d+)\s*\n(.*?)(?=##\s*问答对|\Z)'
        matches = re.findall(qa_pattern, body, re.DOTALL)
        
        for idx, qa_content in matches:
            qa = {}
            
            question_match = re.search(r'###\s*问题\s*\n(.*?)(?=###|\Z)', qa_content, re.DOTALL)
            if question_match:
                qa['question'] = question_match.group(1).strip()
            
            answer_match = re.search(r'###\s*答案\s*\n(.*?)(?=###|\Z)', qa_content, re.DOTALL)
            if answer_match:
                qa['answer'] = answer_match.group(1).strip()
            
            qa_pairs.append(qa)
        
        return qa_pairs if qa_pairs else [{'content': body.strip()}]
    
    @staticmethod
    def parse_code_format(body: str) -> List[Dict]:
        """解析代码格式内容"""
        code_samples = []
        code_pattern = r'##\s*代码样本\s*(\d+)\s*\n(.*?)(?=##\s*代码样本|\Z)'
        matches = re.findall(code_pattern, body, re.DOTALL)
        
        for idx, code_content in matches:
            sample = {}
            
            task_match = re.search(r'###\s*任务描述\s*\n(.*?)(?=###|\Z)', code_content, re.DOTALL)
            if task_match:
                sample['task'] = task_match.group(1).strip()
            
            lang_match = re.search(r'###\s*编程语言\s*\n(\w+)', code_content)
            if lang_match:
                sample['language'] = lang_match.group(1).strip()
            
            code_block_match = re.search(r'###\s*代码\s*\n```(\w+)?\n(.*?)```', code_content, re.DOTALL)
            if code_block_match:
                sample['code'] = code_block_match.group(2).strip()
            
            code_samples.append(sample)
        
        return code_samples if code_samples else [{'content': body.strip()}]
    
    @staticmethod
    def parse_article_format(body: str) -> List[Dict]:
        """解析文章格式内容"""
        sections = []
        section_pattern = r'##\s*章节\s*(\d+)\s*\n(.*?)(?=##\s*章节|\Z)'
        matches = re.findall(section_pattern, body, re.DOTALL)
        
        for idx, section_content in matches:
            section = {}
            
            title_match = re.search(r'###\s*标题\s*\n(.*?)(?=###|\Z)', section_content, re.DOTALL)
            if title_match:
                section['title'] = title_match.group(1).strip()
            
            content_match = re.search(r'###\s*内容\s*\n(.*?)(?=###|\Z)', section_content, re.DOTALL)
            if content_match:
                section['content'] = content_match.group(1).strip()
            
            sections.append(section)
        
        return sections if sections else [{'content': body.strip()}]


class MarkdownToJsonlConverter:
    """Markdown到JSONL转换器"""
    
    def __init__(self):
        self.parser = MarkdownParser()
    
    def convert_file(self, markdown_path: Union[str, Path]) -> List[Dict]:
        """转换单个Markdown文件"""
        markdown_path = Path(markdown_path)
        
        if not markdown_path.exists():
            raise FileNotFoundError(f"文件不存在: {markdown_path}")
        
        content = markdown_path.read_text(encoding='utf-8')
        return self.convert_content(content)
    
    def convert_content(self, content: str) -> List[Dict]:
        """转换Markdown内容"""
        # 解析frontmatter和正文
        frontmatter, body = self.parser.parse_frontmatter(content)
        
        if frontmatter is None:
            # 生成默认元数据
            frontmatter = {
                'id': str(uuid.uuid4()),
                'title': 'Untitled',
                'type': 'instruction',
                'domain': [],
                'language': 'zh',
                'difficulty': 3,
                'source': {},
                'quality_score': 0.5,
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat(),
                'version': '1.0.0',
                'related_ids': [],
                'tags': []
            }
        
        doc_type = frontmatter.get('type', 'instruction')
        
        # 根据类型解析内容
        if doc_type == 'instruction':
            samples = self.parser.parse_instruction_format(body)
        elif doc_type == 'conversation':
            samples = self.parser.parse_conversation_format(body)
        elif doc_type == 'qa':
            samples = self.parser.parse_qa_format(body)
        elif doc_type == 'code':
            samples = self.parser.parse_code_format(body)
        elif doc_type == 'article':
            samples = self.parser.parse_article_format(body)
        else:
            samples = [{'content': body.strip()}]
        
        # 构建JSONL记录
        records = []
        for sample in samples:
            record = {
                'metadata': frontmatter,
                'data': sample
            }
            records.append(record)
        
        return records
    
    def convert_directory(self, dir_path: Union[str, Path], recursive: bool = True) -> List[Dict]:
        """转换整个目录的Markdown文件"""
        dir_path = Path(dir_path)
        all_records = []
        
        pattern = '**/*.md' if recursive else '*.md'
        for md_file in dir_path.glob(pattern):
            try:
                records = self.convert_file(md_file)
                all_records.extend(records)
            except Exception as e:
                print(f"转换失败 {md_file}: {e}")
        
        return all_records
    
    def save_to_jsonl(self, records: List[Dict], output_path: Union[str, Path]):
        """保存记录到JSONL文件"""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for record in records:
                f.write(json.dumps(record, ensure_ascii=False) + '\n')
        
        print(f"  已保存 {len(records)} 条记录到 {output_path.name}")


class JsonlToMarkdownConverter:
    """JSONL到Markdown转换器（逆向还原）"""
    
    def convert_file(self, jsonl_path: Union[str, Path]) -> List[str]:
        """转换JSONL文件为Markdown内容列表"""
        jsonl_path = Path(jsonl_path)
        
        if not jsonl_path.exists():
            raise FileNotFoundError(f"文件不存在: {jsonl_path}")
        
        markdown_contents = []
        with open(jsonl_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        record = json.loads(line)
                        md_content = self.convert_record(record)
                        markdown_contents.append(md_content)
                    except json.JSONDecodeError as e:
                        print(f"JSON解析错误: {e}")
        
        return markdown_contents
    
    def convert_record(self, record: Dict) -> str:
        """将单条JSONL记录转换为Markdown"""
        metadata = record.get('metadata', {})
        data = record.get('data', {})
        doc_type = metadata.get('type', 'instruction')
        
        # 构建frontmatter
        frontmatter_yaml = yaml.dump(metadata, allow_unicode=True, sort_keys=False)
        
        # 根据类型构建正文
        if doc_type == 'instruction':
            body = self._build_instruction_body(data)
        elif doc_type == 'conversation':
            body = self._build_conversation_body(data)
        elif doc_type == 'qa':
            body = self._build_qa_body(data)
        elif doc_type == 'code':
            body = self._build_code_body(data)
        elif doc_type == 'article':
            body = self._build_article_body(data)
        else:
            body = data.get('content', '')
        
        # 组合完整Markdown
        markdown = f"---\n{frontmatter_yaml}---\n\n{body}"
        return markdown
    
    def _build_instruction_body(self, data: Dict) -> str:
        """构建指令格式正文"""
        body = "## 样本 1\n\n"
        
        if 'instruction' in data:
            body += f"### 指令\n{data['instruction']}\n\n"
        
        if data.get('input'):
            body += f"### 输入\n{data['input']}\n\n"
        
        if 'output' in data:
            body += f"### 回答\n{data['output']}\n\n"
        
        return body
    
    def _build_conversation_body(self, data: Dict) -> str:
        """构建对话格式正文"""
        body = "## 对话 1\n\n"
        
        messages = data.get('messages', [])
        turn_count = 0
        current_turn = ""
        
        for msg in messages:
            if msg['role'] == 'system':
                body += f"### 系统提示\n{msg['content']}\n\n"
            elif msg['role'] == 'user':
                if current_turn:
                    body += current_turn + "\n"
                turn_count += 1
                current_turn = f"### 轮次 {turn_count}\n**用户**: {msg['content']}\n\n"
            elif msg['role'] == 'assistant':
                current_turn += f"**助手**: {msg['content']}\n"
        
        if current_turn:
            body += current_turn + "\n"
        
        return body
    
    def _build_qa_body(self, data: Dict) -> str:
        """构建问答格式正文"""
        body = "## 问答对 1\n\n"
        
        if 'question' in data:
            body += f"### 问题\n{data['question']}\n\n"
        
        if 'answer' in data:
            body += f"### 答案\n{data['answer']}\n\n"
        
        return body
    
    def _build_code_body(self, data: Dict) -> str:
        """构建代码格式正文"""
        body = "## 代码样本 1\n\n"
        
        if 'task' in data:
            body += f"### 任务描述\n{data['task']}\n\n"
        
        if 'language' in data:
            body += f"### 编程语言\n{data['language']}\n\n"
        
        if 'code' in data:
            lang = data.get('language', '')
            body += f"### 代码\n```{lang}\n{data['code']}\n```\n\n"
        
        return body
    
    def _build_article_body(self, data: Dict) -> str:
        """构建文章格式正文"""
        body = "## 章节 1\n\n"
        
        if 'title' in data:
            body += f"### 标题\n{data['title']}\n\n"
        
        if 'content' in data:
            body += f"### 内容\n{data['content']}\n\n"
        
        return body
    
    def save_markdown(self, contents: List[str], output_dir: Union[str, Path], 
                      prefix: str = "restored") -> List[Path]:
        """保存Markdown内容到文件"""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        saved_files = []
        for i, content in enumerate(contents):
            # 从内容中提取ID作为文件名
            id_match = re.search(r'^id:\s*"([^"]+)"', content, re.MULTILINE)
            if id_match:
                filename = f"{id_match.group(1)}.md"
            else:
                filename = f"{prefix}_{i+1:04d}.md"
            
            output_path = output_dir / filename
            output_path.write_text(content, encoding='utf-8')
            saved_files.append(output_path)
        
        return saved_files


# 便捷函数
def markdown_to_jsonl(input_path: Union[str, Path], output_path: Union[str, Path]):
    """便捷函数：Markdown转JSONL"""
    converter = MarkdownToJsonlConverter()
    input_path = Path(input_path)
    
    if input_path.is_file():
        records = converter.convert_file(input_path)
    else:
        records = converter.convert_directory(input_path)
    
    converter.save_to_jsonl(records, output_path)
    return len(records)


def jsonl_to_markdown(input_path: Union[str, Path], output_dir: Union[str, Path]):
    """便捷函数：JSONL转Markdown"""
    converter = JsonlToMarkdownConverter()
    contents = converter.convert_file(input_path)
    saved_files = converter.save_markdown(contents, output_dir)
    return len(saved_files)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='LLM语料库转换工具')
    parser.add_argument('command', choices=['to-jsonl', 'to-markdown'], 
                       help='转换方向')
    parser.add_argument('input', help='输入路径')
    parser.add_argument('output', help='输出路径')
    
    args = parser.parse_args()
    
    if args.command == 'to-jsonl':
        count = markdown_to_jsonl(args.input, args.output)
        print(f"转换完成: {count} 条记录")
    else:
        count = jsonl_to_markdown(args.input, args.output)
        print(f"还原完成: {count} 个文件")
