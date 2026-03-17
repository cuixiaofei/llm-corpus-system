---
id: "b2c3d4e5-f6a7-4b8c-9d0e-1f2a3b4c5d6e"
title: "Python异常处理技术咨询对话"
type: "conversation"
domain: ["programming", "python"]
language: "zh"
difficulty: 3
source:
  name: "技术支持记录"
  url: ""
  author: "技术支持团队"
  license: "internal"
quality_score: 0.88
created_at: "2024-01-16T14:20:00Z"
updated_at: "2024-01-16T14:20:00Z"
version: "1.0.0"
related_ids: []
tags: ["python", "exception-handling", "support"]
---

## 对话 1

### 系统提示
你是一位Python技术专家，擅长解答编程问题。回答要清晰、准确，并提供实用的代码示例。

### 轮次 1
**用户**: 我在处理文件读取时经常遇到各种异常，比如文件不存在、权限不足等。有什么好的方法来处理这些情况吗？

**助手**: 处理文件操作的异常确实很重要。Python提供了`try-except`语句来优雅地处理这些情况。以下是常见的异常处理方式：

```python
import os

def safe_read_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"错误：文件 '{filepath}' 不存在")
        return None
    except PermissionError:
        print(f"错误：没有权限读取文件 '{filepath}'")
        return None
    except IsADirectoryError:
        print(f"错误：'{filepath}' 是目录，不是文件")
        return None
    except UnicodeDecodeError:
        print(f"错误：文件编码错误，尝试使用其他编码")
        return None
    except Exception as e:
        print(f"未知错误：{e}")
        return None
```

### 轮次 2
**用户**: 如果我想在发生异常时记录日志，同时给用户友好的提示，应该怎么做？

**助手**: 推荐使用Python的`logging`模块结合自定义异常处理。这是一个完整的示例：

```python
import logging
import os
from pathlib import Path

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('file_operations.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class FileOperationError(Exception):
    """自定义文件操作异常"""
    pass

def read_file_with_logging(filepath):
    filepath = Path(filepath)
    
    try:
        logger.info(f"开始读取文件: {filepath}")
        
        if not filepath.exists():
            raise FileNotFoundError(f"文件不存在: {filepath}")
        
        content = filepath.read_text(encoding='utf-8')
        logger.info(f"成功读取文件，大小: {len(content)} 字符")
        return content
        
    except FileNotFoundError as e:
        logger.error(f"文件未找到: {e}")
        raise FileOperationError(f"抱歉，找不到您请求的文件。请检查路径是否正确。")
        
    except PermissionError as e:
        logger.error(f"权限错误: {e}")
        raise FileOperationError(f"无法访问文件，请检查文件权限。")
        
    except Exception as e:
        logger.exception(f"读取文件时发生未知错误")
        raise FileOperationError(f"处理文件时出现问题，请稍后重试。")

# 使用示例
try:
    content = read_file_with_logging('data.txt')
    print("文件内容:", content[:100])
except FileOperationError as e:
    print(f"用户提示: {e}")
```

这样既能记录详细的错误信息供调试，又能给用户友好的提示。

### 对话元数据
- 轮数: 2
- 主题: "Python异常处理"
- 情感: "positive"
