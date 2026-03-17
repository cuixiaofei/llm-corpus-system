# LLM语料准备系统 v1.0
# LLM Corpus Preparation System v1.0

一个专为大型语言模型训练设计的语料库准备和管理系统。
A corpus preparation and management system designed for large language model training.

支持 Markdown ↔ JSONL 双向无损转换，提供完整的知识库管理功能。
Supports bidirectional lossless conversion between Markdown and JSONL, providing complete knowledge base management functionality.

---

## 核心特性 / Core Features

### 1. 文件即数据库 / File-as-Database
无需复杂的数据库配置。
No complex database configuration required.

Markdown文件直接作为知识库存储。
Markdown files serve directly as knowledge base storage.

完整的索引和元数据管理。
Complete indexing and metadata management.

### 2. AI清洗Prompt / AI Cleaning Prompt
标准化的文本清洗流程。
Standardized text cleaning workflow.

隐私信息自动脱敏。
Automatic PII (Personally Identifiable Information) desensitization.

多种文档类型模板支持。
Support for multiple document type templates.

### 3. 双向无损转换 / Bidirectional Lossless Conversion
**正向转换**: Markdown → JSONL（训练格式）
**Forward conversion**: Markdown → JSONL (training format)

**逆向还原**: JSONL → Markdown（知识库恢复）
**Reverse restoration**: JSONL → Markdown (knowledge base recovery)

确保数据完整性和可追溯性。
Ensures data integrity and traceability.

### 4. 隐私隔离策略 / Privacy Isolation Strategy
敏感配置独立存储。
Sensitive configurations stored separately.

路径、IP等信息与代码分离。
Paths, IPs, and other information separated from code.

支持多环境配置。
Supports multi-environment configuration.

### 5. 简洁管理工具 / Simple Management Tools
命令行管理界面。
Command-line management interface.

批量处理能力。
Batch processing capability.

实时统计和监控。
Real-time statistics and monitoring.

---

## 项目结构 / Project Structure

```
llm-corpus-system/
├── llm_corpus.py              # 主入口脚本 / Main entry script
├── src/                       # 源代码 / Source code
│   ├── converter.py           # Markdown ↔ JSONL 转换器 / Converter
│   ├── knowledge_manager.py   # 知识库管理器 / Knowledge base manager
│   └── validator.py           # 格式验证器 / Format validator
├── templates/                 # 模板文件 / Template files
│   ├── markdown_template.md   # Markdown格式规范 / Format specification
│   └── ai_cleaning_prompt.md  # AI清洗Prompt模板 / AI cleaning prompt
├── config/                    # 配置文件 / Configuration files
│   ├── base.yaml              # 基础路径配置 / Base path configuration
│   ├── privacy_config.yaml    # 隐私隔离配置 / Privacy configuration
│   └── model_config.yaml      # 模型训练配置 / Model training configuration
├── examples/                  # 示例文件 / Example files
│   ├── example_instruction.md
│   ├── example_conversation.md
│   ├── example_code.md
│   └── example_political_criticism.md
├── docs/                      # 文档 / Documentation
│   ├── architecture.md        # 架构文档 / Architecture document
│   ├── quickstart.md          # 快速开始 / Quick start
│   └── roadmap.md             # 路线图 / Roadmap
└── knowledge_base/            # 知识库目录（自动创建）/ Knowledge base (auto-created)
    ├── cleaned/               # 清洗后文件 / Cleaned files
    └── jsonl/                 # JSONL输出 / JSONL output
```

---

## 快速开始 / Quick Start

### 1. 环境准备 / Environment Setup

```bash
# 安装依赖 / Install dependencies
pip install pyyaml

# 初始化知识库 / Initialize knowledge base
python llm_corpus.py init -p ~/llm-corpus
```

### 2. 验证文件格式 / Validate File Format

```bash
python llm_corpus.py validate chat_cleaned.md
```

### 3. 添加清洗后的文件（自动读取ID）/ Add Cleaned File (Auto-read ID)

```bash
python llm_corpus.py add chat_cleaned.md
```

输出示例 / Example output:
```
✓ 已添加到知识库 / Added to knowledge base: 8f47a2b1-9c3e-4d8f-a1b2-c3d4e5f67890
  标题 / Title: 政治批评理论与实践...
  类型 / Type: conversation
```

### 4. 转换为JSONL格式 / Convert to JSONL Format

```bash
# 转换单个文件 / Convert single file
python llm_corpus.py convert -i 8f47a2b1-9c3e-4d8f-a1b2-c3d4e5f67890

# 批量转换所有cleaned文件 / Batch convert all cleaned files
python llm_corpus.py convert -o my_corpus
```

### 5. 查看统计信息 / View Statistics

```bash
python llm_corpus.py stats
```

---

## 命令参考 / Command Reference

| 命令 / Command | 说明 / Description | 示例 / Example |
|---|---|---|
| `init` | 初始化知识库 / Initialize knowledge base | `python llm_corpus.py init -p ~/llm-corpus` |
| `validate` | 验证文件格式 / Validate file format | `python llm_corpus.py validate file.md` |
| `add` | 添加清洗文件 / Add cleaned file | `python llm_corpus.py add file.md` |
| `convert` | 转换为JSONL / Convert to JSONL | `python llm_corpus.py convert -o my_corpus` |
| `restore` | 从JSONL还原 / Restore from JSONL | `python llm_corpus.py restore file.jsonl` |
| `list` | 列出品目 / List items | `python llm_corpus.py list` |
| `search` | 搜索 / Search | `python llm_corpus.py search keyword` |
| `delete` | 删除条目 / Delete item | `python llm_corpus.py delete id` |
| `stats` | 显示统计 / Show statistics | `python llm_corpus.py stats` |
| `catalog` | 导出目录 / Export catalog | `python llm_corpus.py catalog` |
| `to-jsonl` | Markdown转JSONL / Markdown to JSONL | `python llm_corpus.py to-jsonl input.md output.jsonl` |
| `to-markdown` | JSONL转Markdown / JSONL to Markdown | `python llm_corpus.py to-markdown input.jsonl output_dir/` |

---

## 工作流程 / Workflow

```
原始文本 / Raw text
    ↓
[AI清洗 / AI Cleaning] ──(使用Prompt模板 / Using prompt template)──→ Markdown文件 / Markdown file
    ↓
[验证 / Validation] ──(llm_corpus.py validate)──→ 检查格式 / Check format
    ↓
[添加 / Add] ──(llm_corpus.py add)──→ 知识库条目 / Knowledge base entry
    ↓
[转换 / Convert] ──(llm_corpus.py convert)──→ JSONL训练数据 / JSONL training data
```

---

## 文档类型支持 / Supported Document Types

| 类型 / Type | 说明 / Description | 适用场景 / Use Case |
|---|---|---|
| `instruction` | 指令-回答格式 / Instruction-answer format | SFT微调、指令跟随训练 / SFT fine-tuning, instruction following |
| `conversation` | 多轮对话格式 / Multi-turn conversation format | 对话模型训练 / Conversation model training |
| `qa` | 问答对格式 / Q&A pair format | 知识问答训练 / Knowledge Q&A training |
| `code` | 代码示例格式 / Code example format | 代码生成模型训练 / Code generation model training |
| `article` | 文章章节格式 / Article section format | 预训练、长文本理解 / Pre-training, long text understanding |

---

## 模型配置 / Model Configuration

系统预配置了 `mlx-community/Qwen3-8B-4bit` 模型的微调参数。
The system pre-configures fine-tuning parameters for the `mlx-community/Qwen3-8B-4bit` model.

```yaml
# config/model_config.yaml
model:
  name: "mlx-community/Qwen3-8B-4bit"
  parameters: "8B"
  quantization:
    enabled: true
    bits: 4

lora:
  enabled: true
  rank: 8
  alpha: 16
  target_modules: ["q_proj", "v_proj"]

training:
  learning_rate: 1e-5
  batch_size: 1
  max_seq_length: 1024
```

---

## 隐私保护 / Privacy Protection

### 自动脱敏 / Automatic Desensitization

AI清洗Prompt会自动检测并脱敏以下信息：
The AI cleaning prompt automatically detects and desensitizes the following information:

- 个人姓名 → `[姓名]` / Personal name → `[NAME]`
- 邮箱地址 → `[邮箱]` / Email address → `[EMAIL]`
- 电话号码 → `[电话]` / Phone number → `[PHONE]`
- IP地址 → `[IP]` / IP address → `[IP]`
- 敏感路径 → `[路径]` / Sensitive path → `[PATH]`

### 配置隔离 / Configuration Isolation

所有敏感配置存储在 `config/privacy_config.yaml`。
All sensitive configurations are stored in `config/privacy_config.yaml`.

该文件不应提交到版本控制：
This file should not be committed to version control:

```gitignore
# .gitignore
config/privacy_config.yaml
*.log
knowledge_base/
```

---

## 常见问题 / FAQ

### Q: 如何批量添加文件？/ How to batch add files?

A: 使用shell循环 / Use shell loop:
```bash
for file in cleaned/*.md; do
    python llm_corpus.py add "$file"
done
```

### Q: 验证失败，提示有代码块标记？/ Validation fails,提示 code block markers?

A: 清洗后的文件不应该有 ` ```markdown ` 包裹。
Cleaned files should not be wrapped with ` ```markdown `.

请删除文件开头和结尾的代码块标记。
Please remove the code block markers at the beginning and end of the file.

### Q: 文件中有ID，但add时提示生成新ID？/ File has ID but add prompts to generate new ID?

A: 检查文件格式，确保YAML frontmatter正确：
Check file format, ensure YAML frontmatter is correct:

```yaml
---
id: "8f47a2b1-9c3e-4d8f-a1b2-c3d4e5f67890"
title: "..."
---
```

---

## 系统要求 / System Requirements

- **操作系统 / OS**: macOS (Apple Silicon), Linux
- **Python**: 3.9+
- **内存 / Memory**: 16GB+ (推荐 / recommended)
- **存储 / Storage**: 根据语料库大小 / According to corpus size

---

## 依赖项 / Dependencies

```
pyyaml>=6.0
```

---

## 许可证 / License

本项目采用 GNU General Public License v3.0 (GPL-3.0) 开源协议。
This project is licensed under the GNU General Public License v3.0 (GPL-3.0).

详见 LICENSE 文件。
See LICENSE file for details.

---

## 致谢 / Acknowledgments

- [MLX](https://github.com/ml-explore/mlx) - Apple Silicon机器学习框架 / Apple Silicon machine learning framework
- [Qwen](https://github.com/QwenLM/Qwen) - 通义千问大模型 / Tongyi Qianwen large language model
