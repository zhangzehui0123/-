"""文本嵌入模型封装"""
from langchain_community.embeddings import HuggingFaceEmbeddings

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import EMBEDDING_MODEL


def get_embedder(model_name=None) -> HuggingFaceEmbeddings:
    """获取Embedding模型实例"""
    return HuggingFaceEmbeddings(
        model_name=model_name or EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
