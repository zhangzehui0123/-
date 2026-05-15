"""User management module - registration, login, favorites, history (enterprise encryption)"""
import time
import sqlite3
import bcrypt


def _get_db_path():
    """Get database path"""
    from pathlib import Path
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent.parent))
    from config import DATA_DIR
    return DATA_DIR / "car.db"


def _get_connection():
    """Get SQLite connection"""
    db_path = _get_db_path()
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def _hash_password(password: str) -> str:
    """Secure password hashing using bcrypt"""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode(), salt).decode()


def _verify_password(password: str, hashed_password: str) -> bool:
    """Verify password"""
    try:
        return bcrypt.checkpw(password.encode(), hashed_password.encode())
    except Exception:
        return False


def _encrypt_field(data: str) -> str:
    """Field-level encryption"""
    if not data:
        return data
    from src.utils.encryption import get_encryption_manager
    return get_encryption_manager().encrypt_field(data)


def _decrypt_field(encrypted_data: str) -> str:
    """Field-level decryption"""
    if not encrypted_data:
        return encrypted_data
    from src.utils.encryption import get_encryption_manager
    return get_encryption_manager().decrypt_field(encrypted_data)


def register_user(username: str, password: str, email: str = None, phone: str = None) -> bool:
    """Register user - password hashed with bcrypt, sensitive fields encrypted"""
    try:
        from config import ENCRYPTION_ENABLED

        encrypted_email = _encrypt_field(email) if email and ENCRYPTION_ENABLED else email
        encrypted_phone = _encrypt_field(phone) if phone and ENCRYPTION_ENABLED else phone

        conn = _get_connection()
        try:
            conn.execute(
                "INSERT INTO users (username, password_hash, email, phone) VALUES (?, ?, ?, ?)",
                (username, _hash_password(password), encrypted_email, encrypted_phone)
            )
            conn.commit()
            return True
        finally:
            conn.close()
    except Exception as e:
        print(f"Registration failed: {e}")
        return False


def login_user(username: str, password: str) -> dict:
    """User login - password verification using bcrypt"""
    from config import ENCRYPTION_ENABLED

    conn = _get_connection()
    try:
        user = conn.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        ).fetchone()
        user = dict(user) if user else None

        if user and _verify_password(password, user["password_hash"]):
            if ENCRYPTION_ENABLED:
                if user.get("email"):
                    user["email"] = _decrypt_field(user["email"])
                if user.get("phone"):
                    user["phone"] = _decrypt_field(user["phone"])

            now = time.strftime("%Y-%m-%d %H:%M:%S")
            conn.execute("UPDATE users SET last_login=? WHERE id=?", (now, user["id"]))
            conn.commit()

            return user

        return None
    finally:
        conn.close()


def add_favorite(user_id: int, model_id: int) -> bool:
    """Add favorite"""
    try:
        conn = _get_connection()
        try:
            conn.execute(
                "INSERT OR IGNORE INTO favorites (user_id, model_id) VALUES (?, ?)",
                (user_id, model_id)
            )
            conn.commit()
            return True
        finally:
            conn.close()
    except Exception as e:
        print(f"Add favorite failed: {e}")
        return False


def remove_favorite(user_id: int, model_id: int) -> bool:
    """Remove favorite"""
    try:
        conn = _get_connection()
        try:
            conn.execute(
                "DELETE FROM favorites WHERE user_id=? AND model_id=?",
                (user_id, model_id)
            )
            conn.commit()
            return True
        finally:
            conn.close()
    except Exception as e:
        print(f"Remove favorite failed: {e}")
        return False


def get_favorites(user_id: int) -> list[dict]:
    """Get user favorites"""
    conn = _get_connection()
    try:
        sql = """
            SELECT m.name AS model_name, m.image_url, b.name AS brand_name, f.created_at
            FROM favorites f
            JOIN models m ON f.model_id = m.id
            JOIN brands b ON m.brand_id = b.id
            WHERE f.user_id = ?
            ORDER BY f.created_at DESC
        """
        rows = conn.execute(sql, (user_id,)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def add_browsing_history(user_id: int, model_id: int) -> bool:
    """Add browsing history"""
    try:
        conn = _get_connection()
        try:
            now = time.strftime("%Y-%m-%d %H:%M:%S")
            conn.execute(
                "INSERT INTO browsing_history (user_id, model_id, viewed_at) VALUES (?, ?, ?)",
                (user_id, model_id, now)
            )
            conn.commit()
            return True
        finally:
            conn.close()
    except Exception as e:
        print(f"Add browsing history failed: {e}")
        return False


def get_browsing_history(user_id: int, limit: int = 10) -> list[dict]:
    """Get user browsing history"""
    conn = _get_connection()
    try:
        sql = """
            SELECT m.name AS model_name, m.image_url, b.name AS brand_name, h.viewed_at
            FROM browsing_history h
            JOIN models m ON h.model_id = m.id
            JOIN brands b ON m.brand_id = b.id
            WHERE h.user_id = ?
            ORDER BY h.viewed_at DESC
            LIMIT ?
        """
        rows = conn.execute(sql, (user_id, limit)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def is_favorite(user_id: int, model_id: int) -> bool:
    """Check if model is favorite"""
    conn = _get_connection()
    try:
        count = conn.execute(
            "SELECT COUNT(*) FROM favorites WHERE user_id=? AND model_id=?",
            (user_id, model_id)
        ).fetchone()[0]
        return count > 0
    finally:
        conn.close()


def get_user_by_id(user_id: int) -> dict:
    """Get user by ID with decrypted sensitive fields"""
    from config import ENCRYPTION_ENABLED

    conn = _get_connection()
    try:
        user = conn.execute(
            "SELECT id, username, email, phone, created_at, last_login FROM users WHERE id=?",
            (user_id,)
        ).fetchone()
        user = dict(user) if user else None

        if user and ENCRYPTION_ENABLED:
            if user.get("email"):
                user["email"] = _decrypt_field(user["email"])
            if user.get("phone"):
                user["phone"] = _decrypt_field(user["phone"])

        return user
    finally:
        conn.close()