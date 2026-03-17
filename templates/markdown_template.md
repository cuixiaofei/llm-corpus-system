# LLM语料库Markdown模板规范

## 概述

本文档定义了用于大语言模型训练的Markdown格式规范。所有语料必须严格遵循此格式，以确保无损转换为JSONL格式。

---

## 文件头部元数据（必须）

每个Markdown文件必须以YAML frontmatter开头：

```yaml
---
# 唯一标识符（必须）
id: "uuid-xxx-xxx"

# 文档标题（必须）
title: "文档标题"

# 文档类型（必须）
# 可选: instruction, conversation, qa, article, code, mixed
type: "instruction"

# 领域标签（必须）
domain: ["technology", "programming"]

# 语言（必须）
language: "zh"

# 难度等级（可选）
# 1-5, 1最简单, 5最专业
difficulty: 3

# 来源信息（必须）
source:
  name: "来源名称"
  url: "https://example.com/source"
  author: "作者名"
  license: "CC-BY-SA-4.0"

# 质量评分（可选）
quality_score: 0.85

# 创建和更新时间
created_at: "2024-01-15T10:30:00Z"
updated_at: "2024-01-15T10:30:00Z"

# 版本控制
version: "1.0.0"

# 关联文档（可选）
related_ids: ["uuid-aaa-aaa", "uuid-bbb-bbb"]

# 自定义标签（可选）
tags: ["machine-learning", "tutorial"]
---
```

---

## 内容格式规范

### 1. 指令跟随格式 (type: instruction)

用于监督微调(SFT)的指令-回答对：

```markdown
## 样本 1

### 指令
[清晰的任务描述]

### 输入（可选）
[上下文或补充信息]

### 回答
[期望的输出内容]

### 元数据
- 角色: "assistant"
- 风格: "professional"
- 长度: "medium"
```

### 2. 对话格式 (type: conversation)

用于多轮对话训练：

```markdown
## 对话 1

### 系统提示
[设定AI角色的系统级指令]

### 轮次 1
**用户**: [用户输入]
**助手**: [助手回复]

### 轮次 2
**用户**: [用户输入]
**助手**: [助手回复]

### 对话元数据
- 轮数: 2
- 主题: "技术支持"
- 情感: "neutral"
```

### 3. 问答格式 (type: qa)

用于知识问答训练：

```markdown
## 问答对 1

### 问题
[问题内容]

### 答案
[详细答案]

### 参考来源
- [来源1](链接1)
- [来源2](链接2)

### 元数据
- 问题类型: "factual"
- 置信度: "high"
```

### 4. 文章格式 (type: article)

用于预训练或长文本理解：

```markdown
## 章节 1

### 标题
[章节标题]

### 内容
[正文内容，可包含markdown格式]

### 摘要
[内容摘要]

### 关键词
[关键词1, 关键词2, 关键词3]
```

### 5. 代码格式 (type: code)

用于代码生成和理解训练：

```markdown
## 代码样本 1

### 任务描述
[代码需要完成的功能]

### 编程语言
python

### 代码
```python
def example():
    pass
```

### 解释
[代码的详细解释]

### 测试用例
```python
assert example() == expected
```

### 元数据
- 复杂度: "medium"
- 应用场景: "data-processing"
```

---

## 格式规则

### 必须遵守

1. **编码**: 统一使用UTF-8
2. **换行**: 使用LF (\n)，而非CRLF
3. **缩进**: 使用2个空格，而非Tab
4. **标题层级**: 最高使用h2 (##)，h1保留给文档标题
5. **代码块**: 必须指定语言
6. **链接**: 使用相对路径或完整URL
7. **图片**: 使用描述性alt文本，路径可为空

### 禁止事项

1. 不要使用HTML标签
2. 不要使用emoji
3. 不要包含个人身份信息(PII)
4. 不要包含敏感或有害内容
5. 不要包含不可打印字符

---

## JSONL转换映射

| Markdown元素 | JSONL字段 | 说明 |
|-------------|----------|------|
| YAML frontmatter | `metadata` | 完整元数据对象 |
| 指令/问题 | `instruction` / `messages[0].content` | 用户输入 |
| 回答/答案 | `output` / `messages[1].content` | 期望输出 |
| 系统提示 | `system` | 系统级设定 |
| 对话轮次 | `messages` 数组 | 对话历史 |

### 标准JSONL格式示例

**指令格式**:
```json
{
  "metadata": {...},
  "instruction": "...",
  "input": "...",
  "output": "...",
  "system": "..."
}
```

**对话格式**:
```json
{
  "metadata": {...},
  "messages": [
    {"role": "system", "content": "..."},
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
  ]
}
```

---

## 验证清单

在提交前，请确认：

- [ ] YAML frontmatter完整且格式正确
- [ ] id字段唯一且有效
- [ ] type字段在允许范围内
- [ ] 所有必需字段已填写
- [ ] 内容无格式错误
- [ ] 无敏感信息泄露
- [ ] 代码块指定了语言
- [ ] 链接有效且可访问
