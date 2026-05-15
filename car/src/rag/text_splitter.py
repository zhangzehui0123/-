"""文本切分器 - 中文文档切分策略"""
from langchain_text_splitters import RecursiveCharacterTextSplitter

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import CHUNK_SIZE, CHUNK_OVERLAP


def get_chinese_splitter(chunk_size=None, chunk_overlap=None) -> RecursiveCharacterTextSplitter:
    """获取中文文本切分器"""
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size or CHUNK_SIZE,
        chunk_overlap=chunk_overlap or CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""],
        length_function=len,
    )


def split_documents(docs: list[dict], chunk_size=None, chunk_overlap=None) -> list[dict]:
    """切分文档列表"""
    splitter = get_chinese_splitter(chunk_size, chunk_overlap)
    chunks = []
    for doc in docs:
        text = doc.get("page_content", "")
        metadata = doc.get("metadata", {})
        if not text:
            continue
        texts = splitter.split_text(text)
        for i, chunk_text in enumerate(texts):
            chunks.append({
                "page_content": chunk_text,
                "metadata": {
                    **metadata,
                    "chunk_index": i,
                    "total_chunks": len(texts),
                },
            })
    print(f"文档切分完成: {len(docs)} 篇文档 -> {len(chunks)} 个文本块")
    return chunks
