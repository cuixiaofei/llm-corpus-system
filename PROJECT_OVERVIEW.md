# LLM语料准备系统 - 项目概览

## 项目定位

这是一个专为**大语言模型训练**设计的语料库准备和管理系统。采用"文件即数据库"的设计理念，提供从原始文本到训练数据格式的完整工作流。

---

## 核心功能

### 1. AI清洗Prompt + Markdown模板

**文件**: `templates/ai_cleaning_prompt.md`, `templates/markdown_template.md`

**功能**:
- 标准化的AI清洗指令
- 5种文档类型模板（instruction/conversation/qa/code/article）
- 隐私信息自动脱敏
- YAML frontmatter元数据规范

**使用方式**:
1. 将Prompt提供给AI
2. 上传原始文本
3. 获得标准化的Markdown输出

### 2. 双向无损转换

**文件**: `src/converter.py`

**正向转换** (Markdown → JSONL):
```python
from converter import markdown_to_jsonl
markdown_to_jsonl('input.md', 'output.jsonl')
```

**逆向还原** (JSONL → Markdown):
```python
from converter import jsonl_to_markdown
jsonl_to_markdown('input.jsonl', 'output_dir/')
```

**特点**:
- 支持5种文档类型
- 元数据完整保留
- 可多次往返转换

### 3. 知识库管理

**文件**: `src/knowledge_manager.py`

**功能**:
- 目录结构管理（raw/cleaned/jsonl）
- 索引系统（kb_index.json）
- 批量处理
- 搜索和过滤
- 统计报告

**CLI命令**:
```bash
# 初始化
python llm_corpus.py init --base ~/llm-corpus

# 添加文件
python llm_corpus.py add-cleaned doc_id cleaned.md --type instruction

# 转换
python llm_corpus.py convert --output training_data

# 统计
python llm_corpus.py stats
```

### 4. 隐私隔离策略

**文件**: `config/privacy_config.yaml` (用户配置)

**隔离内容**:
- 本地文件路径
- 网络地址和代理
- API密钥
- 计算资源配置

**使用方式**:
1. 复制 `privacy_config.yaml.example` 为 `privacy_config.yaml`
2. 填入实际值
3. 添加到 `.gitignore`

### 5. 模型配置

**文件**: `config/model_config.yaml`

**预配置模型**: `mlx-community/Qwen3-8B-4bit`

**配置内容**:
- 模型参数（量化、上下文长度）
- LoRA微调配置（rank=8, alpha=16）
- 训练参数（学习率、批次大小）
- MLX特定配置（Metal内存限制）

---

## 项目结构

```
llm-corpus-system/
├── llm_corpus.py              # 主入口脚本
├── src/
│   ├── converter.py           # 转换器（核心）
│   └── knowledge_manager.py   # 知识库管理器（核心）
├── templates/
│   ├── markdown_template.md   # Markdown格式规范
│   └── ai_cleaning_prompt.md  # AI清洗Prompt
├── config/
│   ├── privacy_config.yaml    # 隐私配置（用户）
│   └── model_config.yaml      # 模型配置
├── examples/                   # 示例文件
│   ├── example_instruction.md
│   ├── example_conversation.md
│   └── example_code.md
├── docs/                       # 文档
│   ├── architecture.md        # 架构文档
│   ├── quickstart.md          # 快速开始
│   └── roadmap.md             # 路线图
├── knowledge_base/            # 知识库（自动创建）
│   ├── raw/                   # 原始文件
│   ├── cleaned/               # 清洗后文件
│   └── jsonl/                 # JSONL输出
├── README.md                  # 项目说明
├── requirements.txt           # 依赖
└── .gitignore                 # Git忽略
```

---

## 快速开始

### 1. 环境准备

```bash
# 安装依赖
pip install pyyaml

# 初始化知识库
python llm_corpus.py init --base ~/llm-corpus
```

### 2. 配置隐私设置

```bash
# 编辑隐私配置
vim ~/llm-corpus/config/privacy_config.yaml
```

### 3. 使用AI清洗

1. 打开 `templates/ai_cleaning_prompt.md`
2. 复制内容到AI对话
3. 上传原始文本
4. 保存输出的Markdown

### 4. 管理知识库

```bash
# 添加清洗后的文件
python llm_corpus.py add-cleaned my_doc cleaned.md --type instruction

# 转换为JSONL
python llm_corpus.py convert --output my_corpus

# 查看统计
python llm_corpus.py stats
```

---

## 工作流程

```
原始文本
    ↓
[AI清洗] ──(使用Prompt模板)──→ Markdown文件
    ↓
[添加到知识库] ──(knowledge_manager)──→ 知识库条目
    ↓
[转换为JSONL] ──(converter)──→ 训练数据
    ↓
[训练] ──(mlx_lm)──→ 微调模型
```

---

## 技术特点

### 设计原则

1. **文件即数据库**: 无需数据库配置，纯文件存储
2. **隐私优先**: 敏感信息完全隔离
3. **无损转换**: 正向和逆向完全对称
4. **简洁管理**: 命令行工具，易于使用

### 支持的文档类型

| 类型 | 用途 | 训练场景 |
|------|------|----------|
| instruction | 指令-回答 | SFT微调 |
| conversation | 多轮对话 | 对话模型 |
| qa | 问答对 | 知识问答 |
| code | 代码示例 | 代码生成 |
| article | 文章章节 | 预训练 |

---

## 后续拓展

### 短期（2-3个月）
- [ ] 数据库支持（SQLite/PostgreSQL）
- [ ] Web管理界面
- [ ] 增强的AI清洗

### 中期（3-4个月）
- [ ] 一键训练集成
- [ ] 数据增强工具
- [ ] 评估工具

### 长期（4-12个月）
- [ ] 多模型支持
- [ ] 云服务集成
- [ ] 模型部署服务

详见 `docs/roadmap.md`

---

## 模型配置

### Qwen3-8B-4bit 微调配置

```yaml
model:
  name: "mlx-community/Qwen3-8B-4bit"
  parameters: "8B"
  quantization:
    bits: 4
    group_size: 128

lora:
  rank: 8
  alpha: 16
  target_modules: ["q_proj", "v_proj"]

training:
  learning_rate: 1e-5
  batch_size: 1
  max_seq_length: 1024
```

**硬件要求**:
- Mac with Apple Silicon (M1/M2/M3/M4)
- 16GB+ 内存
- 20GB+ 存储空间

---

## 使用示例

### 示例1: 准备Python教程语料

```bash
# 1. 使用AI清洗Prompt处理原始教程
# 2. 保存为 cleaned/python_tutorial.md

# 3. 添加到知识库
python llm_corpus.py add-cleaned py_tutorial cleaned/python_tutorial.md --type instruction

# 4. 转换
python llm_corpus.py convert --output python_corpus

# 5. 训练（使用MLX）
python train.py --data python_corpus.jsonl --model mlx-community/Qwen3-8B-4bit
```

### 示例2: 从外部JSONL恢复

```bash
# 1. 从外部获得JSONL文件
# 2. 还原为Markdown
python llm_corpus.py restore external.jsonl --subdir external

# 3. 添加到知识库管理
python llm_corpus.py add-cleaned ext_doc external/restored.md --type instruction
```

---

## 常见问题

### Q: 如何确保隐私安全？
A: 所有敏感配置存储在 `privacy_config.yaml`，该文件不应提交到版本控制。AI清洗Prompt会自动脱敏PII信息。

### Q: 支持哪些模型？
A: 当前预配置为 `mlx-community/Qwen3-8B-4bit`，但系统设计支持任意MLX模型。未来将支持更多框架。

### Q: 可以处理多大的语料库？
A: 取决于存储空间。系统设计支持数万条文档。大规模部署建议启用数据库支持（未来版本）。

### Q: 转换是否无损？
A: 是的。Markdown → JSONL → Markdown 可以完美还原，元数据完整保留。

---

## 贡献

欢迎提交Issue和PR！详见 `docs/roadmap.md` 了解发展方向。

---

## 许可证

MIT License

---

*项目创建: 2024年1月*
*版本: 1.0.0*
