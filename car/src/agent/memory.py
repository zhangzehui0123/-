"""对话记忆管理 - 支持多轮对话记忆"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
import json
import hashlib


class ConversationMemory:
    """对话记忆管理器"""
    
    def __init__(self, max_history_length: int = 20, max_summary_length: int = 3):
        """
        初始化对话记忆
        
        Args:
            max_history_length: 最大历史对话条数
            max_summary_length: 最大摘要条数
        """
        self.max_history_length = max_history_length
        self.max_summary_length = max_summary_length
        self.conversations: Dict[str, List[Dict]] = {}
        self.summaries: Dict[str, List[str]] = {}
    
    def get_conversation_id(self, user_id: str) -> str:
        """生成对话ID"""
        return hashlib.md5(user_id.encode()).hexdigest()
    
    def add_message(self, user_id: str, role: str, content: str, timestamp: Optional[datetime] = None):
        """
        添加对话消息
        
        Args:
            user_id: 用户ID
            role: 角色 (user/assistant/system)
            content: 消息内容
            timestamp: 时间戳
        """
        conv_id = self.get_conversation_id(user_id)
        
        if conv_id not in self.conversations:
            self.conversations[conv_id] = []
        
        message = {
            "role": role,
            "content": content,
            "timestamp": timestamp.isoformat() if timestamp else datetime.now().isoformat()
        }
        
        self.conversations[conv_id].append(message)
        
        # 保持历史长度限制
        if len(self.conversations[conv_id]) > self.max_history_length:
            self.conversations[conv_id] = self.conversations[conv_id][-self.max_history_length:]
    
    def get_history(self, user_id: str, limit: Optional[int] = None) -> List[Dict]:
        """
        获取对话历史
        
        Args:
            user_id: 用户ID
            limit: 返回条数限制
        
        Returns:
            对话历史列表
        """
        conv_id = self.get_conversation_id(user_id)
        
        if conv_id not in self.conversations:
            return []
        
        history = self.conversations[conv_id]
        
        if limit is not None and limit > 0:
            return history[-limit:]
        
        return history
    
    def get_history_as_messages(self, user_id: str, limit: Optional[int] = None) -> List[BaseMessage]:
        """
        获取对话历史作为LangChain消息对象
        
        Args:
            user_id: 用户ID
            limit: 返回条数限制
        
        Returns:
            消息对象列表
        """
        history = self.get_history(user_id, limit)
        messages = []
        
        for msg in history:
            role = msg["role"]
            content = msg["content"]
            
            if role == "user":
                messages.append(HumanMessage(content=content))
            elif role == "assistant":
                messages.append(AIMessage(content=content))
            elif role == "system":
                messages.append(SystemMessage(content=content))
        
        return messages
    
    def summarize_conversation(self, user_id: str, summary: str):
        """
        添加对话摘要
        
        Args:
            user_id: 用户ID
            summary: 对话摘要
        """
        conv_id = self.get_conversation_id(user_id)
        
        if conv_id not in self.summaries:
            self.summaries[conv_id] = []
        
        self.summaries[conv_id].append({
            "summary": summary,
            "timestamp": datetime.now().isoformat()
        })
        
        # 保持摘要数量限制
        if len(self.summaries[conv_id]) > self.max_summary_length:
            self.summaries[conv_id] = self.summaries[conv_id][-self.max_summary_length:]
    
    def get_summaries(self, user_id: str) -> List[str]:
        """
        获取对话摘要列表
        
        Args:
            user_id: 用户ID
        
        Returns:
            摘要列表
        """
        conv_id = self.get_conversation_id(user_id)
        
        if conv_id not in self.summaries:
            return []
        
        return [s["summary"] for s in self.summaries[conv_id]]
    
    def get_context(self, user_id: str, include_summary: bool = True) -> str:
        """
        获取完整的对话上下文
        
        Args:
            user_id: 用户ID
            include_summary: 是否包含摘要
        
        Returns:
            上下文字符串
        """
        context_parts = []
        
        # 添加摘要
        if include_summary:
            summaries = self.get_summaries(user_id)
            if summaries:
                context_parts.append(f"对话摘要: {' | '.join(summaries)}")
        
        # 添加最近对话历史
        history = self.get_history(user_id, limit=5)
        if history:
            context_parts.append("最近对话:")
            for msg in history:
                role_name = "用户" if msg["role"] == "user" else "助手"
                context_parts.append(f"{role_name}: {msg['content']}")
        
        return "\n".join(context_parts)
    
    def clear_history(self, user_id: str):
        """
        清除用户对话历史
        
        Args:
            user_id: 用户ID
        """
        conv_id = self.get_conversation_id(user_id)
        
        if conv_id in self.conversations:
            del self.conversations[conv_id]
        
        if conv_id in self.summaries:
            del self.summaries[conv_id]
    
    def get_conversation_count(self, user_id: str) -> int:
        """
        获取对话消息数量
        
        Args:
            user_id: 用户ID
        
        Returns:
            消息数量
        """
        conv_id = self.get_conversation_id(user_id)
        return len(self.conversations.get(conv_id, []))
    
    def save_to_file(self, file_path: str):
        """
        保存对话记忆到文件
        
        Args:
            file_path: 文件路径
        """
        data = {
            "conversations": self.conversations,
            "summaries": self.summaries,
            "max_history_length": self.max_history_length,
            "max_summary_length": self.max_summary_length
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def load_from_file(self, file_path: str):
        """
        从文件加载对话记忆
        
        Args:
            file_path: 文件路径
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
                self.conversations = data.get("conversations", {})
                self.summaries = data.get("summaries", {})
                
                if "max_history_length" in data:
                    self.max_history_length = data["max_history_length"]
                
                if "max_summary_length" in data:
                    self.max_summary_length = data["max_summary_length"]
        except FileNotFoundError:
            pass


class MemoryManager:
    """全局对话记忆管理器"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.memory = ConversationMemory()
            cls._instance.langgraph_memory = MemorySaver()
        return cls._instance
    
    def get_conversation_memory(self) -> ConversationMemory:
        """获取对话记忆实例"""
        return self.memory
    
    def get_langgraph_memory(self) -> MemorySaver:
        """获取LangGraph记忆实例"""
        return self.langgraph_memory


# 全局记忆实例
global_memory_manager = MemoryManager()


def get_memory_manager() -> MemoryManager:
    """获取全局记忆管理器"""
    return global_memory_manager


def create_memory() -> MemorySaver:
    """创建Agent对话记忆实例（保持向后兼容）"""
    return global_memory_manager.get_langgraph_memory()
