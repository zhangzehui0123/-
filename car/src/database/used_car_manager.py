"""二手车价格查询模块"""
import sqlite3
import datetime


def _get_db_path():
    """获取数据库路径"""
    from config import DATA_DIR
    return DATA_DIR / "car.db"


def _get_connection():
    """获取SQLite连接"""
    db_path = _get_db_path()
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def get_used_car_prices(model_id: int = None, model_name: str = None) -> list[dict]:
    """
    获取二手车价格
    """
    conn = _get_connection()
    try:
        sql = """
            SELECT ucp.*, m.name AS model_name, b.name AS brand_name
            FROM used_car_prices ucp
            JOIN models m ON ucp.model_id = m.id
            JOIN brands b ON m.brand_id = b.id
        """

        params = []

        if model_id:
            sql += " WHERE ucp.model_id = ?"
            params.append(model_id)
        elif model_name:
            sql += " WHERE m.name LIKE ?"
            params.append(f"%{model_name}%")

        sql += " ORDER BY ucp.year DESC, ucp.mileage ASC"

        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def estimate_used_car_price(model_id: int, year: int, mileage: float) -> dict:
    """
    估算二手车价格
    """
    conn = _get_connection()
    try:
        sql = "SELECT t.msrp FROM trims t WHERE t.model_id=? ORDER BY t.msrp LIMIT 1"
        result = conn.execute(sql, (model_id,)).fetchone()

        if not result:
            return {"error": "未找到车型信息"}

        new_car_price = result[0]
        if not new_car_price:
            return {"error": "未找到新车价格"}

        current_year = datetime.datetime.now().year
        age = current_year - year

        if age <= 0:
            factor = 0.95
        elif age == 1:
            factor = 0.82
        elif age == 2:
            factor = 0.70
        elif age == 3:
            factor = 0.60
        elif age == 4:
            factor = 0.55
        elif age == 5:
            factor = 0.50
        elif age == 6:
            factor = 0.45
        elif age == 7:
            factor = 0.40
        elif age == 8:
            factor = 0.35
        else:
            factor = max(0.25, 0.40 - (age - 8) * 0.02)

        normal_mileage = age * 1.5
        if mileage > normal_mileage:
            excess = mileage - normal_mileage
            factor *= (1 - excess * 0.015)

        condition_factor = 0.95
        estimated_price = new_car_price * factor * condition_factor

        return {
            "model_id": model_id,
            "year": year,
            "mileage": mileage,
            "new_car_price": round(new_car_price, 2),
            "age": age,
            "depreciation_factor": round(factor, 4),
            "estimated_price": round(estimated_price, 2),
            "price_range_low": round(estimated_price * 0.9, 2),
            "price_range_high": round(estimated_price * 1.1, 2),
        }
    finally:
        conn.close()


def add_used_car_price(model_id: int, year: int, mileage: float, price: float, source: str = "scraped") -> bool:
    """添加二手车价格记录"""
    try:
        conn = _get_connection()
        try:
            conn.execute(
                "INSERT INTO used_car_prices (model_id, year, mileage, price, source) VALUES (?, ?, ?, ?, ?)",
                (model_id, year, mileage, price, source)
            )
            conn.commit()
            return True
        finally:
            conn.close()
    except Exception as e:
        print(f"添加二手车价格失败: {e}")
        return False


def get_used_car_statistics(model_id: int) -> dict:
    """获取车型二手车市场统计"""
    conn = _get_connection()
    try:
        sql = """
            SELECT COUNT(*) as count,
                   AVG(price) as avg_price,
                   MIN(price) as min_price,
                   MAX(price) as max_price,
                   AVG(mileage) as avg_mileage
            FROM used_car_prices
            WHERE model_id = ?
        """

        result = conn.execute(sql, (model_id,)).fetchone()
        stats = {
            "count": result[0],
            "avg_price": result[1],
            "min_price": result[2],
            "max_price": result[3],
            "avg_mileage": result[4],
        }

        return stats
    finally:
        conn.close()


def search_used_cars(keyword: str = None, min_price: float = None, max_price: float = None,
                     min_year: int = None, max_year: int = None) -> list[dict]:
    """搜索二手车"""
    conn = _get_connection()
    try:
        sql = """
            SELECT ucp.*, m.name AS model_name, b.name AS brand_name, t.msrp as new_price
            FROM used_car_prices ucp
            JOIN models m ON ucp.model_id = m.id
            JOIN brands b ON m.brand_id = b.id
            LEFT JOIN trims t ON ucp.model_id = t.model_id
        """

        conditions = []
        params = []

        if keyword:
            conditions.append("(m.name LIKE ? OR b.name LIKE ?)")
            params.append(f"%{keyword}%")
            params.append(f"%{keyword}%")

        if min_price:
            conditions.append("ucp.price >= ?")
            params.append(min_price)

        if max_price:
            conditions.append("ucp.price <= ?")
            params.append(max_price)

        if min_year:
            conditions.append("ucp.year >= ?")
            params.append(min_year)

        if max_year:
            conditions.append("ucp.year <= ?")
            params.append(max_year)

        if conditions:
            sql += " WHERE " + " AND ".join(conditions)

        sql += " ORDER BY ucp.price ASC"

        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()