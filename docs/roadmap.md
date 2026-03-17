# 项目路线图

## 概述

本文档记录LLM语料准备系统的未来发展方向和计划。这些想法可以在后续版本中逐步实现。

---

## 第一阶段：基础功能完善（已完成 ✓）

### 核心系统
- [x] Markdown模板规范设计
- [x] AI清洗Prompt模板
- [x] Markdown ↔ JSONL 双向转换器
- [x] 知识库管理工具
- [x] 隐私隔离配置系统
- [x] 模型配置文件（Qwen3-8B-4bit）

### 文档和示例
- [x] 项目README
- [x] 架构文档
- [x] 快速开始指南
- [x] 示例文件

---

## 第二阶段：功能增强（短期计划）

### 2.1 数据库支持

**目标**: 将元数据存储从文件迁移到数据库，提升查询性能

**具体任务**:
- [ ] 集成SQLite作为默认元数据存储
- [ ] 可选PostgreSQL支持（大规模部署）
- [ ] 全文搜索功能
- [ ] 元数据索引优化
- [ ] 版本控制和变更历史

**技术方案**:
```python
# 数据库模型设计
class Document(Base):
    __tablename__ = 'documents'
    
    id = Column(String, primary_key=True)
    title = Column(String, index=True)
    type = Column(String, index=True)
    content_hash = Column(String)
    metadata_json = Column(JSON)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)
    
    # 全文搜索
    content_vector = Column(Vector(768))  # 可选
```

**预期收益**:
- 查询速度提升10倍+
- 支持复杂过滤和排序
- 更好的并发支持

### 2.2 Web管理界面

**目标**: 提供可视化的知识库管理界面

**具体任务**:
- [ ] 基于FastAPI的后端API
- [ ] 响应式前端界面（React/Vue）
- [ ] Markdown在线编辑器（集成 Monaco/Vditor）
- [ ] 实时预览和验证
- [ ] 拖拽上传和批量操作
- [ ] 搜索和过滤界面

**界面原型**:
```
┌─────────────────────────────────────────────────────────┐
│  LLM语料管理系统                    [搜索] [上传] [设置] │
├──────────┬──────────────────────────────────────────────┤
│          │                                              │
│ 知识库   │  📄 python_file_io.md                       │
│ ├── raw  │  ─────────────────────────────────────────  │
│ ├── clean│  ## 样本 1                                   │
│ └── jsonl│                                              │
│          │  ### 指令                                    │
│ 统计     │  如何读取文件...                             │
│ ├── 总计 │                                              │
│ ├── 原始 │  [保存] [验证] [预览] [删除]                 │
│ └── 已转 │                                              │
│          │                                              │
│ 工具     │                                              │
│ ├── 转换 │                                              │
│ ├── 还原 │                                              │
│ └── 导出 │                                              │
│          │                                              │
└──────────┴──────────────────────────────────────────────┘
```

### 2.3 增强的AI清洗

**目标**: 提升文本清洗的自动化程度

**具体任务**:
- [ ] 集成本地小型模型进行初步清洗
- [ ] 批量处理API（支持并发）
- [ ] 质量评分自动化
- [ ] 重复内容检测
- [ ] 语言检测和标记

**技术方案**:
```python
class AICleaner:
    def __init__(self, model_path: str):
        self.model = load_local_model(model_path)
    
    def clean_batch(self, files: List[Path]) -> List[CleanedDocument]:
        # 批量清洗
        pass
    
    def quality_score(self, content: str) -> float:
        # 自动质量评分
        pass
    
    def detect_duplicates(self, documents: List[Document]) -> List[DuplicateGroup]:
        # 重复检测
        pass
```

---

## 第三阶段：训练集成（中期计划）

### 3.1 一键训练

**目标**: 从知识库直接启动训练

**具体任务**:
- [ ] 集成MLX训练流程
- [ ] 自动数据格式转换
- [ ] 训练配置向导
- [ ] 训练过程监控
- [ ] 自动保存检查点

**使用体验**:
```bash
# 一键训练
python -m llm_corpus train \
    --corpus python_corpus \
    --model mlx-community/Qwen3-8B-4bit \
    --epochs 10 \
    --output ./my_model
```

### 3.2 数据增强

**目标**: 扩充训练数据量

**具体任务**:
- [ ] 同义改写（Paraphrasing）
- [ ] 回译增强（Back-translation）
- [ ] 模板生成
- [ ] 数据混合策略
- [ ] 样本权重调整

**技术方案**:
```python
class DataAugmenter:
    def paraphrase(self, text: str, num_variants: int = 3) -> List[str]:
        # 同义改写
        pass
    
    def back_translate(self, text: str, 
                       intermediate_lang: str = "en") -> str:
        # 回译增强
        pass
    
    def generate_from_template(self, template: str, 
                               variables: Dict) -> List[str]:
        # 模板生成
        pass
```

### 3.3 评估工具

**目标**: 评估训练效果

**具体任务**:
- [ ] 自动评估指标（Perplexity, BLEU, ROUGE）
- [ ] A/B测试支持
- [ ] 人工评估界面
- [ ] 评估报告生成
- [ ] 模型对比工具

---

## 第四阶段：多模型支持（长期计划）

### 4.1 模型适配器

**目标**: 支持多种模型和框架

**具体任务**:
- [ ] MLX模型适配器
- [ ] Transformers适配器
- [ ] llama.cpp适配器
- [ ] vLLM适配器
- [ ] 模型格式转换

**架构设计**:
```python
class ModelAdapter(ABC):
    @abstractmethod
    def load(self, model_path: str):
        pass
    
    @abstractmethod
    def train(self, data: Dataset, config: TrainingConfig):
        pass
    
    @abstractmethod
    def export(self, format: str, output_path: str):
        pass

class MLXAdapter(ModelAdapter):
    # MLX实现
    pass

class TransformersAdapter(ModelAdapter):
    # Transformers实现
    pass
```

### 4.2 模型仓库集成

**目标**: 与模型仓库无缝对接

**具体任务**:
- [ ] HuggingFace Hub集成
- [ ] ModelScope集成
- [ ] 自动上传/下载
- [ ] 版本管理
- [ ] 模型卡片生成

---

## 第五阶段：协作与部署（长期计划）

### 5.1 多用户支持

**目标**: 支持团队协作

**具体任务**:
- [ ] 用户认证和授权
- [ ] 角色和权限管理
- [ ] 审核工作流
- [ ] 评论和批注
- [ ] 变更通知

### 5.2 云服务集成

**目标**: 支持云原生部署

**具体任务**:
- [ ] 对象存储支持（S3, OSS, COS）
- [ ] 容器化部署（Docker/K8s）
- [ ] 分布式训练
- [ ] 自动扩缩容
- [ ] 监控和告警

### 5.3 模型部署服务

**目标**: 一键部署微调模型

**具体任务**:
- [ ] 模型服务化（REST API/gRPC）
- [ ] 推理优化（量化、批处理）
- [ ] 负载均衡
- [ ] 使用统计
- [ ] A/B测试部署

---

## 技术债务和优化

### 性能优化
- [ ] 大文件流式处理
- [ ] 异步I/O
- [ ] 缓存机制
- [ ] 并行处理

### 代码质量
- [ ] 单元测试覆盖率达到80%+
- [ ] 集成测试
- [ ] 类型注解完善
- [ ] 文档字符串

### 安全性
- [ ] 输入验证强化
- [ ] 沙箱执行
- [ ] 审计日志
- [ ] 数据加密

---

## 社区和生态

### 开源贡献
- [ ] 贡献指南
- [ ] 行为准则
- [ ] Issue模板
- [ ] PR模板

### 生态系统
- [ ] 插件系统
- [ ] 第三方集成
- [ ] 社区模板库
- [ ] 最佳实践分享

---

## 时间线

| 阶段 | 预计时间 | 主要里程碑 |
|------|----------|-----------|
| 第一阶段 | 已完成 | 核心系统可用 |
| 第二阶段 | 2-3个月 | Web界面发布 |
| 第三阶段 | 3-4个月 | 训练集成完成 |
| 第四阶段 | 4-6个月 | 多模型支持 |
| 第五阶段 | 6-12个月 | 云服务就绪 |

---

## 贡献方式

欢迎社区贡献！可以通过以下方式参与：

1. **提交Issue**: 报告bug或提出功能建议
2. **提交PR**: 实现新功能或修复bug
3. **完善文档**: 改进文档和示例
4. **分享经验**: 分享使用经验和最佳实践

---

## 联系方式

- GitHub Issues: [项目地址]/issues
- 讨论区: [项目地址]/discussions
- 邮件: [待设置]

---

*最后更新: 2024年1月*
