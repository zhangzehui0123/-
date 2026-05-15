"""HTTP缓存模块 - 企业级缓存实现"""
import time
import hashlib
from functools import wraps
from typing import Any, Callable, Optional, Dict
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import (
    CACHE_ENABLED, CACHE_TYPE, CACHE_TTL, CACHE_MAX_SIZE,
    REDIS_HOST, REDIS_PORT, REDIS_DB, REDIS_PASSWORD
)


class CacheManager:
    """企业级缓存管理器"""
    
    def __init__(self):
        self._cache = {}
        self._cache_metadata = {}  # 存储过期时间等元数据
        self._redis_client = None
        self._init_cache()
    
    def _init_cache(self):
        """初始化缓存后端"""
        if CACHE_TYPE == "redis" and CACHE_ENABLED:
            try:
                import redis
                self._redis_client = redis.Redis(
                    host=REDIS_HOST,
                    port=REDIS_PORT,
                    db=REDIS_DB,
                    password=REDIS_PASSWORD,
                    decode_responses=True
                )
                # 测试连接
                self._redis_client.ping()
            except ImportError:
                print("警告: redis模块未安装，使用内存缓存")
            except Exception as e:
                print(f"警告: Redis连接失败，使用内存缓存: {e}")
    
    def _generate_key(self, func: Callable, *args, **kwargs) -> str:
        """生成缓存键"""
        key_parts = [func.__module__, func.__name__]
        
        # 添加位置参数
        for arg in args:
            key_parts.append(str(arg))
        
        # 添加关键字参数（按字母顺序排序以确保一致性）
        for key in sorted(kwargs.keys()):
            key_parts.append(f"{key}={kwargs[key]}")
        
        # 生成哈希
        return hashlib.md5("|".join(key_parts).encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        if not CACHE_ENABLED:
            return None
        
        if self._redis_client:
            try:
                value = self._redis_client.get(key)
                if value:
                    import json
                    return json.loads(value)
                return None
            except Exception:
                return self._get_memory(key)
        else:
            return self._get_memory(key)
    
    def _get_memory(self, key: str) -> Optional[Any]:
        """从内存获取缓存"""
        if key not in self._cache:
            return None
        
        # 检查过期
        if time.time() > self._cache_metadata.get(key, {}).get("expire_at", 0):
            self.delete(key)
            return None
        
        return self._cache.get(key)
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """设置缓存值"""
        if not CACHE_ENABLED:
            return
        
        ttl = ttl or CACHE_TTL
        expire_at = time.time() + ttl
        
        if self._redis_client:
            try:
                import json
                self._redis_client.setex(key, ttl, json.dumps(value))
                return
            except Exception:
                self._set_memory(key, value, expire_at)
        else:
            self._set_memory(key, value, expire_at)
    
    def _set_memory(self, key: str, value: Any, expire_at: float) -> None:
        """设置内存缓存"""
        # 检查是否需要清理
        if len(self._cache) >= CACHE_MAX_SIZE:
            self._cleanup()
        
        self._cache[key] = value
        self._cache_metadata[key] = {"expire_at": expire_at, "created_at": time.time()}
    
    def delete(self, key: str) -> None:
        """删除缓存"""
        if not CACHE_ENABLED:
            return
        
        if self._redis_client:
            try:
                self._redis_client.delete(key)
                return
            except Exception:
                pass
        
        self._cache.pop(key, None)
        self._cache_metadata.pop(key, None)
    
    def _cleanup(self) -> None:
        """清理过期缓存和最旧的缓存"""
        now = time.time()
        to_delete = []
        
        # 收集过期缓存
        for key, metadata in self._cache_metadata.items():
            if metadata.get("expire_at", 0) < now:
                to_delete.append(key)
        
        # 如果过期缓存不够，删除最旧的
        if len(to_delete) == 0 and len(self._cache) >= CACHE_MAX_SIZE:
            oldest_key = min(self._cache_metadata.keys(), 
                          key=lambda k: self._cache_metadata[k].get("created_at", 0))
            to_delete.append(oldest_key)
        
        for key in to_delete:
            self.delete(key)
    
    def clear(self) -> None:
        """清空所有缓存"""
        if not CACHE_ENABLED:
            return
        
        if self._redis_client:
            try:
                self._redis_client.flushdb()
                return
            except Exception:
                pass
        
        self._cache.clear()
        self._cache_metadata.clear()
    
    def cached(self, ttl: Optional[int] = None):
        """装饰器：缓存函数结果"""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                if not CACHE_ENABLED:
                    return func(*args, **kwargs)
                
                key = self._generate_key(func, *args, **kwargs)
                cached_value = self.get(key)
                
                if cached_value is not None:
                    return cached_value
                
                result = func(*args, **kwargs)
                self.set(key, result, ttl)
                return result
            
            return wrapper
        return decorator


# 单例模式
_cache_manager = None

def get_cache_manager() -> CacheManager:
    """获取缓存管理器实例"""
    global _cache_manager
    if _cache_manager is None:
        _cache_manager = CacheManager()
    return _cache_manager


# 便捷装饰器
def cached(ttl: Optional[int] = None):
    """便捷缓存装饰器"""
    return get_cache_manager().cached(ttl)


# HTTP响应缓存工具
class HttpResponseCache:
    """HTTP响应缓存工具"""
    
    @staticmethod
    def generate_etag(data: Any) -> str:
        """生成ETag"""
        import json
        return hashlib.md5(json.dumps(data, sort_keys=True).encode()).hexdigest()
    
    @staticmethod
    def get_cache_control_header(ttl: int = CACHE_TTL) -> str:
        """生成Cache-Control响应头"""
        return f"max-age={ttl}, public"


# 实例化
cache_manager = get_cache_manager()
