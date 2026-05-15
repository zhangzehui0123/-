"""检索器 - 带重排序的检索逻辑"""
from src.rag.vector_store import VectorStore
from config import MILVUS_HOST, MILVUS_PORT


class CarRetriever:
    """汽车评测检索器"""

    def __init__(self, top_k: int = 5):
        self.top_k = top_k
        # 根据配置决定是否使用Milvus
        use_milvus = MILVUS_HOST and MILVUS_PORT
        self.vector_store = VectorStore(use_milvus=use_milvus)

    def retrieve(self, query: str, car_name: str = None) -> list[dict]:
        """检索相关评测文档"""
        filter_dict = None
        if car_name:
            filter_dict = {"car_name": {"$contains": car_name}}

        results = self.vector_store.search(query, k=self.top_k * 2, filter_dict=filter_dict)

        # 简单重排序：按相关性分数排序，取top_k
        results.sort(key=lambda x: x["score"])
        results = results[:self.top_k]

        return results

    def retrieve_and_format(self, query: str, car_name: str = None) -> str:
        """检索并格式化为文本"""
        results = self.retrieve(query, car_name)
        if not results:
            return "未找到相关评测信息。"

        formatted = []
        for i, r in enumerate(results, 1):
            meta = r["metadata"]
            title = meta.get("title", "未知标题")
            car = meta.get("car_name", "未知车型")
            source = meta.get("source", "未知来源")
            score = r.get("score", 0)
            formatted.append(
                f"[{i}] {title} (车型: {car}, 来源: {source}, 相关度: {score:.2f})\n"
                f"{r['page_content']}"
            )
        return "\n\n---\n\n".join(formatted)
