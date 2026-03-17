---
id: "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"
title: "Python文件读取最佳实践"
type: "instruction"
domain: ["programming", "python"]
language: "zh"
difficulty: 2
source:
  name: "Python官方文档"
  url: "https://docs.python.org/3/tutorial/inputoutput.html"
  author: "Python Software Foundation"
  license: "PSF License"
quality_score: 0.92
created_at: "2024-01-15T10:30:00Z"
updated_at: "2024-01-15T10:30:00Z"
version: "1.0.0"
related_ids: []
tags: ["python", "file-io", "best-practices", "tutorial"]
---

## 样本 1

### 指令
在Python中如何安全、高效地读取文件内容？请介绍不同的方法及其适用场景。

### 输入
无

### 回答
Python提供了多种读取文件的方法，根据场景选择合适的方式：

**方法1：基础方式（适合简单场景）**
```python
f = open('test.txt', 'r', encoding='utf-8')
content = f.read()
f.close()
```
注意：必须手动调用`close()`，否则可能导致资源泄漏。

**方法2：推荐方式（使用with语句）**
```python
with open('test.txt', 'r', encoding='utf-8') as f:
    content = f.read()
```
优势：
- 自动关闭文件，避免资源泄漏
- 代码更简洁，异常处理更优雅
- 即使发生错误也能确保文件被正确关闭

**方法3：逐行读取（适合大文件）**
```python
with open('large_file.txt', 'r', encoding='utf-8') as f:
    for line in f:
        process_line(line.strip())
```
优势：内存占用低，可处理GB级文件

**方法4：读取所有行到列表**
```python
with open('test.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()
```
适用：需要随机访问行内容时

**最佳实践建议：**
1. 始终指定`encoding`参数（推荐utf-8）
2. 优先使用`with`语句
3. 大文件使用逐行读取
4. 二进制文件使用'rb'模式

### 元数据
- 角色: "assistant"
- 风格: "professional"
- 长度: "medium"
