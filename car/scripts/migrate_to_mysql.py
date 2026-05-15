"""数据迁移脚本 - 将SQLite数据迁移到MySQL"""
import sqlite3
import mysql.connector
from pathlib import Path
import os

# 添加项目路径
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import DB_PATH, MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE


def create_mysql_database():
    """创建MySQL数据库"""
    try:
        conn = mysql.connector.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD
        )
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {MYSQL_DATABASE}")
        conn.close()
        print(f"数据库 {MYSQL_DATABASE} 创建成功")
    except Exception as e:
        print(f"创建数据库失败: {e}")


def migrate_data():
    """迁移数据"""
    # 连接SQLite
    sqlite_conn = sqlite3.connect(str(DB_PATH))
    sqlite_conn.row_factory = sqlite3.Row
    
    # 连接MySQL
    mysql_conn = mysql.connector.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DATABASE
    )
    mysql_cursor = mysql_conn.cursor()
    
    # 创建表结构
    create_tables(mysql_conn)
    
    # 迁移品牌表
    migrate_table(sqlite_conn, mysql_conn, "brands")
    
    # 迁移车系表
    migrate_table(sqlite_conn, mysql_conn, "models")
    
    # 迁移车型配置表
    migrate_table(sqlite_conn, mysql_conn, "trims")
    
    # 迁移配置项表
    migrate_table(sqlite_conn, mysql_conn, "features")
    
    # 迁移车型-配置关联表
    migrate_table(sqlite_conn, mysql_conn, "trim_features")
    
    # 迁移优缺点表
    migrate_table(sqlite_conn, mysql_conn, "pros_cons")
    
    # 迁移评测文章表
    migrate_table(sqlite_conn, mysql_conn, "reviews")
    
    mysql_conn.commit()
    sqlite_conn.close()
    mysql_conn.close()
    print("数据迁移完成")


def create_tables(conn):
    """创建MySQL表结构"""
    cursor = conn.cursor()
    
    tables = {
        "brands": """
            CREATE TABLE IF NOT EXISTS brands (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL UNIQUE,
                country VARCHAR(50),
                description TEXT,
                INDEX idx_brands_name (name)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """,
        "models": """
            CREATE TABLE IF NOT EXISTS models (
                id INT AUTO_INCREMENT PRIMARY KEY,
                brand_id INT NOT NULL,
                name VARCHAR(100) NOT NULL,
                category VARCHAR(50),
                body_type VARCHAR(50),
                year INT,
                description TEXT,
                image_url VARCHAR(500),
                FOREIGN KEY (brand_id) REFERENCES brands(id),
                INDEX idx_models_brand (brand_id),
                INDEX idx_models_category (category)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """,
        "trims": """
            CREATE TABLE IF NOT EXISTS trims (
                id INT AUTO_INCREMENT PRIMARY KEY,
                model_id INT NOT NULL,
                name VARCHAR(100) NOT NULL,
                msrp DECIMAL(10,2),
                engine VARCHAR(100),
                displacement VARCHAR(20),
                horsepower INT,
                torque INT,
                transmission VARCHAR(50),
                drive_type VARCHAR(20),
                fuel_type VARCHAR(20),
                length DECIMAL(10,2),
                width DECIMAL(10,2),
                height DECIMAL(10,2),
                wheelbase DECIMAL(10,2),
                curb_weight DECIMAL(10,2),
                trunk_volume DECIMAL(10,2),
                fuel_consumption DECIMAL(10,2),
                electric_range DECIMAL(10,2),
                zero_to_hundred DECIMAL(10,2),
                top_speed INT,
                FOREIGN KEY (model_id) REFERENCES models(id),
                INDEX idx_trims_model (model_id),
                INDEX idx_trims_msrp (msrp),
                INDEX idx_trims_fuel_type (fuel_type)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """,
        "features": """
            CREATE TABLE IF NOT EXISTS features (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                category VARCHAR(50),
                INDEX idx_features_name (name)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """,
        "trim_features": """
            CREATE TABLE IF NOT EXISTS trim_features (
                trim_id INT NOT NULL,
                feature_id INT NOT NULL,
                is_standard TINYINT DEFAULT 1,
                PRIMARY KEY (trim_id, feature_id),
                FOREIGN KEY (trim_id) REFERENCES trims(id),
                FOREIGN KEY (feature_id) REFERENCES features(id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """,
        "pros_cons": """
            CREATE TABLE IF NOT EXISTS pros_cons (
                id INT AUTO_INCREMENT PRIMARY KEY,
                model_id INT NOT NULL,
                type VARCHAR(10) NOT NULL,
                content TEXT NOT NULL,
                source VARCHAR(200),
                FOREIGN KEY (model_id) REFERENCES models(id),
                INDEX idx_proscons_model (model_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """,
        "reviews": """
            CREATE TABLE IF NOT EXISTS reviews (
                id INT AUTO_INCREMENT PRIMARY KEY,
                model_id INT,
                title VARCHAR(200),
                content TEXT NOT NULL,
                source VARCHAR(200),
                review_type VARCHAR(50),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (model_id) REFERENCES models(id),
                INDEX idx_reviews_model (model_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """
    }
    
    for table_name, sql in tables.items():
        cursor.execute(sql)
        print(f"表 {table_name} 创建成功")


def migrate_table(sqlite_conn, mysql_conn, table_name):
    """迁移单张表"""
    sqlite_cursor = sqlite_conn.execute(f"SELECT * FROM {table_name}")
    rows = sqlite_cursor.fetchall()
    
    if not rows:
        print(f"表 {table_name} 无数据")
        return
    
    columns = [col[0] for col in sqlite_cursor.description]
    placeholders = ", ".join(["%s"] * len(columns))
    sql = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"
    
    mysql_cursor = mysql_conn.cursor()
    
    count = 0
    for row in rows:
        try:
            values = tuple(row)
            mysql_cursor.execute(sql, values)
            count += 1
        except Exception as e:
            print(f"插入 {table_name} 失败: {e}")
    
    print(f"表 {table_name} 迁移 {count} 条记录")


if __name__ == "__main__":
    create_mysql_database()
    migrate_data()
