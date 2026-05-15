"""Database connection management and CRUD operations - SQLite only"""
import sqlite3
from contextlib import contextmanager
from pathlib import Path
import logging

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import DB_PATH
from src.database.schema import init_db_sqlite

logger = logging.getLogger(__name__)


@contextmanager
def get_connection(db_path=None):
    """Get database connection context manager"""
    path = db_path or DB_PATH
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.error(f"SQLite transaction rollback: {e}")
        raise
    finally:
        conn.close()


def init_database(db_path=None):
    """Initialize database"""
    logger.info(f"Initializing database: SQLite")
    with get_connection(db_path) as conn:
        init_db_sqlite(conn)
    logger.info(f"Database initialization complete: SQLite")


def insert_brand(conn, name, country=None, description=None):
    """Insert brand"""
    conn.execute(
        "INSERT OR IGNORE INTO brands (name, country, description) VALUES (?, ?, ?)",
        (name, country, description)
    )
    return conn.execute("SELECT id FROM brands WHERE name=?", (name,)).fetchone()["id"]


def insert_model(conn, brand_id, name, category=None, body_type=None, year=2024, description=None, image_url=None):
    """Insert model"""
    conn.execute(
        "INSERT INTO models (brand_id, name, category, body_type, year, description, image_url) VALUES (?,?,?,?,?,?,?)",
        (brand_id, name, category, body_type, year, description, image_url)
    )
    return conn.execute("SELECT last_insert_rowid()").fetchone()[0]


def insert_trim(conn, model_id, name, msrp=None, **kwargs):
    """Insert trim configuration"""
    fields = {"model_id": model_id, "name": name, "msrp": msrp}
    fields.update(kwargs)
    columns = ", ".join(fields.keys())
    placeholders = ", ".join(["?"] * len(fields))
    conn.execute(f"INSERT INTO trims ({columns}) VALUES ({placeholders})", list(fields.values()))
    return conn.execute("SELECT last_insert_rowid()").fetchone()[0]


def insert_feature(conn, name, category=None):
    """Insert feature"""
    conn.execute("INSERT OR IGNORE INTO features (name, category) VALUES (?, ?)", (name, category))
    return conn.execute("SELECT id FROM features WHERE name=?", (name,)).fetchone()["id"]


def link_trim_feature(conn, trim_id, feature_id, is_standard=1):
    """Link trim with feature"""
    conn.execute(
        "INSERT OR REPLACE INTO trim_features (trim_id, feature_id, is_standard) VALUES (?,?,?)",
        (trim_id, feature_id, is_standard)
    )


def insert_pros_cons(conn, model_id, type_, content, source=None):
    """Insert pros and cons"""
    conn.execute(
        "INSERT INTO pros_cons (model_id, type, content, source) VALUES (?,?,?,?)",
        (model_id, type_, content, source)
    )


def insert_review(conn, model_id, content, title=None, source=None, review_type=None):
    """Insert review"""
    conn.execute(
        "INSERT INTO reviews (model_id, title, content, source, review_type) VALUES (?,?,?,?,?)",
        (model_id, title, content, source, review_type)
    )