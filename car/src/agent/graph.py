"""LangGraph Agent工作流 - 企业级汽车推荐智能体"""
import json
import logging
from typing import Any, Dict, List
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage, ToolMessage
from langchain_core.tools import BaseTool
from langchain_core.runnables import RunnableConfig
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import AGENT_MAX_ITERATIONS, AGENT_TOOL_CALL_TIMEOUT, AGENT_MEMORY_ENABLED
from src.agent.state import CarAgentState
from src.agent.tools import (
    search_cars_by_budget, get_car_details,
    search_car_reviews, compare_cars, recommend_cars, analyze_usage_scenario,
    online_consultation, car_advice, maintenance_advice, insurance_advice
)
from src.agent.prompts import SYSTEM_PROMPT, INTENT_CLASSIFY_PROMPT, SYNTHESIZE_PROMPT
from src.agent.memory import create_memory
from src.agent.llm_client import get_llm_client

# 设置日志
logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

TOOLS = [
    search_cars_by_budget, get_car_details, search_car_reviews,
    compare_cars, recommend_cars, analyze_usage_scenario,
    online_consultation, car_advice, maintenance_advice, insurance_advice
]

TOOL_DESCRIPTIONS = "\n".join([f"{t.name}: {t.description}" for t in TOOLS])

# 工具调用重试装饰器
def tool_retry(func):
    """工具调用重试装饰器"""
    return retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception),
        before_sleep=lambda retry_state: logger.warning(f"工具调用失败，重试第 {retry_state.attempt_number} 次")
    )(func)


def get_llm():
    """获取LLM实例（企业级高可用）"""
    return get_llm_client()


@tool_retry
def classify_intent(state: CarAgentState) -> CarAgentState:
    """意图分类节点 - 分析用户输入（企业级实现）"""
    llm = get_llm_client()

    user_msg = state["messages"][-1].content
    prompt = INTENT_CLASSIFY_PROMPT.format(user_input=user_msg)

    try:
        response = llm.invoke([{"role": "user", "content": prompt}], temperature=0)
        result = json.loads(response.content)
        logger.debug(f"意图分类结果: {result}")
    except (json.JSONDecodeError, Exception) as e:
        logger.error(f"意图分类失败，使用默认值: {e}")
        result = {
            "intent": "recommend",
            "budget_min": None,
            "budget_max": None,
            "body_type": None,
            "brand": None,
            "model_names": [],
            "query": user_msg,
        }

    return {
        "intent": result.get("intent", "recommend"),
        "budget_min": result.get("budget_min"),
        "budget_max": result.get("budget_max"),
        "body_type": result.get("body_type"),
        "brand": result.get("brand"),
        "model_names": result.get("model_names", []),
        "user_query": user_msg,
        "step_log": [f"意图分类: {result.get('intent', 'recommend')}"],
    }


def should_use_tools(state: CarAgentState) -> str:
    """路由节点 - 决定是否需要调用工具（企业级路由逻辑）"""
    intent = state.get("intent", "recommend")
    iteration_count = state.get("iteration_count", 0)
    
    # 超过最大迭代次数，直接合成
    if iteration_count >= AGENT_MAX_ITERATIONS:
        logger.warning(f"超过最大迭代次数 {AGENT_MAX_ITERATIONS}，直接合成")
        return "synthesize"
    
    # 根据意图决定是否调用工具
    if intent in ("recommend", "search", "compare", "detail", "review", "scenario"):
        return "tools"
    return "synthesize"


@tool_retry
def synthesize_answer(state: CarAgentState) -> CarAgentState:
    """合成节点 - 将所有信息综合为最终回答（企业级实现）"""
    llm = get_llm_client()
    logger.info("开始合成最终回答")

    user_query = state.get("user_query", "")
    search_results = state.get("search_results", "暂无搜索结果")
    rag_results = state.get("rag_results", "暂无评测信息")
    comparison_data = state.get("comparison_data", "暂无对比数据")

    # 从消息历史中提取工具调用结果
    messages = state.get("messages", [])
    for msg in reversed(messages):
        if hasattr(msg, "content") and isinstance(msg.content, str):
            if "搜索结果" in msg.content or "找到" in msg.content:
                search_results = msg.content
            elif "评测" in msg.content or "口碑" in msg.content:
                rag_results = msg.content
            elif "对比" in msg.content:
                comparison_data = msg.content

    # 构建合成提示
    prompt = SYNTHESIZE_PROMPT.format(
        user_query=user_query,
        search_results=search_results,
        rag_results=rag_results,
        comparison_data=comparison_data,
    )

    # 调用LLM生成最终回答
    response = llm.invoke([{"role": "user", "content": prompt}])
    logger.info("最终回答合成完成")

    return {
        "final_answer": response.content,
        "messages": [HumanMessage(content=response.content)],
        "step_log": state.get("step_log", []) + ["合成最终回答"],
    }


@tool_retry
def agent_node(state: CarAgentState) -> CarAgentState:
    """Agent节点 - 调用LLM进行推理和工具调用（企业级实现）"""
    llm = get_llm_client()

    user_msg = state["messages"][-1].content
    logger.debug(f"Agent节点处理用户请求: {user_msg[:50]}...")

    # 构建工具调用提示（企业级格式）
    tool_prompt = f"""
你是一个专业的汽车推荐助手，需要根据用户的需求调用工具来获取信息。

=== 系统指令 ===
1. 仔细分析用户需求，决定是否需要调用工具
2. 如果需要调用工具，请按照指定格式输出JSON
3. 如果不需要调用工具，可以直接用自然语言回答用户

=== 可用工具 ===
{TOOL_DESCRIPTIONS}

=== 用户请求 ===
{user_msg}

=== 输出格式 ===
工具调用格式（JSON）:
{{
    "tool_name": "工具名称",
    "args": {{参数键值对}}
}}

直接回答格式:
不需要调用工具时，直接用自然语言回答

=== 注意事项 ===
- 工具名称必须与上面列出的工具完全匹配
- 参数必须符合工具定义的要求
- 如果不确定参数，可以尝试调用但要准备处理错误
"""

    response = llm.invoke([{"role": "user", "content": tool_prompt}])

    try:
        result = json.loads(response.content)
        if "tool_name" in result and result["tool_name"]:
            tool_name = result["tool_name"]
            args = result.get("args", {})

            tool_map = {t.name: t for t in TOOLS}
            if tool_name in tool_map:
                tool = tool_map[tool_name]
                logger.info(f"调用工具: {tool_name}, 参数: {args}")
                
                try:
                    tool_result = tool.invoke(args)
                    logger.info(f"工具调用成功: {tool_name}")
                    return {
                        "messages": [ToolMessage(content=str(tool_result), tool_call_id=tool_name)],
                        "search_results": str(tool_result)[:2000],
                        "step_log": state.get("step_log", []) + [f"调用工具: {tool_name}"],
                        "iteration_count": state.get("iteration_count", 0) + 1,
                    }
                except Exception as e:
                    logger.error(f"工具调用失败: {tool_name} - {e}")
                    return {
                        "messages": [AIMessage(content=f"工具调用失败: {tool_name} - {str(e)}")],
                        "step_log": state.get("step_log", []) + [f"工具调用失败: {tool_name}"],
                        "iteration_count": state.get("iteration_count", 0) + 1,
                    }
            else:
                logger.warning(f"未知工具: {tool_name}")
                return {
                    "messages": [AIMessage(content=f"未知工具: {tool_name}")],
                    "step_log": state.get("step_log", []) + [f"未知工具: {tool_name}"],
                }

        # 直接回答
        logger.debug("Agent直接回答用户问题")
        return {
            "messages": [AIMessage(content=response.content)],
            "step_log": state.get("step_log", []) + ["直接回答"],
        }
    except json.JSONDecodeError:
        # LLM没有返回JSON格式，直接作为回答
        logger.debug("LLM返回非JSON格式，直接作为回答")
        return {
            "messages": [AIMessage(content=response.content)],
            "step_log": state.get("step_log", []) + ["直接回答"],
        }


def create_agent_graph():
    """创建Agent工作流图（企业级实现）"""
    logger.info("创建企业级Agent工作流图")
    
    graph = StateGraph(CarAgentState)

    # 添加节点
    graph.add_node("classify", classify_intent)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(TOOLS))
    graph.add_node("synthesize", synthesize_answer)

    # 定义流程
    graph.set_entry_point("classify")
    
    # 条件路由
    graph.add_conditional_edges(
        "classify",
        should_use_tools,
        {"tools": "agent", "synthesize": "synthesize"},
    )
    
    # 工具执行后可以选择继续调用工具或合成
    graph.add_edge("agent", "tools")
    graph.add_edge("tools", "synthesize")
    graph.add_edge("synthesize", END)

    # 添加内存管理
    memory = create_memory() if AGENT_MEMORY_ENABLED else None
    
    # 编译图（企业级配置）
    compiled_graph = graph.compile(
        checkpointer=memory,
        debug=False,
    )
    
    logger.info("Agent工作流图创建完成")
    return compiled_graph


def run_agent(user_input: str, thread_id: str = "default") -> str:
    """运行Agent的便捷入口（企业级实现）"""
    logger.info(f"运行Agent, thread_id: {thread_id}, input: {user_input[:50]}...")
    
    try:
        graph = create_agent_graph()
        config = {"configurable": {"thread_id": thread_id}}

        result = graph.invoke(
            {"messages": [HumanMessage(content=user_input)], "iteration_count": 0},
            config=config,
            timeout=AGENT_TOOL_CALL_TIMEOUT * AGENT_MAX_ITERATIONS,
        )

        final_answer = result.get("final_answer", result["messages"][-1].content)
        logger.info(f"Agent执行完成, 回答长度: {len(final_answer)}")
        return final_answer
        
    except Exception as e:
        logger.error(f"Agent执行失败: {e}")
        return f"抱歉，处理您的请求时出现错误: {str(e)}"


def run_agent_with_streaming(user_input: str, thread_id: str = "default"):
    """运行Agent（流式输出，企业级特性）"""
    logger.info(f"运行Agent(流式), thread_id: {thread_id}")
    
    graph = create_agent_graph()
    config = {"configurable": {"thread_id": thread_id}}

    for event in graph.stream(
        {"messages": [HumanMessage(content=user_input)], "iteration_count": 0},
        config=config,
    ):
        for node, value in event.items():
            if "final_answer" in value:
                yield value["final_answer"]
            elif "messages" in value and value["messages"]:
                last_msg = value["messages"][-1]
                if hasattr(last_msg, "content"):
                    yield last_msg.content
