"""加密工具模块 - 企业级数据加密实现"""
import hashlib
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
import bcrypt
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import ENCRYPTION_KEY_PATH


class EncryptionManager:
    """企业级加密管理器"""
    
    def __init__(self):
        self._fernet = None
        self._load_or_generate_key()
    
    def _load_or_generate_key(self):
        """加载或生成加密密钥"""
        key_path = Path(ENCRYPTION_KEY_PATH)
        
        if key_path.exists():
            with open(key_path, 'rb') as f:
                self._key = f.read()
        else:
            self._key = Fernet.generate_key()
            key_path.parent.mkdir(parents=True, exist_ok=True)
            with open(key_path, 'wb') as f:
                f.write(self._key)
        
        self._fernet = Fernet(self._key)
    
    def encrypt_field(self, data: str) -> str:
        """字段级加密 - 用于加密敏感数据如手机号、邮箱"""
        if not data:
            return data
        return self._fernet.encrypt(data.encode()).decode()
    
    def decrypt_field(self, encrypted_data: str) -> str:
        """字段级解密"""
        if not encrypted_data:
            return encrypted_data
        return self._fernet.decrypt(encrypted_data.encode()).decode()
    
    @staticmethod
    def hash_password(password: str, salt_rounds: int = 12) -> str:
        """安全的密码哈希 - 使用bcrypt"""
        salt = bcrypt.gensalt(rounds=salt_rounds)
        return bcrypt.hashpw(password.encode(), salt).decode()
    
    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:
        """验证密码"""
        try:
            return bcrypt.checkpw(password.encode(), hashed_password.encode())
        except Exception:
            return False
    
    @staticmethod
    def generate_token(length: int = 32) -> str:
        """生成安全的随机令牌"""
        return os.urandom(length).hex()
    
    @staticmethod
    def sha256_hash(data: str) -> str:
        """SHA256哈希 - 用于非敏感数据的唯一标识"""
        return hashlib.sha256(data.encode()).hexdigest()


# 单例模式
_encryption_manager = None

def get_encryption_manager() -> EncryptionManager:
    """获取加密管理器实例"""
    global _encryption_manager
    if _encryption_manager is None:
        _encryption_manager = EncryptionManager()
    return _encryption_manager


# 便捷函数
def encrypt_field(data: str) -> str:
    """便捷加密函数"""
    return get_encryption_manager().encrypt_field(data)

def decrypt_field(encrypted_data: str) -> str:
    """便捷解密函数"""
    return get_encryption_manager().decrypt_field(encrypted_data)

def hash_password(password: str) -> str:
    """便捷密码哈希函数"""
    return EncryptionManager.hash_password(password)

def verify_password(password: str, hashed_password: str) -> bool:
    """便捷密码验证函数"""
    return EncryptionManager.verify_password(password, hashed_password)
