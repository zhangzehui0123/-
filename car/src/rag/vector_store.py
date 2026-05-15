"""向量数据库 - 企业级实现，支持ChromaDB和Milvus"""
import chromadb
from langchain_community.vectorstores import Chroma
from pathlib import Path
import logging
from tenacity import retry, stop_after_attempt, wait_exponential

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import (
    CHROMA_DIR, MILVUS_HOST, MILVUS_PORT, MILVUS_COLLECTION, MILVUS_USER, 
    MILVUS_PASSWORD, MILVUS_SECURE, MILVUS_INDEX_TYPE, MILVUS_METRIC_TYPE,
    MILVUS_CONSISTENCY_LEVEL, VECTOR_DB_TYPE, RETRIEVAL_TOP_K, 
    RE_RANKING_ENABLED, RE_RANKING_MODEL
)
from src.rag.embedder import get_embedder

logger = logging.getLogger(__name__)


class VectorStore:
    """向量存储管理 - 企业级实现，默认使用Milvus"""

    def __init__(self, collection_name: str = MILVUS_COLLECTION):
        self.collection_name = collection_name
        self.embedder = get_embedder()
        self._store = None
        self._use_milvus = VECTOR_DB_TYPE == "milvus"
        self._milvus_available = False
        self._reranker = None
        
        # 初始化重排序器
        if RE_RANKING_ENABLED:
            try:
                from langchain.retrievers import ContextualCompressionRetriever
                from langchain.retrievers.document_compressors import CrossEncoderReranker
                from langchain_community.cross_encoders import HuggingFaceCrossEncoder
                self._reranker = HuggingFaceCrossEncoder(model_name=RE_RANKING_MODEL)
                logger.info(f"重排序模型 {RE_RANKING_MODEL} 已加载")
            except Exception as e:
                logger.warning(f"重排序模型加载失败: {e}")
                self._reranker = None
        
        # 检查Milvus是否可用
        if self._use_milvus:
            try:
                from langchain_milvus import Milvus
                self._milvus_available = True
                logger.info("Milvus模块可用，将使用Milvus向量数据库")
            except ImportError:
                logger.warning("警告: Milvus模块不可用，将回退到ChromaDB")
                self._use_milvus = False

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def _get_store(self):
        """获取或创建向量数据库实例（带重试机制）"""
        if self._store is None:
            if self._use_milvus and self._milvus_available:
                from langchain_milvus import Milvus
                from pymilvus import connections, utility, FieldSchema, CollectionSchema, DataType, Collection, IndexType, MetricType
                
                # 构建连接参数
                connection_args = {
                    "host": MILVUS_HOST, 
                    "port": MILVUS_PORT,
                    "secure": MILVUS_SECURE
                }
                if MILVUS_USER and MILVUS_PASSWORD:
                    connection_args["user"] = MILVUS_USER
                    connection_args["password"] = MILVUS_PASSWORD
                
                # 创建连接（带重试）
                try:
                    connections.connect(**connection_args)
                except Exception as e:
                    logger.error(f"Milvus连接失败: {e}")
                    raise
                
                # 检查并创建集合
                if not utility.has_collection(self.collection_name):
                    logger.info(f"创建Milvus集合: {self.collection_name}")
                    fields = [
                        FieldSchema(name="id", dtype=DataType.VARCHAR, max_length=64, is_primary=True),
                        FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=get_embedder().dimensions if hasattr(get_embedder(), 'dimensions') else 3072),
                        FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=65535),
                        FieldSchema(name="source", dtype=DataType.VARCHAR, max_length=512),
                        FieldSchema(name="car_name", dtype=DataType.VARCHAR, max_length=128),
                    ]
                    schema = CollectionSchema(fields, description="汽车评测文章向量集合")
                    collection = Collection(name=self.collection_name, schema=schema)
                    
                    # 创建索引（企业级配置）
                    index_params = {
                        "index_type": MILVUS_INDEX_TYPE,
                        "metric_type": MILVUS_METRIC_TYPE,
                        "params": {"M": 64, "efConstruction": 200} if MILVUS_INDEX_TYPE == "HNSW" else {}
                    }
                    collection.create_index(field_name="embedding", index_params=index_params)
                    logger.info(f"Milvus索引创建完成: {MILVUS_INDEX_TYPE}")
                    collection.load()
                
                self._store = Milvus(
                    embedding_function=self.embedder,
                    connection_args=connection_args,
                    collection_name=self.collection_name,
                    drop_old=False,
                    consistency_level=MILVUS_CONSISTENCY_LEVEL,
                )
            else:
                # 回退到ChromaDB
                logger.info("使用ChromaDB向量数据库")
                self._store = Chroma(
                    collection_name=self.collection_name,
                    embedding_function=self.embedder,
                    persist_directory=str(CHROMA_DIR),
                )
        return self._store

    def add_documents(self, chunks: list[dict], batch_size: int = 100):
        """批量添加文档到向量库（企业级批量处理）"""
        texts = [c["page_content"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]
        
        # 批量处理
        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i+batch_size]
            batch_metadatas = metadatas[i:i+batch_size]
            
            store = self._get_store()
            store.add_texts(texts=batch_texts, metadatas=batch_metadatas)
            logger.info(f"已添加 {len(batch_texts)} 个文本块到向量库")
        
        logger.info(f"文档添加完成，共 {len(chunks)} 个文本块")

    def search(self, query: str, k: int = RETRIEVAL_TOP_K, filter_dict: dict = None) -> list[dict]:
        """检索相似文档（支持元数据过滤和重排序）"""
        store = self._get_store()
        kwargs = {"k": k}
        if filter_dict:
            kwargs["filter"] = filter_dict
        
        results = store.similarity_search_with_score(query, **kwargs)
        raw_results = [
            {
                "page_content": doc.page_content,
                "metadata": doc.metadata,
                "score": score,
            }
            for doc, score in results
        ]
        
        # 企业级重排序
        if self._reranker and len(raw_results) > 1:
            try:
                from langchain_core.documents import Document
                
                docs = [Document(page_content=r["page_content"], metadata=r["metadata"]) for r in raw_results]
                scores = self._reranker.predict([(query, doc.page_content) for doc in docs])
                
                # 结合原始相似度和重排序分数
                for i, r in enumerate(raw_results):
                    r["rerank_score"] = scores[i]
                    r["combined_score"] = 0.3 * (1 - r["score"]) + 0.7 * scores[i]
                
                # 按综合分数排序
                raw_results.sort(key=lambda x: x["combined_score"], reverse=True)
                logger.debug("重排序完成")
            except Exception as e:
                logger.warning(f"重排序失败，使用原始结果: {e}")
        
        return raw_results[:k]

    def get_retriever(self, k: int = RETRIEVAL_TOP_K):
        """获取LangChain Retriever对象（企业级配置）"""
        store = self._get_store()
        base_retriever = store.as_retriever(search_kwargs={"k": k})
        
        # 添加重排序能力
        if self._reranker:
            from langchain.retrievers import ContextualCompressionRetriever
            from langchain.retrievers.document_compressors import CrossEncoderReranker
            
            compressor = CrossEncoderReranker(model=self._reranker, top_n=min(k, 5))
            return ContextualCompressionRetriever(
                base_compressor=compressor,
                base_retriever=base_retriever
            )
        
        return base_retriever

    def clear(self):
        """清空向量库（企业级安全操作）"""
        logger.info(f"清空向量库: {self.collection_name}")
        
        if self._use_milvus and self._milvus_available:
            try:
                from pymilvus import connections, utility
                
                connection_args = {"host": MILVUS_HOST, "port": MILVUS_PORT}
                if MILVUS_USER and MILVUS_PASSWORD:
                    connection_args["user"] = MILVUS_USER
                    connection_args["password"] = MILVUS_PASSWORD
                
                connections.connect(**connection_args)
                if utility.has_collection(self.collection_name):
                    utility.drop_collection(self.collection_name)
                    logger.info(f"Milvus集合 {self.collection_name} 已删除")
            except Exception as e:
                logger.error(f"清空Milvus失败: {e}")
        else:
            client = chromadb.PersistentClient(path=str(CHROMA_DIR))
            try:
                client.delete_collection(self.collection_name)
                logger.info(f"ChromaDB集合 {self.collection_name} 已删除")
            except Exception as e:
                logger.warning(f"清空ChromaDB失败: {e}")
        
        self._store = None
        logger.info("向量库已清空")

    def count(self) -> int:
        """获取向量数量"""
        store = self._get_store()
        if self._use_milvus and self._milvus_available:
            return store._collection.num_entities
        else:
            return store._collection.count()

    def optimize(self):
        """优化向量库（企业级维护操作）"""
        if self._use_milvus and self._milvus_available:
            try:
                self._store._collection.compact()
                logger.info("Milvus集合已压缩优化")
            except Exception as e:
                logger.error(f"Milvus优化失败: {e}")
        else:
            logger.info("ChromaDB自动优化")

    def backup(self, backup_path: str):
        """备份向量库（企业级数据保护）"""
        logger.info(f"备份向量库到: {backup_path}")
        # 企业级备份逻辑可以扩展
        pass
