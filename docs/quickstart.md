# 快速开始指南

## 5分钟上手

### 步骤1: 准备环境

```bash
# 克隆或下载项目
cd llm-corpus-system

# 安装依赖
pip install pyyaml

# 创建知识库目录
mkdir -p ~/llm-corpus/knowledge_base
```

### 步骤2: 配置隐私设置

复制并编辑隐私配置：

```bash
cp config/privacy_config.yaml.example config/privacy_config.yaml
```

编辑 `config/privacy_config.yaml`：

```yaml
paths:
  knowledge_base: "~/llm-corpus/knowledge_base"
```

### 步骤3: 使用AI清洗文本

1. 打开 `templates/ai_cleaning_prompt.md`
2. 将内容复制到AI对话中
3. 上传你的原始文本
4. AI会输出符合规范的Markdown

### 步骤4: 保存到知识库

```bash
# 假设AI输出的文件保存为 cleaned.md
# 添加到知识库
python src/knowledge_manager.py --base ~/llm-corpus/knowledge_base \
    add-cleaned my_first_doc cleaned.md --type instruction
```

### 步骤5: 转换为训练格式

```bash
# 转换为JSONL
python src/knowledge_manager.py --base ~/llm-corpus/knowledge_base \
    convert --output my_training_data

# 输出文件位置
# ~/llm-corpus/knowledge_base/jsonl/my_training_data.jsonl
```

## 完整工作流示例

### 场景: 准备Python教程语料

#### 1. 收集原始材料

假设你有以下原始文本文件：
- `raw/python_basics.txt`
- `raw/file_handling.txt`
- `raw/error_handling.txt`

#### 2. AI清洗（逐个处理）

对于每个文件：

```
[用户] → 发送 ai_cleaning_prompt.md 给AI
[用户] → 上传 raw/python_basics.txt
[AI]   → 返回清洗后的Markdown
[用户] → 保存为 cleaned/python_basics.md
```

#### 3. 批量添加到知识库

```bash
# 批量添加所有清洗后的文件
for file in cleaned/*.md; do
    doc_id=$(basename "$file" .md)
    python src/knowledge_manager.py --base ~/llm-corpus/knowledge_base \
        add-cleaned "$doc_id" "$file" --type instruction
done
```

#### 4. 批量转换

```bash
# 转换所有cleaned文件为单个JSONL
python src/knowledge_manager.py --base ~/llm-corpus/knowledge_base \
    convert --output python_corpus
```

#### 5. 验证结果

```bash
# 查看统计
python src/knowledge_manager.py --base ~/llm-corpus/knowledge_base stats

# 导出目录清单
python src/knowledge_manager.py --base ~/llm-corpus/knowledge_base catalog
```

## 常用命令速查

### 知识库管理

```bash
# 添加原始文件
python src/knowledge_manager.py -b ~/llm-corpus/knowledge_base add raw.txt -t "标题"

# 添加清洗后的文件
python src/knowledge_manager.py -b ~/llm-corpus/knowledge_base add-cleaned ID cleaned.md -t instruction

# 转换单个文件
python src/knowledge_manager.py -b ~/llm-corpus/knowledge_base convert -i ID

# 批量转换
python src/knowledge_manager.py -b ~/llm-corpus/knowledge_base convert -o output_name

# 从JSONL还原
python src/knowledge_manager.py -b ~/llm-corpus/knowledge_base restore file.jsonl -s subdir

# 列出品目
python src/knowledge_manager.py -b ~/llm-corpus/knowledge_base list --status cleaned

# 搜索
python src/knowledge_manager.py -b ~/llm-corpus/knowledge_base search "python"

# 删除
python src/knowledge_manager.py -b ~/llm-corpus/knowledge_base delete ID

# 统计
python src/knowledge_manager.py -b ~/llm-corpus/knowledge_base stats

# 导出目录
python src/knowledge_manager.py -b ~/llm-corpus/knowledge_base catalog -o catalog.md

# 批量添加
python src/knowledge_manager.py -b ~/llm-corpus/knowledge_base batch-add ./raw --pattern "*.txt"
```

### 转换工具

```bash
# Markdown 转 JSONL
python src/converter.py to-jsonl input.md output.jsonl

# JSONL 转 Markdown
python src/converter.py to-markdown input.jsonl ./output_dir/
```

## 实际训练示例

### 使用MLX训练（Mac）

```bash
# 安装MLX
pip install mlx-lm

# 准备训练数据（确保已转换为JSONL）
# 数据位置: ~/llm-corpus/knowledge_base/jsonl/python_corpus.jsonl

# 训练脚本示例
cat > train.py << 'EOF'
from mlx_lm import load, generate, training
from mlx_lm.tuner import linear_to_lora_layers
import mlx.optimizers as optim

# 加载模型
model, tokenizer = load("mlx-community/Qwen3-8B-4bit")

# 配置LoRA
linear_to_lora_layers(
    model,
    layers=["q_proj", "v_proj"],
    rank=8,
    alpha=16,
    dropout=0.05
)

# 优化器
optimizer = optim.AdamW(learning_rate=1e-5, weight_decay=0.01)

# 加载训练数据
train_data = training.load_dataset(
    "~/llm-corpus/knowledge_base/jsonl/python_corpus.jsonl",
    tokenizer
)

# 训练
for epoch in range(10):
    for batch in training.batch_iterator(train_data, batch_size=1):
        loss = training.train_step(model, batch, optimizer)
        print(f"Epoch {epoch}, Loss: {loss}")
        
        # 每100步保存
        if training.step % 100 == 0:
            model.save_lora_weights(f"checkpoints/step_{training.step}.npz")

# 保存最终模型
model.save_lora_weights("checkpoints/final_lora.npz")
EOF

# 运行训练
python train.py
```

## 故障排除

### 问题1: 转换失败

```bash
# 检查Markdown格式
python -c "
import sys
sys.path.insert(0, 'src')
from converter import MarkdownParser
content = open('problematic.md').read()
parser = MarkdownParser()
try:
    frontmatter, body = parser.parse_frontmatter(content)
    print('Frontmatter:', frontmatter)
except Exception as e:
    print('Error:', e)
"
```

### 问题2: 索引损坏

```bash
# 重建索引
rm ~/llm-corpus/knowledge_base/kb_index.json

# 重新添加所有文件
python src/knowledge_manager.py -b ~/llm-corpus/knowledge_base batch-add ./cleaned --pattern "*.md"
```

### 问题3: 内存不足

```bash
# 减少批处理大小
# 在 privacy_config.yaml 中设置
compute:
  batch_size: 1
  memory_limit: 8
```

## 最佳实践

### 1. 文件命名

```
# 好的命名
python_file_io_best_practices.md
error_handling_complete_guide.md

# 避免
1.md
temp.txt
新建文本文档.txt
```

### 2. 定期备份

```bash
# 备份知识库
tar czvf knowledge_backup_$(date +%Y%m%d).tar.gz ~/llm-corpus/knowledge_base/

# 备份配置文件
cp config/privacy_config.yaml config/privacy_config.yaml.backup
```

### 3. 版本控制

```bash
# 初始化Git（不包括敏感信息）
git init
echo "config/privacy_config.yaml" >> .gitignore
echo "knowledge_base/" >> .gitignore
echo "*.log" >> .gitignore
git add .
git commit -m "Initial commit"
```

### 4. 质量检查

```bash
# 检查JSONL格式
python -c "
import json
with open('output.jsonl') as f:
    for i, line in enumerate(f, 1):
        try:
            json.loads(line)
        except json.JSONDecodeError as e:
            print(f'Line {i}: {e}')
"
```

## 下一步

- 阅读 [架构文档](architecture.md) 了解系统设计
- 查看 [示例文件](../examples/) 学习格式规范
- 探索 [配置文件](../config/) 自定义行为
