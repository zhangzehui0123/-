# 汽车智能推荐系统

基于 **Agent + RAG + 微调** 的汽车购买咨询AI系统。用户输入预算和需求，系统自动推荐合适的车型。

## 技术架构

```
用户输入 → LangGraph Agent → 工具调用 → 结果合成 → 推荐输出
                │
    ┌───────────┼───────────┐
    ▼           ▼           ▼
SQLite搜索   RAG检索     车型对比
(结构化数据)  (评测口碑)  (参数比较)
```

### 核心模块

| 模块 | 技术栈 | 说明 |
|------|--------|------|
| **Agent** | LangGraph + LangChain | 多工具编排、意图分类、结果合成 |
| **RAG** | ChromaDB + text2vec | 评测文章检索增强生成 |
| **微调** | QLoRA + PEFT + TRL | Qwen2-1.5B汽车领域微调 |
| **数据库** | SQLite | 结构化车辆参数存储 |
| **前端** | Streamlit | 交互式聊天界面 |

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env`，填入LLM API密钥：

```bash
cp .env.example .env
# 编辑 .env，填入你的API密钥
```

### 3. 构建数据库

```bash
python scripts/run_build_db.py
```

### 4. 启动应用

```bash
streamlit run app/streamlit_app.py
```

## 项目结构

```
car/
├── config.py                    # 全局配置
├── data/
│   ├── car.db                   # SQLite数据库
│   ├── chroma_db/               # ChromaDB向量库
│   ├── sample_data/             # 预置示例数据
│   └── train_data/              # 微调训练数据
├── src/
│   ├── data_collection/         # 爬虫模块
│   │   ├── scraper.py           # 主爬虫
│   │   ├── parser.py            # HTML解析
│   │   ├── review_scraper.py    # 评测爬虫
│   │   └── data_cleaner.py      # 数据清洗
│   ├── database/                # 数据库模块
│   │   ├── schema.py            # 表结构定义
│   │   ├── db_manager.py        # CRUD操作
│   │   ├── seed_data.py         # 预置数据(27款车)
│   │   └── queries.py           # 查询函数
│   ├── rag/                     # RAG模块
│   │   ├── document_loader.py   # 文档加载
│   │   ├── text_splitter.py     # 文本切分
│   │   ├── embedder.py          # Embedding模型
│   │   ├── vector_store.py      # ChromaDB操作
│   │   ├── retriever.py         # 检索+重排序
│   │   └── rag_chain.py         # RAG链
│   ├── finetune/                # 微调模块
│   │   ├── generate_training_data.py  # 训练数据生成
│   │   ├── dataset.py           # 数据集处理
│   │   ├── lora_config.py       # QLoRA配置
│   │   ├── train.py             # 训练脚本
│   │   └── evaluate.py          # 评估脚本
│   ├── agent/                   # Agent模块
│   │   ├── tools.py             # 工具定义(5个)
│   │   ├── state.py             # 状态管理
│   │   ├── graph.py             # LangGraph工作流
│   │   ├── prompts.py           # 提示词模板
│   │   └── memory.py            # 对话记忆
│   └── llm/
│       └── llm_client.py        # LLM客户端
├── app/
│   └── streamlit_app.py         # Streamlit前端
├── scripts/
│   ├── run_scrape.py            # 运行爬虫
│   ├── run_build_db.py          # 构建数据库
│   ├── run_finetune.py          # 运行微调
│   └── run_demo.py              # 快速演示
└── docs/
    └── interview_guide.md       # 面试问答指南
```

## 使用示例

### 命令行演示

```bash
python scripts/run_demo.py
```

### 交互式查询

```
用户: 我预算15-20万，想买一辆SUV，有什么推荐？
Agent: 推荐以下3款SUV：
1. 比亚迪宋PLUS DM-i - 15.98万起
   优点: 油耗极低(4.4L), 纯电通勤, 空间宽敞
   缺点: 纯电续航打折, 快充速度一般
2. 长安CS75 PLUS - 12.49万起
   ...
```

## 面试要点

详见 `docs/interview_guide.md`
