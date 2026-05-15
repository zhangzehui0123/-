"""数据库表结构定义 - 企业级索引优化"""

CREATE_TABLES_SQLITE = """
-- 品牌表
CREATE TABLE IF NOT EXISTS brands (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    country TEXT,
    description TEXT
);
-- 单列索引
CREATE INDEX IF NOT EXISTS idx_brands_name ON brands(name);
-- 全文索引（支持品牌搜索）
CREATE VIRTUAL TABLE IF NOT EXISTS brands_fts USING fts5(id, name, country, description, content='brands');

-- 车系表
CREATE TABLE IF NOT EXISTS models (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    brand_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    category TEXT,           -- 轿车/SUV/MPV/新能源
    body_type TEXT,          -- 紧凑型/中型/中大型等
    year INTEGER,
    description TEXT,
    image_url TEXT,          -- 车型图片URL
    FOREIGN KEY (brand_id) REFERENCES brands(id)
);
-- 复合索引：常用查询场景
CREATE INDEX IF NOT EXISTS idx_models_brand_id ON models(brand_id);
CREATE INDEX IF NOT EXISTS idx_models_category ON models(category);
CREATE INDEX IF NOT EXISTS idx_models_body_type ON models(body_type);
CREATE INDEX IF NOT EXISTS idx_models_brand_category ON models(brand_id, category);
CREATE INDEX IF NOT EXISTS idx_models_year_category ON models(year, category);
-- 全文索引
CREATE VIRTUAL TABLE IF NOT EXISTS models_fts USING fts5(id, name, category, body_type, description, content='models');

-- 车型配置表(具体款)
CREATE TABLE IF NOT EXISTS trims (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    msrp REAL,               -- 指导价(万元)
    engine TEXT,              -- 发动机型号
    displacement TEXT,        -- 排量 如 "1.5T", "2.0L"
    horsepower INTEGER,       -- 马力(ps)
    torque INTEGER,           -- 扭矩(N·m)
    transmission TEXT,        -- 变速箱 如 "7DCT", "CVT", "8AT"
    drive_type TEXT,          -- 驱动方式 前驱/后驱/四驱
    fuel_type TEXT,           -- 燃油类型 汽油/柴油/纯电/插混/增程
    length REAL,              -- 长(mm)
    width REAL,               -- 宽(mm)
    height REAL,              -- 高(mm)
    wheelbase REAL,           -- 轴距(mm)
    curb_weight REAL,         -- 整备质量(kg)
    trunk_volume REAL,        -- 后备箱容积(L)
    fuel_consumption REAL,    -- 综合油耗(L/100km) 或 电耗(kWh/100km)
    electric_range REAL,      -- 纯电续航(km)
    zero_to_hundred REAL,     -- 0-100km/h加速(秒)
    top_speed INTEGER,        -- 最高车速(km/h)
    FOREIGN KEY (model_id) REFERENCES models(id)
);
-- 复合索引：优化常用查询
CREATE INDEX IF NOT EXISTS idx_trims_model_id ON trims(model_id);
CREATE INDEX IF NOT EXISTS idx_trims_msrp ON trims(msrp);
CREATE INDEX IF NOT EXISTS idx_trims_fuel_type ON trims(fuel_type);
CREATE INDEX IF NOT EXISTS idx_trims_horsepower ON trims(horsepower);
CREATE INDEX IF NOT EXISTS idx_trims_model_msrp ON trims(model_id, msrp);
CREATE INDEX IF NOT EXISTS idx_trims_fuel_msrp ON trims(fuel_type, msrp);
CREATE INDEX IF NOT EXISTS idx_trims_model_fuel ON trims(model_id, fuel_type);

-- 配置项表
CREATE TABLE IF NOT EXISTS features (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT             -- 安全/舒适/科技/外观/内饰
);
CREATE INDEX IF NOT EXISTS idx_features_name ON features(name);
CREATE INDEX IF NOT EXISTS idx_features_category ON features(category);
CREATE INDEX IF NOT EXISTS idx_features_category_name ON features(category, name);

-- 车型-配置关联表
CREATE TABLE IF NOT EXISTS trim_features (
    trim_id INTEGER NOT NULL,
    feature_id INTEGER NOT NULL,
    is_standard INTEGER DEFAULT 1,  -- 1=标配 0=选装
    PRIMARY KEY (trim_id, feature_id),
    FOREIGN KEY (trim_id) REFERENCES trims(id),
    FOREIGN KEY (feature_id) REFERENCES features(id)
);
CREATE INDEX IF NOT EXISTS idx_trim_features_trim_id ON trim_features(trim_id);
CREATE INDEX IF NOT EXISTS idx_trim_features_feature_id ON trim_features(feature_id);
CREATE INDEX IF NOT EXISTS idx_trim_features_feature_standard ON trim_features(feature_id, is_standard);

-- 优缺点表
CREATE TABLE IF NOT EXISTS pros_cons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_id INTEGER NOT NULL,
    type TEXT NOT NULL,       -- "pro" 或 "con"
    content TEXT NOT NULL,
    source TEXT,              -- 来源
    FOREIGN KEY (model_id) REFERENCES models(id)
);
CREATE INDEX IF NOT EXISTS idx_pros_cons_model_id ON pros_cons(model_id);
CREATE INDEX IF NOT EXISTS idx_pros_cons_type ON pros_cons(type);
CREATE INDEX IF NOT EXISTS idx_pros_cons_model_type ON pros_cons(model_id, type);

-- 评测文章表(供RAG使用)
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_id INTEGER,
    title TEXT,
    content TEXT NOT NULL,
    source TEXT,
    review_type TEXT,         -- 专业评测/车主口碑/对比评测
    created_at TEXT,
    FOREIGN KEY (model_id) REFERENCES models(id)
);
CREATE INDEX IF NOT EXISTS idx_reviews_model_id ON reviews(model_id);
CREATE INDEX IF NOT EXISTS idx_reviews_review_type ON reviews(review_type);
CREATE INDEX IF NOT EXISTS idx_reviews_model_type ON reviews(model_id, review_type);
-- 全文索引（供RAG检索使用）
CREATE VIRTUAL TABLE IF NOT EXISTS reviews_fts USING fts5(id, title, content, review_type, content='reviews');

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT UNIQUE,
    password_hash TEXT NOT NULL,
    phone TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    last_login TEXT
);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_last_login ON users(last_login);

-- 用户收藏表
CREATE TABLE IF NOT EXISTS favorites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    model_id INTEGER NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (model_id) REFERENCES models(id),
    UNIQUE(user_id, model_id)
);
CREATE INDEX IF NOT EXISTS idx_favorites_user_id ON favorites(user_id);
CREATE INDEX IF NOT EXISTS idx_favorites_model_id ON favorites(model_id);
CREATE INDEX IF NOT EXISTS idx_favorites_user_model ON favorites(user_id, model_id);
CREATE INDEX IF NOT EXISTS idx_favorites_created_at ON favorites(created_at);

-- 用户浏览历史表
CREATE TABLE IF NOT EXISTS browsing_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    model_id INTEGER NOT NULL,
    viewed_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (model_id) REFERENCES models(id)
);
CREATE INDEX IF NOT EXISTS idx_browsing_user_id ON browsing_history(user_id);
CREATE INDEX IF NOT EXISTS idx_browsing_model_id ON browsing_history(model_id);
CREATE INDEX IF NOT EXISTS idx_browsing_user_viewed ON browsing_history(user_id, viewed_at);
CREATE INDEX IF NOT EXISTS idx_browsing_viewed_at ON browsing_history(viewed_at);

-- 二手车价格表
CREATE TABLE IF NOT EXISTS used_car_prices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_id INTEGER,
    year INTEGER,             -- 年份
    mileage REAL,             -- 里程(万公里)
    price REAL,               -- 二手价(万元)
    source TEXT,              -- 数据来源
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (model_id) REFERENCES models(id)
);
CREATE INDEX IF NOT EXISTS idx_used_car_model_id ON used_car_prices(model_id);
CREATE INDEX IF NOT EXISTS idx_used_car_year ON used_car_prices(year);
CREATE INDEX IF NOT EXISTS idx_used_car_price ON used_car_prices(price);
CREATE INDEX IF NOT EXISTS idx_used_car_mileage ON used_car_prices(mileage);
-- 复合索引：优化价格查询
CREATE INDEX IF NOT EXISTS idx_used_car_model_year ON used_car_prices(model_id, year);
CREATE INDEX IF NOT EXISTS idx_used_car_model_price ON used_car_prices(model_id, price);
CREATE INDEX IF NOT EXISTS idx_used_car_year_price ON used_car_prices(year, price);
CREATE INDEX IF NOT EXISTS idx_used_car_model_year_price ON used_car_prices(model_id, year, price);
"""

CREATE_TABLES_MYSQL = """
-- 品牌表
CREATE TABLE IF NOT EXISTS brands (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    country VARCHAR(50),
    description TEXT,
    INDEX idx_brands_name (name),
    FULLTEXT INDEX ft_brands (name, country, description)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;

-- 车系表
CREATE TABLE IF NOT EXISTS models (
    id INT AUTO_INCREMENT PRIMARY KEY,
    brand_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50),           -- 轿车/SUV/MPV/新能源
    body_type VARCHAR(50),          -- 紧凑型/中型/中大型等
    year INT,
    description TEXT,
    image_url VARCHAR(500),          -- 车型图片URL
    FOREIGN KEY (brand_id) REFERENCES brands(id),
    INDEX idx_models_brand (brand_id),
    INDEX idx_models_category (category),
    INDEX idx_models_body_type (body_type),
    INDEX idx_models_brand_category (brand_id, category),
    INDEX idx_models_year_category (year, category),
    FULLTEXT INDEX ft_models (name, category, body_type, description)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;

-- 车型配置表(具体款)
CREATE TABLE IF NOT EXISTS trims (
    id INT AUTO_INCREMENT PRIMARY KEY,
    model_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    msrp DECIMAL(10,2),               -- 指导价(万元)
    engine VARCHAR(100),              -- 发动机型号
    displacement VARCHAR(20),        -- 排量 如 "1.5T", "2.0L"
    horsepower INT,                   -- 马力(ps)
    torque INT,                       -- 扭矩(N·m)
    transmission VARCHAR(50),         -- 变速箱 如 "7DCT", "CVT", "8AT"
    drive_type VARCHAR(20),           -- 驱动方式 前驱/后驱/四驱
    fuel_type VARCHAR(20),            -- 燃油类型 汽油/柴油/纯电/插混/增程
    length DECIMAL(10,2),             -- 长(mm)
    width DECIMAL(10,2),              -- 宽(mm)
    height DECIMAL(10,2),             -- 高(mm)
    wheelbase DECIMAL(10,2),          -- 轴距(mm)
    curb_weight DECIMAL(10,2),        -- 整备质量(kg)
    trunk_volume DECIMAL(10,2),       -- 后备箱容积(L)
    fuel_consumption DECIMAL(10,2),   -- 综合油耗(L/100km) 或 电耗(kWh/100km)
    electric_range DECIMAL(10,2),     -- 纯电续航(km)
    zero_to_hundred DECIMAL(10,2),    -- 0-100km/h加速(秒)
    top_speed INT,                    -- 最高车速(km/h)
    FOREIGN KEY (model_id) REFERENCES models(id),
    INDEX idx_trims_model (model_id),
    INDEX idx_trims_msrp (msrp),
    INDEX idx_trims_fuel_type (fuel_type),
    INDEX idx_trims_horsepower (horsepower),
    INDEX idx_trims_model_msrp (model_id, msrp),
    INDEX idx_trims_fuel_msrp (fuel_type, msrp),
    INDEX idx_trims_model_fuel (model_id, fuel_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;

-- 配置项表
CREATE TABLE IF NOT EXISTS features (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50),             -- 安全/舒适/科技/外观/内饰
    INDEX idx_features_name (name),
    INDEX idx_features_category (category),
    INDEX idx_features_category_name (category, name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;

-- 车型-配置关联表
CREATE TABLE IF NOT EXISTS trim_features (
    trim_id INT NOT NULL,
    feature_id INT NOT NULL,
    is_standard TINYINT DEFAULT 1,   -- 1=标配 0=选装
    PRIMARY KEY (trim_id, feature_id),
    FOREIGN KEY (trim_id) REFERENCES trims(id),
    FOREIGN KEY (feature_id) REFERENCES features(id),
    INDEX idx_trim_features_feature (feature_id),
    INDEX idx_trim_features_feature_standard (feature_id, is_standard)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=COMPACT;

-- 优缺点表
CREATE TABLE IF NOT EXISTS pros_cons (
    id INT AUTO_INCREMENT PRIMARY KEY,
    model_id INT NOT NULL,
    type VARCHAR(10) NOT NULL,        -- "pro" 或 "con"
    content TEXT NOT NULL,
    source VARCHAR(200),              -- 来源
    FOREIGN KEY (model_id) REFERENCES models(id),
    INDEX idx_proscons_model (model_id),
    INDEX idx_proscons_type (type),
    INDEX idx_proscons_model_type (model_id, type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;

-- 评测文章表(供RAG使用)
CREATE TABLE IF NOT EXISTS reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    model_id INT,
    title VARCHAR(200),
    content TEXT NOT NULL,
    source VARCHAR(200),
    review_type VARCHAR(50),          -- 专业评测/车主口碑/对比评测
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (model_id) REFERENCES models(id),
    INDEX idx_reviews_model (model_id),
    INDEX idx_reviews_review_type (review_type),
    INDEX idx_reviews_model_type (model_id, review_type),
    FULLTEXT INDEX ft_reviews (title, content)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    phone VARCHAR(50),                -- 加密存储
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_login DATETIME,
    INDEX idx_users_username (username),
    INDEX idx_users_email (email),
    INDEX idx_users_last_login (last_login)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;

-- 用户收藏表
CREATE TABLE IF NOT EXISTS favorites (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    model_id INT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (model_id) REFERENCES models(id),
    UNIQUE KEY uk_favorites_user_model (user_id, model_id),
    INDEX idx_favorites_model (model_id),
    INDEX idx_favorites_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=COMPACT;

-- 用户浏览历史表
CREATE TABLE IF NOT EXISTS browsing_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    model_id INT NOT NULL,
    viewed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (model_id) REFERENCES models(id),
    INDEX idx_history_model (model_id),
    INDEX idx_history_user_viewed (user_id, viewed_at),
    INDEX idx_history_viewed_at (viewed_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=COMPACT;

-- 二手车价格表
CREATE TABLE IF NOT EXISTS used_car_prices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    model_id INT,
    year INT,             -- 年份
    mileage DECIMAL(10,2),             -- 里程(万公里)
    price DECIMAL(10,2),               -- 二手价(万元)
    source VARCHAR(200),              -- 数据来源
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (model_id) REFERENCES models(id),
    INDEX idx_used_car_model (model_id),
    INDEX idx_used_car_year (year),
    INDEX idx_used_car_price (price),
    INDEX idx_used_car_mileage (mileage),
    INDEX idx_used_car_model_year (model_id, year),
    INDEX idx_used_car_model_price (model_id, price),
    INDEX idx_used_car_year_price (year, price),
    INDEX idx_used_car_model_year_price (model_id, year, price)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ROW_FORMAT=DYNAMIC;
"""


def init_db_sqlite(conn):
    """初始化SQLite数据库，创建所有表"""
    conn.executescript(CREATE_TABLES_SQLITE)
    conn.commit()


def init_db_mysql(conn):
    """初始化MySQL数据库，创建所有表"""
    cursor = conn.cursor()
    # 启用InnoDB全文索引支持
    cursor.execute("SET GLOBAL innodb_ft_min_token_size = 1;")
    for statement in CREATE_TABLES_MYSQL.split(';'):
        statement = statement.strip()
        if statement:
            cursor.execute(statement)
    conn.commit()


def optimize_indexes(conn, db_type):
    """优化索引 - 企业级索引维护"""
    if db_type == "mysql":
        cursor = conn.cursor()
        # 分析表以更新索引统计
        tables = ['brands', 'models', 'trims', 'features', 'trim_features', 
                  'pros_cons', 'reviews', 'users', 'favorites', 'browsing_history', 'used_car_prices']
        for table in tables:
            cursor.execute(f"ANALYZE TABLE {table};")
            cursor.execute(f"OPTIMIZE TABLE {table};")
        conn.commit()
    else:
        # SQLite: 重建索引
        conn.execute("REINDEX;")
        conn.commit()
