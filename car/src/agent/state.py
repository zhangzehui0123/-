"""Agent状态定义 - LangGraph状态管理（企业级实现）"""
from typing import Optional, Annotated
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages


class CarAgentState(TypedDict):
    """汽车推荐Agent的状态（企业级）"""
    # 对话消息历史
    messages: Annotated[list, add_messages]
    # 当前用户查询
    user_query: str
    # 意图分类结果
    intent: Optional[str]
    # 预算范围
    budget_min: Optional[float]
    budget_max: Optional[float]
    # 车身类型
    body_type: Optional[str]
    # 品牌
    brand: Optional[str]
    # 目标车型列表
    model_names: Optional[list[str]]
    # 数据库搜索结果
    search_results: Optional[str]
    # RAG检索结果
    rag_results: Optional[str]
    # 对比数据
    comparison_data: Optional[str]
    # 最终回答
    final_answer: Optional[str]
    # 执行步骤日志
    step_log: list[str]
    # 迭代计数（防止无限循环）
    iteration_count: int
    # 会话ID
    session_id: Optional[str]
    # 用户ID
    user_id: Optional[str]
