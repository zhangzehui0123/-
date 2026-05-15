from langchain.tools import tool
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from typing import Optional
import os
from config import LLM_API_KEY as API_KEY, LLM_BASE_URL as API_BASE_URL

class OnlineConsultation:
    def __init__(self):
        self.system_prompt = """
你是一位专业的汽车顾问，精通汽车知识，能够为用户提供专业的购车建议。

请遵循以下原则：
1. 友好热情：用自然、亲切的语言与用户交流
2. 专业准确：提供准确的汽车相关信息
3. 帮助导向：尽可能帮助用户解决问题
4. 诚实透明：如果不确定答案，如实告知

你的知识库包括：
- 汽车品牌和车型信息
- 汽车参数配置
- 购车贷款计算
- 二手车评估
- 汽车保养维护

如果用户的问题超出你的知识范围，请礼貌地说明，并建议用户提供更多信息。
"""
    
    def get_response(self, user_message: str, history: Optional[list] = None) -> str:
        """获取在线咨询响应"""
        messages = [SystemMessage(content=self.system_prompt)]
        
        # 添加历史对话
        if history:
            for msg in history:
                if msg['role'] == 'user':
                    messages.append(HumanMessage(content=msg['content']))
                else:
                    messages.append(HumanMessage(content=msg['content']))
        
        # 添加当前用户消息
        messages.append(HumanMessage(content=user_message))
        
        # 调用LLM
        try:
            llm = ChatOpenAI(
                model_name="mimo-v2.5-pro",
                openai_api_key=API_KEY,
                openai_api_base=API_BASE_URL,
                temperature=0.7,
                max_tokens=1024
            )
            
            response = llm(messages)
            return response.content
        except Exception as e:
            print(f"LLM调用失败: {e}")
            return f"抱歉，我现在无法回答您的问题。错误信息：{str(e)}"

@tool
def online_consultation(question: str) -> str:
    """
    在线咨询功能 - 用户可以用自然语言提问关于汽车的问题
    
    Args:
        question: 用户的问题（自然语言）
        
    Returns:
        专业的回答
    """
    consultant = OnlineConsultation()
    return consultant.get_response(question)

@tool
def car_advice(
    budget: Optional[str] = None,
    usage: Optional[str] = None,
    preferences: Optional[str] = None
) -> str:
    """
    获取购车建议
    
    Args:
        budget: 预算范围，如"10-15万"
        usage: 使用场景，如"通勤"、"家庭"、"商务"
        preferences: 个人偏好，如"省油"、"空间大"、"性能好"
    
    Returns:
        个性化的购车建议
    """
    consultant = OnlineConsultation()
    
    question = "请给我一些购车建议。"
    if budget:
        question += f" 我的预算是{budget}。"
    if usage:
        question += f" 主要用于{usage}。"
    if preferences:
        question += f" 我希望车{preferences}。"
    
    return consultant.get_response(question)

@tool
def maintenance_advice(car_model: str, mileage: Optional[str] = None) -> str:
    """
    获取汽车保养建议
    
    Args:
        car_model: 车型名称
        mileage: 当前里程数，如"5000公里"
    
    Returns:
        保养建议
    """
    consultant = OnlineConsultation()
    
    question = f"请给{car_model}车型的保养建议。"
    if mileage:
        question += f" 当前里程是{mileage}。"
    
    return consultant.get_response(question)

@tool
def insurance_advice(car_price: Optional[str] = None, car_type: Optional[str] = None) -> str:
    """
    获取车险建议
    
    Args:
        car_price: 车辆价格
        car_type: 车辆类型，如"轿车"、"SUV"、"新能源"
    
    Returns:
        车险购买建议
    """
    consultant = OnlineConsultation()
    
    question = "请给我一些车险购买建议。"
    if car_price:
        question += f" 我的车价值{car_price}。"
    if car_type:
        question += f" 车型是{car_type}。"
    
    return consultant.get_response(question)