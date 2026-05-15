"""全局配置 - 企业级部署配置"""
import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent

# 数据目录
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
SAMPLE_DATA_DIR = DATA_DIR / "sample_data"
TRAIN_DATA_DIR = DATA_DIR / "train_data"
CHECKPOINT_DIR = DATA_DIR / "checkpoints"
CHROMA_DIR = DATA_DIR / "chroma_db"
DB_PATH = DATA_DIR / "car.db"
EVAL_DATA_DIR = DATA_DIR / "eval_data"
EVAL_RESULTS_DIR = DATA_DIR / "eval_results"

# ========== 企业级数据库配置 ==========
# 数据库类型: sqlite 或 mysql (企业级默认使用mysql)
# 开发环境强制使用SQLite
DB_TYPE = "sqlite"

# MySQL 配置 (企业级生产环境)
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "password")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "car_db")
MYSQL_CHARSET = "utf8mb4"
MYSQL_POOL_SIZE = 20
MYSQL_MAX_OVERFLOW = 10

# ========== 企业级向量数据库配置 ==========
# 向量数据库类型: chroma 或 milvus (企业级默认使用milvus)
VECTOR_DB_TYPE = os.getenv("VECTOR_DB_TYPE", "milvus")

# Milvus 配置 (企业级生产环境)
MILVUS_HOST = os.getenv("MILVUS_HOST", "localhost")
MILVUS_PORT = int(os.getenv("MILVUS_PORT", "19530"))
MILVUS_COLLECTION = os.getenv("MILVUS_COLLECTION", "car_reviews")
MILVUS_USER = os.getenv("MILVUS_USER", "")
MILVUS_PASSWORD = os.getenv("MILVUS_PASSWORD", "")
MILVUS_SECURE = os.getenv("MILVUS_SECURE", "false").lower() == "true"
MILVUS_CONSISTENCY_LEVEL = "Strong"
MILVUS_INDEX_TYPE = "HNSW"
MILVUS_METRIC_TYPE = "IP"

# ========== 企业级LLM配置 ==========
# LLM 配置 (支持多模型切换)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")  # openai, qwen, llama
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://token-plan-cn.xiaomimimo.com/v1")
LLM_API_KEY = os.getenv("LLM_API_KEY", "tp-cgrdncjafxuhii024g4ffe6stix3vx4oakp81rx897cjaknb")
LLM_MODEL = os.getenv("LLM_MODEL", "mimo-v2.5-pro")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "4096"))
LLM_TIMEOUT = 60

# 备用LLM配置 (企业级高可用)
LLM_FALLBACK_BASE_URL = os.getenv("LLM_FALLBACK_BASE_URL", "")
LLM_FALLBACK_API_KEY = os.getenv("LLM_FALLBACK_API_KEY", "")
LLM_FALLBACK_MODEL = os.getenv("LLM_FALLBACK_MODEL", "")

# ========== 企业级Embedding配置 ==========
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-large")
EMBEDDING_DIMENSION = int(os.getenv("EMBEDDING_DIMENSION", "3072"))
EMBEDDING_BATCH_SIZE = int(os.getenv("EMBEDDING_BATCH_SIZE", "32"))

# ========== 企业级微调配置 ==========
FINETUNE_MODEL = os.getenv("FINETUNE_MODEL", "Qwen/Qwen2-7B-Instruct")
FINETUNE_OUTPUT_DIR = os.getenv("FINETUNE_OUTPUT_DIR", "./finetune_output")
LORA_RANK = int(os.getenv("LORA_RANK", "64"))
LORA_ALPHA = int(os.getenv("LORA_ALPHA", "128"))
LORA_DROPOUT = float(os.getenv("LORA_DROPOUT", "0.05"))
LORA_TARGET_MODULES = ["q_proj", "v_proj", "k_proj", "o_proj"]
TRAIN_EPOCHS = int(os.getenv("TRAIN_EPOCHS", "5"))
TRAIN_BATCH_SIZE = int(os.getenv("TRAIN_BATCH_SIZE", "4"))
GRADIENT_ACCUMULATION_STEPS = int(os.getenv("GRADIENT_ACCUMULATION_STEPS", "4"))
LEARNING_RATE = float(os.getenv("LEARNING_RATE", "2e-4"))
WEIGHT_DECAY = float(os.getenv("WEIGHT_DECAY", "0.01"))
WARMUP_RATIO = float(os.getenv("WARMUP_RATIO", "0.1"))
LOGGING_STEPS = int(os.getenv("LOGGING_STEPS", "10"))
EVALUATION_STRATEGY = "epoch"

# ========== 企业级RAG配置 ==========
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "512"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "64"))
RETRIEVAL_TOP_K = int(os.getenv("RETRIEVAL_TOP_K", "10"))
RE_RANKING_ENABLED = os.getenv("RE_RANKING_ENABLED", "true").lower() == "true"
RE_RANKING_MODEL = os.getenv("RE_RANKING_MODEL", "BAAI/bge-reranker-v2-m3")
MAX_CONTEXT_LENGTH = int(os.getenv("MAX_CONTEXT_LENGTH", "8192"))

# ========== 企业级Agent配置 ==========
AGENT_MAX_ITERATIONS = int(os.getenv("AGENT_MAX_ITERATIONS", "10"))
AGENT_TOOL_CALL_TIMEOUT = int(os.getenv("AGENT_TOOL_CALL_TIMEOUT", "30"))
AGENT_MEMORY_ENABLED = os.getenv("AGENT_MEMORY_ENABLED", "true").lower() == "true"
AGENT_LONG_TERM_MEMORY_ENABLED = os.getenv("AGENT_LONG_TERM_MEMORY_ENABLED", "true").lower() == "true"

# ========== 爬虫配置 ==========
SCRAPE_DELAY = int(os.getenv("SCRAPE_DELAY", "2"))
USER_AGENT = os.getenv("USER_AGENT", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")

# ========== 企业级加密配置 ==========
ENCRYPTION_ENABLED = os.getenv("ENCRYPTION_ENABLED", "true").lower() == "true"
ENCRYPTION_KEY_PATH = os.getenv("ENCRYPTION_KEY_PATH", str(PROJECT_ROOT / "keys" / "encryption.key"))
PASSWORD_SALT_ROUNDS = int(os.getenv("PASSWORD_SALT_ROUNDS", "12"))

# ========== 企业级HTTP缓存配置 ==========
CACHE_ENABLED = os.getenv("CACHE_ENABLED", "true").lower() == "true"
CACHE_TYPE = os.getenv("CACHE_TYPE", "memory")  # memory, redis
CACHE_TTL = int(os.getenv("CACHE_TTL", "3600"))  # 默认1小时
CACHE_MAX_SIZE = int(os.getenv("CACHE_MAX_SIZE", "1000"))
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB = int(os.getenv("REDIS_DB", "0"))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", "")

# ========== 企业级监控配置 ==========
MONITORING_ENABLED = os.getenv("MONITORING_ENABLED", "true").lower() == "true"
METRICS_PORT = int(os.getenv("METRICS_PORT", "9090"))
TRACING_ENABLED = os.getenv("TRACING_ENABLED", "false").lower() == "true"

# 确保目录存在
for d in [RAW_DIR, PROCESSED_DIR, SAMPLE_DATA_DIR, TRAIN_DATA_DIR, CHECKPOINT_DIR, CHROMA_DIR, EVAL_DATA_DIR, EVAL_RESULTS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# 确保密钥目录存在
Path(ENCRYPTION_KEY_PATH).parent.mkdir(parents=True, exist_ok=True)
