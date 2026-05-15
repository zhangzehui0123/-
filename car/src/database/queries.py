"""预置查询函数 - SQLite版本"""
import sqlite3
from pathlib import Path
from config import DB_PATH


def _get_connection():
    """获取SQLite连接"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def _execute_query(sql, params=None, fetch_all=True):
    """执行查询并返回结果"""
    conn = _get_connection()
    try:
        if fetch_all:
            rows = conn.execute(sql, params or []).fetchall()
            return [dict(r) for r in rows]
        else:
            row = conn.execute(sql, params or []).fetchone()
            return dict(row) if row else None
    finally:
        conn.close()


def search_by_budget(min_price: float, max_price: float, body_type: str = None) -> list[dict]:
    """按预算范围搜索车辆"""
    sql = """
        SELECT m.name AS model_name, m.category, m.body_type, m.image_url,
               b.name AS brand_name, t.name AS trim_name,
               t.msrp, t.engine, t.displacement, t.horsepower, t.torque,
               t.transmission, t.drive_type, t.fuel_type,
               t.fuel_consumption, t.electric_range, t.zero_to_hundred,
               t.length, t.width, t.height, t.wheelbase
        FROM trims t
        JOIN models m ON t.model_id = m.id
        JOIN brands b ON m.brand_id = b.id
        WHERE t.msrp >= ? AND t.msrp <= ?
    """
    params = [min_price, max_price]
    if body_type:
        like_pattern = f"%{body_type}%"
        sql += " AND (m.category LIKE ? OR m.body_type LIKE ?)"
        params.extend([like_pattern, like_pattern])
    sql += " ORDER BY t.msrp ASC"
    return _execute_query(sql, params)


def get_model_details(model_name: str) -> dict:
    """获取某款车的详细信息"""
    like_pattern = f"%{model_name}%"
    sql = """
        SELECT m.*, b.name AS brand_name FROM models m JOIN brands b ON m.brand_id=b.id WHERE m.name LIKE ?
    """
    model = _execute_query(sql, [like_pattern], fetch_all=False)

    if not model:
        return {"error": f"未找到车型: {model_name}"}

    model_id = model["id"]

    trim_sql = "SELECT * FROM trims WHERE model_id=? ORDER BY msrp"
    trims = _execute_query(trim_sql, [model_id])

    pros_sql = "SELECT content FROM pros_cons WHERE model_id=? AND type='pro'"
    pros = _execute_query(pros_sql, [model_id])

    cons_sql = "SELECT content FROM pros_cons WHERE model_id=? AND type='con'"
    cons = _execute_query(cons_sql, [model_id])

    features_sql = """
        SELECT f.name, f.category, tf.is_standard
        FROM trim_features tf JOIN features f ON tf.feature_id=f.id
        WHERE tf.trim_id IN (SELECT id FROM trims WHERE model_id=?)
    """
    features = _execute_query(features_sql, [model_id])

    return {
        "brand": model["brand_name"],
        "model": model["name"],
        "category": model["category"],
        "body_type": model["body_type"],
        "year": model["year"],
        "description": model["description"],
        "image_url": model["image_url"],
        "trims": trims,
        "pros": [r["content"] for r in pros],
        "cons": [r["content"] for r in cons],
        "features": features,
    }


def compare_models(model_names: list[str]) -> list[dict]:
    """对比多款车型"""
    results = []
    for name in model_names:
        detail = get_model_details(name)
        if "error" not in detail:
            results.append(detail)
    return results


def compare_models_detailed(model_ids: list[int]) -> list[dict]:
    """对比多款车型（详细参数对比）"""
    results = []
    for model_id in model_ids:
        sql = """
            SELECT m.name AS model_name, m.category, m.body_type, m.year,
                   b.name AS brand_name
            FROM models m
            JOIN brands b ON m.brand_id = b.id
            WHERE m.id = ?
        """
        model_info = _execute_query(sql, [model_id], fetch_all=False)

        if not model_info:
            continue

        trim_sql = """
            SELECT * FROM trims WHERE model_id = ? ORDER BY msrp LIMIT 1
        """
        trim = _execute_query(trim_sql, [model_id], fetch_all=False)

        pros_sql = """
            SELECT content FROM pros_cons WHERE model_id = ? AND type = 'pro'
        """
        pros = _execute_query(pros_sql, [model_id])

        cons_sql = """
            SELECT content FROM pros_cons WHERE model_id = ? AND type = 'con'
        """
        cons = _execute_query(cons_sql, [model_id])

        result = {
            "model_id": model_id,
            "brand_name": model_info["brand_name"],
            "model_name": model_info["model_name"],
            "category": model_info["category"],
            "body_type": model_info["body_type"],
            "year": model_info["year"],
        }

        if trim:
            result.update({
                "msrp": trim.get("msrp"),
                "engine": trim.get("engine"),
                "displacement": trim.get("displacement"),
                "horsepower": trim.get("horsepower"),
                "torque": trim.get("torque"),
                "transmission": trim.get("transmission"),
                "drive_type": trim.get("drive_type"),
                "fuel_type": trim.get("fuel_type"),
                "fuel_consumption": trim.get("fuel_consumption"),
                "electric_range": trim.get("electric_range"),
                "zero_to_hundred": trim.get("zero_to_hundred"),
                "length": trim.get("length"),
                "width": trim.get("width"),
                "height": trim.get("height"),
                "wheelbase": trim.get("wheelbase"),
                "curb_weight": trim.get("curb_weight"),
                "trunk_volume": trim.get("trunk_volume"),
                "top_speed": trim.get("top_speed"),
            })

        result.update({
            "pros": [r["content"] for r in pros][:3],
            "cons": [r["content"] for r in cons][:3],
        })

        results.append(result)

    return results


def filter_and_sort_models(
    brand_ids: list[int] = None,
    categories: list[str] = None,
    body_types: list[str] = None,
    fuel_types: list[str] = None,
    min_price: float = None,
    max_price: float = None,
    min_horsepower: int = None,
    max_fuel_consumption: float = None,
    min_electric_range: float = None,
    sort_by: str = "msrp",
    sort_order: str = "asc",
    limit: int = 20
) -> list[dict]:
    """筛选和排序车型"""
    sql = """
        SELECT DISTINCT m.id, m.name AS model_name, m.category, m.body_type, m.year,
               b.name AS brand_name, b.id AS brand_id,
               MIN(t.msrp) AS min_msrp, MAX(t.msrp) AS max_msrp,
               AVG(t.horsepower) AS avg_horsepower,
               AVG(t.fuel_consumption) AS avg_fuel_consumption,
               MAX(t.electric_range) AS max_electric_range
        FROM models m
        JOIN brands b ON m.brand_id = b.id
        LEFT JOIN trims t ON m.id = t.model_id
        WHERE 1=1
    """
    params = []

    if brand_ids and len(brand_ids) > 0:
        placeholders = ",".join(["?"] * len(brand_ids))
        sql += f" AND m.brand_id IN ({placeholders})"
        params.extend(brand_ids)

    if categories and len(categories) > 0:
        placeholders = ",".join(["?"] * len(categories))
        sql += f" AND m.category IN ({placeholders})"
        params.extend(categories)

    if body_types and len(body_types) > 0:
        placeholders = ",".join(["?"] * len(body_types))
        sql += f" AND m.body_type IN ({placeholders})"
        params.extend(body_types)

    if fuel_types and len(fuel_types) > 0:
        placeholders = ",".join(["?"] * len(fuel_types))
        sql += f" AND t.fuel_type IN ({placeholders})"
        params.extend(fuel_types)

    if min_price is not None:
        sql += " AND t.msrp >= ?"
        params.append(min_price)

    if max_price is not None:
        sql += " AND t.msrp <= ?"
        params.append(max_price)

    if min_horsepower is not None:
        sql += " AND t.horsepower >= ?"
        params.append(min_horsepower)

    if max_fuel_consumption is not None:
        sql += " AND (t.fuel_consumption <= ? OR t.fuel_consumption IS NULL)"
        params.append(max_fuel_consumption)

    if min_electric_range is not None:
        sql += " AND t.electric_range >= ?"
        params.append(min_electric_range)

    valid_sort_fields = ["msrp", "horsepower", "fuel_consumption", "electric_range", "year"]
    if sort_by not in valid_sort_fields:
        sort_by = "msrp"

    sort_order = "ASC" if sort_order.lower() == "asc" else "DESC"

    sql += f" GROUP BY m.id ORDER BY {sort_by} {sort_order}"
    sql += " LIMIT ?"
    params.append(limit)

    return _execute_query(sql, params)


def get_used_car_prices_with_filters(
    model_id: int = None,
    min_year: int = None,
    max_year: int = None,
    min_mileage: float = None,
    max_mileage: float = None,
    min_price: float = None,
    max_price: float = None,
    sort_by: str = "price",
    sort_order: str = "asc",
    limit: int = 50
) -> list[dict]:
    """筛选和排序二手车价格"""
    sql = """
        SELECT ucp.*, m.name AS model_name, b.name AS brand_name
        FROM used_car_prices ucp
        LEFT JOIN models m ON ucp.model_id = m.id
        LEFT JOIN brands b ON m.brand_id = b.id
        WHERE 1=1
    """
    params = []

    if model_id is not None:
        sql += " AND ucp.model_id = ?"
        params.append(model_id)

    if min_year is not None:
        sql += " AND ucp.year >= ?"
        params.append(min_year)

    if max_year is not None:
        sql += " AND ucp.year <= ?"
        params.append(max_year)

    if min_mileage is not None:
        sql += " AND ucp.mileage >= ?"
        params.append(min_mileage)

    if max_mileage is not None:
        sql += " AND ucp.mileage <= ?"
        params.append(max_mileage)

    if min_price is not None:
        sql += " AND ucp.price >= ?"
        params.append(min_price)

    if max_price is not None:
        sql += " AND ucp.price <= ?"
        params.append(max_price)

    valid_sort_fields = ["price", "year", "mileage"]
    if sort_by not in valid_sort_fields:
        sort_by = "price"

    sort_order = "ASC" if sort_order.lower() == "asc" else "DESC"

    sql += f" ORDER BY ucp.{sort_by} {sort_order}"
    sql += " LIMIT ?"
    params.append(limit)

    return _execute_query(sql, params)


def get_statistics() -> dict:
    """获取数据库统计信息"""
    stats = {}

    stats["users"] = _execute_query("SELECT COUNT(*) AS count FROM users", fetch_all=False)["count"]
    stats["brands"] = _execute_query("SELECT COUNT(*) AS count FROM brands", fetch_all=False)["count"]
    stats["models"] = _execute_query("SELECT COUNT(*) AS count FROM models", fetch_all=False)["count"]
    stats["trims"] = _execute_query("SELECT COUNT(*) AS count FROM trims", fetch_all=False)["count"]
    stats["used_car_prices"] = _execute_query("SELECT COUNT(*) AS count FROM used_car_prices", fetch_all=False)["count"]
    stats["reviews"] = _execute_query("SELECT COUNT(*) AS count FROM reviews", fetch_all=False)["count"]
    stats["favorites"] = _execute_query("SELECT COUNT(*) AS count FROM favorites", fetch_all=False)["count"]
    stats["browsing_history"] = _execute_query("SELECT COUNT(*) AS count FROM browsing_history", fetch_all=False)["count"]

    return stats


def get_reviews_for_model(model_name: str, limit: int = 5) -> list[dict]:
    """获取某款车的评测文章"""
    like_pattern = f"%{model_name}%"
    sql = """
        SELECT r.title, r.content, r.source, r.review_type
        FROM reviews r JOIN models m ON r.model_id=m.id
        WHERE m.name LIKE ?
        ORDER BY r.created_at DESC LIMIT ?
    """
    return _execute_query(sql, [like_pattern, limit])


def search_by_specs(criteria: dict) -> list[dict]:
    """按技术规格搜索"""
    sql = """
        SELECT m.name AS model_name, b.name AS brand_name, t.*
        FROM trims t
        JOIN models m ON t.model_id = m.id
        JOIN brands b ON m.brand_id = b.id
        WHERE 1=1
    """
    params = []
    if "horsepower_min" in criteria:
        sql += " AND t.horsepower >= ?"
        params.append(criteria["horsepower_min"])
    if "fuel_consumption_max" in criteria:
        sql += " AND t.fuel_consumption <= ? AND t.fuel_consumption > 0"
        params.append(criteria["fuel_consumption_max"])
    if "body_type" in criteria:
        like_pattern = f"%{criteria['body_type']}%"
        sql += " AND (m.category LIKE ? OR m.body_type LIKE ?)"
        params.extend([like_pattern, like_pattern])
    if "fuel_type" in criteria:
        sql += " AND t.fuel_type = ?"
        params.append(criteria["fuel_type"])
    sql += " ORDER BY t.msrp"
    return _execute_query(sql, params)


def get_all_brands() -> list[dict]:
    """获取所有品牌"""
    return _execute_query("SELECT * FROM brands ORDER BY name")


def get_models_by_brand(brand_name: str) -> list[dict]:
    """获取某品牌下所有车系"""
    like_pattern = f"%{brand_name}%"
    sql = """
        SELECT m.name, m.category, m.body_type, m.year, b.name AS brand_name
        FROM models m JOIN brands b ON m.brand_id=b.id
        WHERE b.name LIKE ?
    """
    return _execute_query(sql, [like_pattern])


def search_models(keyword: str) -> list[dict]:
    """搜索车型"""
    like_pattern = f"%{keyword}%"
    sql = """
        SELECT m.id, m.name AS model_name, m.category, m.body_type, m.year, m.image_url,
               b.name AS brand_name, t.msrp
        FROM models m
        JOIN brands b ON m.brand_id = b.id
        LEFT JOIN trims t ON m.id = t.model_id
        WHERE m.name LIKE ? OR b.name LIKE ?
        GROUP BY m.id
        ORDER BY t.msrp
    """
    return _execute_query(sql, [like_pattern, like_pattern])


def get_model_by_id(model_id: int) -> dict:
    """根据ID获取车型详情"""
    sql = """
        SELECT m.*, b.name AS brand_name
        FROM models m
        JOIN brands b ON m.brand_id = b.id
        WHERE m.id = ?
    """
    return _execute_query(sql, [model_id], fetch_all=False)


def get_model_trims(model_id: int) -> list[dict]:
    """获取车型的所有配置"""
    sql = "SELECT * FROM trims WHERE model_id=? ORDER BY msrp"
    return _execute_query(sql, [model_id])