"""数据清洗与标准化"""
import re
import json
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import PROCESSED_DIR


def clean_price(price_str: str) -> float:
    """清洗价格字段，返回万元数值"""
    if not price_str:
        return 0.0
    # 移除中文字符
    cleaned = re.sub(r"[万块钱元]", "", str(price_str))
    nums = re.findall(r"[\d.]+", cleaned)
    return float(nums[0]) if nums else 0.0


def clean_number(value) -> float:
    """清洗数值字段"""
    if value is None or value == "" or value == "暂无":
        return 0.0
    nums = re.findall(r"[\d.]+", str(value))
    return float(nums[0]) if nums else 0.0


def clean_text(text: str) -> str:
    """清洗文本字段"""
    if not text:
        return ""
    # 去除多余空白
    text = re.sub(r"\s+", " ", text).strip()
    # 全角转半角数字
    text = text.translate(str.maketrans("０１２３４５６７８９", "0123456789"))
    return text


def deduplicate(cars: list[dict]) -> list[dict]:
    """按品牌+车型名去重"""
    seen = set()
    unique = []
    for car in cars:
        key = (car.get("brand", ""), car.get("model", ""), car.get("trim", ""))
        if key not in seen:
            seen.add(key)
            unique.append(car)
    return unique


def clean_car_data(raw_cars: list[dict]) -> list[dict]:
    """清洗车辆数据"""
    cleaned = []
    for car in raw_cars:
        c = {
            "brand": clean_text(car.get("brand", "")),
            "model": clean_text(car.get("model", "")),
            "trim": clean_text(car.get("trim", "")),
            "year": int(clean_number(car.get("year", 2024))),
            "category": clean_text(car.get("category", "")),
            "body_type": clean_text(car.get("body_type", "")),
            "msrp": clean_price(str(car.get("msrp", 0))),
            "engine": clean_text(car.get("engine", "")),
            "horsepower": int(clean_number(car.get("horsepower", 0))),
            "torque": int(clean_number(car.get("torque", 0))),
            "transmission": clean_text(car.get("transmission", "")),
            "fuel_type": clean_text(car.get("fuel_type", "汽油")),
            "fuel_consumption": clean_number(car.get("fuel_consumption", 0)),
            "length": clean_number(car.get("length", 0)),
            "width": clean_number(car.get("width", 0)),
            "height": clean_number(car.get("height", 0)),
            "wheelbase": clean_number(car.get("wheelbase", 0)),
        }
        if c["brand"] and c["model"]:
            cleaned.append(c)
    return deduplicate(cleaned)


def clean_review_data(raw_reviews: list[dict]) -> list[dict]:
    """清洗评测数据"""
    cleaned = []
    for r in raw_reviews:
        c = {
            "car_name": clean_text(r.get("car_name", "")),
            "title": clean_text(r.get("title", "")),
            "content": clean_text(r.get("content", "")),
            "source": clean_text(r.get("source", "")),
            "review_type": clean_text(r.get("review_type", "")),
        }
        if c["car_name"] and c["content"]:
            cleaned.append(c)
    return cleaned
