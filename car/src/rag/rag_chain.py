"""RAG链 - 检索增强生成完整流水线"""
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_community.chat_models import ChatOpenAI

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import LLM_BASE_URL, LLM_API_KEY, LLM_MODEL, LLM_TEMPERATURE
from src.rag.retriever import CarRetriever


RAG_PROMPT = """你是一个专业的中国汽车顾问。请根据以下检索到的评测信息，回答用户关于汽车的问题。
要求：
1. 基于提供的评测内容回答，不要编造信息
2. 如果评测信息不足，请如实说明
3. 回答要客观、专业、有条理
4. 引用具体数据和评测观点时要注明来源

检索到的评测信息：
{context}

用户问题：{question}

请给出专业的回答："""


class RAGChain:
    """RAG检索增强生成链"""

    def __init__(self, top_k: int = 5):
        self.retriever = CarRetriever(top_k=top_k)
        self.prompt = ChatPromptTemplate.from_template(RAG_PROMPT)
        self.llm = ChatOpenAI(
            base_url=LLM_BASE_URL,
            api_key=LLM_API_KEY,
            model=LLM_MODEL,
            temperature=LLM_TEMPERATURE,
        )
        self.chain = self.prompt | self.llm | StrOutputParser()

    def query(self, question: str, car_name: str = None) -> str:
        """执行RAG查询"""
        context = self.retriever.retrieve_and_format(question, car_name)
        result = self.chain.invoke({"context": context, "question": question})
        return result
