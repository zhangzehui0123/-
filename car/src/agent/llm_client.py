"""LLM客户端封装 - 使用原生OpenAI客户端"""
from openai import OpenAI
from config import LLM_BASE_URL, LLM_API_KEY, LLM_MODEL, LLM_TEMPERATURE


class LLMClient:
    """LLM客户端封装类"""
    
    def __init__(self):
        self.client = OpenAI(
            base_url=LLM_BASE_URL,
            api_key=LLM_API_KEY,
        )
        self.model = LLM_MODEL
        self.temperature = LLM_TEMPERATURE
    
    def invoke(self, messages, temperature=None):
        """调用LLM"""
        if isinstance(messages, list) and len(messages) > 0:
            openai_messages = []
            for msg in messages:
                if hasattr(msg, 'content') and hasattr(msg, 'role'):
                    openai_messages.append({
                        "role": msg.role,
                        "content": msg.content
                    })
                elif isinstance(msg, dict):
                    openai_messages.append(msg)
                else:
                    openai_messages.append({
                        "role": "user",
                        "content": str(msg)
                    })
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=openai_messages,
                temperature=temperature or self.temperature,
                max_tokens=2048
            )
            
            class FakeResponse:
                content = response.choices[0].message.content
            
            return FakeResponse()
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": str(messages)}],
            temperature=temperature or self.temperature,
            max_tokens=2048
        )
        
        class FakeResponse:
            content = response.choices[0].message.content
        
        return FakeResponse()


def get_llm_client():
    """获取LLM客户端实例"""
    return LLMClient()
