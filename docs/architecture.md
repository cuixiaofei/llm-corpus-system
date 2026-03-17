# 系统架构文档

## 设计哲学

### 文件即数据库

本系统采用"文件即数据库"的设计理念：
- **简单性**: 无需数据库安装和配置
- **可移植性**: 文件可以在任何系统间移动
- **版本友好**: 天然支持Git版本控制
- **透明性**: 数据存储格式一目了然

### 隐私优先

- 敏感配置完全隔离
- 自动PII检测和脱敏
- 本地处理，无需上传

### 无损转换

- 正向转换和逆向还原完全对称
- 元数据完整保留
- 支持任意次往返转换

## 核心组件

### 1. Markdown模板系统

```
┌────────────────────────────────────────┐
│           Markdown模板系统             │
├────────────────────────────────────────┤
│  YAML Frontmatter（元数据）            │
│  ├── id: 唯一标识符                    │
│  ├── type: 文档类型                    │
│  ├── domain: 领域标签                  │
│  ├── source: 来源信息                  │
│  └── ...                               │
│                                        │
│  Body（内容）                          │
│  ├── 结构化章节                        │
│  ├── 标准化格式                        │
│  └── 类型特定字段                      │
└────────────────────────────────────────┘
```

### 2. 转换引擎

```
┌────────────────────────────────────────┐
│            转换引擎架构                │
├────────────────────────────────────────┤
│                                        │
│  MarkdownParser                        │
│  ├── parse_frontmatter()               │
│  ├── parse_instruction_format()        │
│  ├── parse_conversation_format()       │
│  ├── parse_qa_format()                 │
│  ├── parse_code_format()               │
│  └── parse_article_format()            │
│                                        │
│  MarkdownToJsonlConverter              │
│  ├── convert_file()                    │
│  ├── convert_directory()               │
│  └── save_to_jsonl()                   │
│                                        │
│  JsonlToMarkdownConverter              │
│  ├── convert_file()                    │
│  ├── convert_record()                  │
│  └── save_markdown()                   │
│                                        │
└────────────────────────────────────────┘
```

### 3. 知识库管理器

```
┌────────────────────────────────────────┐
│          知识库管理器架构              │
├────────────────────────────────────────┤
│                                        │
│  KnowledgeBase                         │
│  ├── 目录结构管理                      │
│  │   ├── raw/                          │
│  │   ├── cleaned/                      │
│  │   └── jsonl/                        │
│  │                                       │
│  ├── 索引系统                          │
│  │   └── kb_index.json                 │
│  │                                       │
│  ├── 核心操作                          │
│  │   ├── add_raw()                     │
│  │   ├── add_cleaned()                 │
│  │   ├── convert_to_jsonl()            │
│  │   ├── restore_from_jsonl()          │
│  │   └── delete()                      │
│  │                                       │
│  └── 查询功能                          │
│      ├── get_item()                    │
│      ├── list_items()                  │
│      └── search()                      │
│                                        │
│  BatchProcessor                        │
│  ├── batch_add()                       │
│  ├── batch_convert()                   │
│  └── batch_restore()                   │
│                                        │
└────────────────────────────────────────┘
```

## 数据流

### 正向流程（准备训练数据）

```
原始文本
    ↓
[AI清洗] ──(使用ai_cleaning_prompt.md)──→ Markdown文件
    ↓
[添加到知识库] ──(knowledge_manager.add_cleaned)──→ 知识库条目
    ↓
[转换为JSONL] ──(MarkdownToJsonlConverter)──→ JSONL文件
    ↓
[训练] ──(mlx_lm)──→ 微调模型
```

### 逆向流程（恢复知识库）

```
外部JSONL
    ↓
[逆向还原] ──(JsonlToMarkdownConverter)──→ Markdown文件
    ↓
[添加到知识库] ──(knowledge_manager.add_cleaned)──→ 知识库条目
    ↓
[管理和编辑] ──(知识库管理器)──→ 更新后的知识库
```

## 存储格式

### Markdown格式

```markdown
---
id: "uuid-xxx-xxx"
title: "文档标题"
type: "instruction"
domain: ["technology"]
language: "zh"
difficulty: 3
source:
  name: "来源"
  url: "https://..."
  author: "作者"
  license: "MIT"
quality_score: 0.85
created_at: "2024-01-15T10:30:00Z"
updated_at: "2024-01-15T10:30:00Z"
version: "1.0.0"
related_ids: []
tags: ["python", "tutorial"]
---

## 样本 1

### 指令
...

### 输入
...

### 回答
...

### 元数据
- 角色: "assistant"
- 风格: "professional"
```

### JSONL格式

```json
{
  "metadata": {
    "id": "uuid-xxx-xxx",
    "title": "文档标题",
    "type": "instruction",
    ...
  },
  "data": {
    "instruction": "...",
    "input": "...",
    "output": "...",
    "sample_metadata": {...}
  }
}
```

### 索引格式

```json
{
  "items": {
    "doc_xxx": {
      "id": "doc_xxx",
      "title": "...",
      "type": "instruction",
      "source_path": "...",
      "cleaned_path": "...",
      "jsonl_path": "...",
      "status": "converted",
      "created_at": "...",
      "updated_at": "...",
      "checksum": "...",
      "metadata": {...}
    }
  },
  "stats": {
    "total": 100,
    "raw": 20,
    "cleaned": 30,
    "converted": 50
  }
}
```

## 隐私隔离策略

### 配置分层

```
┌────────────────────────────────────────┐
│         配置分层架构                   │
├────────────────────────────────────────┤
│                                        │
│  公开配置（代码仓库）                  │
│  ├── model_config.yaml                 │
│  │   └── 模型参数（非敏感）            │
│  └── markdown_template.md              │
│      └── 格式规范（非敏感）            │
│                                        │
│  私有配置（本地存储）                  │
│  ├── privacy_config.yaml               │
│  │   ├── 本地路径                      │
│  │   ├── 网络配置                      │
│  │   └── API密钥                       │
│  └── .env（可选）                      │
│      └── 环境变量                      │
│                                        │
└────────────────────────────────────────┘
```

### 敏感信息列表

| 类别 | 示例 | 存储位置 |
|------|------|----------|
| 文件路径 | `/Users/name/data/` | privacy_config.yaml |
| 网络地址 | `192.168.1.100` | privacy_config.yaml |
| API密钥 | `sk-xxx...` | privacy_config.yaml / .env |
| 个人信息 | 姓名、邮箱 | 自动脱敏 |
| 访问凭证 | 用户名/密码 | privacy_config.yaml |

## 扩展点

### 1. 新增文档类型

要支持新的文档类型，需要：

1. 在 `MarkdownParser` 中添加解析方法
2. 在 `JsonlToMarkdownConverter` 中添加构建方法
3. 更新模板文档
4. 更新AI清洗Prompt

```python
# 示例：添加新的文档类型
def parse_new_format(self, body: str) -> List[Dict]:
    """解析新格式"""
    samples = []
    # 实现解析逻辑
    return samples

def _build_new_body(self, data: Dict) -> str:
    """构建新格式正文"""
    body = ""
    # 实现构建逻辑
    return body
```

### 2. 自定义处理器

```python
from knowledge_manager import KnowledgeBase

class CustomProcessor:
    def __init__(self, kb: KnowledgeBase):
        self.kb = kb
    
    def custom_process(self, item_id: str):
        item = self.kb.get_item(item_id)
        # 自定义处理逻辑
        pass
```

### 3. 集成外部服务

在 `privacy_config.yaml` 中配置外部服务：

```yaml
services:
  vector_db:
    enabled: true
    host: "localhost"
    port: 6333
    api_key: "${VECTOR_DB_KEY}"
```

## 性能考虑

### 内存管理

- 大文件使用流式处理
- 批量转换时控制批次大小
- 索引使用延迟加载

### 存储优化

- 使用文件校验和避免重复存储
- JSONL使用行压缩（可选）
- 定期清理临时文件

### 并发处理

- 文件I/O使用异步（可选）
- 批处理支持多线程
- 索引更新使用写锁

## 安全考虑

### 输入验证

- 文件类型白名单
- 路径遍历防护
- 内容大小限制

### 数据保护

- PII自动检测
- 敏感信息脱敏
- 访问日志记录

### 错误处理

- 优雅降级
- 详细错误信息
- 恢复机制

## 监控和日志

### 关键指标

- 文件处理数量
- 转换成功率
- 平均处理时间
- 存储使用情况

### 日志级别

- ERROR: 系统错误
- WARNING: 需要注意的问题
- INFO: 正常操作信息
- DEBUG: 详细调试信息

## 未来架构演进

### 阶段1: 文件系统（当前）
- 纯文件存储
- 本地处理
- 单用户

### 阶段2: 数据库增强
- SQLite/PostgreSQL元数据
- 全文搜索
- 多用户支持

### 阶段3: 服务化
- REST API
- Web界面
- 分布式处理

### 阶段4: 云原生
- 容器化部署
- 对象存储
- 弹性伸缩
