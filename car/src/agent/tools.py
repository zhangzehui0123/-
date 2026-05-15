"""Agent工具定义 - LangChain Tool"""
import json
import re
from langchain_core.tools import tool

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from src.database import queries as db_queries
from src.rag.retriever import CarRetriever


def _analyze_scenario_factors(scenario: str) -> dict:
    """从用户场景描述中提取关键因素"""
    factors = {
        "commute_distance": None,
        "has_charging": None,
        "family_size": None,
        "usage_frequency": None,
        "needs_space": None,
        "needs_safety": None,
        "prefers_economy": None,
        "prefers_comfort": None,
        "prefers_performance": None,
        "raw_scenario": scenario,
    }

    commute_patterns = [
        (r'通勤.*?(\d+)\s*公里', 'commute_distance'),
        (r'每天.*?跑.*?(\d+)\s*公里', 'commute_distance'),
        (r'(\d+)\s*公里.*?通勤', 'commute_distance'),
    ]
    for pattern, key in commute_patterns:
        m = re.search(pattern, scenario)
        if m:
            factors[key] = int(m.group(1))
            break

    if re.search(r'充电|充电桩|能充电|家充|装充电', scenario):
        factors["has_charging"] = True
    if re.search(r'不能充电|无法充电|没充电|无充电', scenario):
        factors["has_charging"] = False

    family_patterns = [
        (r'两个小孩|俩孩子|二胎|俩娃', 4),
        (r'一个小孩|一个孩子|一胎|一娃', 3),
        (r'三口之家|一家三口', 3),
        (r'四口之家|一家四口', 4),
        (r'五口之家|一家五口', 5),
        (r'(\d+)\s*个小孩', None),
        (r'(\d+)\s*个孩子', None),
        (r'(\d+)\s*口人', None),
        (r'(\d+)\s*口之家', None),
    ]
    for item in family_patterns:
        if len(item) == 2:
            pattern, val = item
            if val is None:
                m = re.search(pattern, scenario)
                if m:
                    factors["family_size"] = int(m.group(1))
                    break
            else:
                if re.search(pattern, scenario):
                    factors["family_size"] = val
                    break

    if re.search(r'网约车|出租|运营|跑单', scenario):
        factors["usage_frequency"] = "high"
    elif re.search(r'偶尔|周末|节假日|不常|低频', scenario):
        factors["usage_frequency"] = "low"
    elif re.search(r'每天.*?公里|经常|高频', scenario):
        factors["usage_frequency"] = "high"
    else:
        factors["usage_frequency"] = "medium"

    if re.search(r'空间|宽敞|装载|后备箱|郊游|自驾|露营', scenario):
        factors["needs_space"] = True
    if re.search(r'安全|小孩|孩子|家人|座椅|碰撞', scenario):
        factors["needs_safety"] = True
    if re.search(r'省油|经济|省钱|便宜|油耗|电耗|划算', scenario):
        factors["prefers_economy"] = True
    if re.search(r'舒适|舒服|安静|豪华|享受', scenario):
        factors["prefers_comfort"] = True
    if re.search(r'动力|加速|性能|运动|操控|驾驶|快', scenario):
        factors["prefers_performance"] = True

    return factors


def _derive_recommendation_criteria(factors: dict) -> list[dict]:
    """根据场景因素推导不同价位的推荐条件"""
    criteria_list = []

    commute = factors.get("commute_distance")
    has_charging = factors.get("has_charging")
    family = factors.get("family_size")
    freq = factors.get("usage_frequency", "medium")
    needs_space = factors.get("needs_space", False)
    needs_safety = factors.get("needs_safety", False)
    economy = factors.get("prefers_economy", False)
    comfort = factors.get("prefers_comfort", False)
    performance = factors.get("prefers_performance", False)

    price_tiers = [
        ("经济实惠", 5, 15),
        ("主流价位", 15, 25),
        ("中高端", 25, 40),
        ("豪华", 40, 60),
    ]

    for tier_name, min_p, max_p in price_tiers:
        crit = {"min_price": min_p, "max_price": max_p, "tier": tier_name}

        if commute and commute <= 50 and has_charging:
            crit["fuel_type"] = "纯电"
            crit["reason_suffix"] = f"通勤{commute}公里且有充电条件，纯电最经济"
        elif commute and commute <= 50 and not has_charging:
            crit["fuel_type"] = None
            crit["reason_suffix"] = f"通勤{commute}公里但无充电条件，推荐混动或燃油"
        elif commute and commute > 50:
            if has_charging:
                crit["fuel_type"] = None
                crit["reason_suffix"] = f"通勤{commute}公里距离较长，推荐混动或长续航纯电"
            else:
                crit["fuel_type"] = None
                crit["reason_suffix"] = f"通勤{commute}公里且无充电，推荐燃油或混动"

        if family and family >= 4:
            crit["body_type"] = "SUV"
            crit["needs_7seat"] = True
            crit["reason_suffix"] = crit.get("reason_suffix", "") + f"，{family}人家庭需要大空间"
        elif needs_space:
            crit["body_type"] = "SUV"
            crit["reason_suffix"] = crit.get("reason_suffix", "") + "，需要大空间"

        if freq == "high" or economy:
            crit["fuel_consumption_max"] = 7.0
            crit["reason_suffix"] = crit.get("reason_suffix", "") + "，高频使用需关注经济性"

        if needs_safety:
            crit["reason_suffix"] = crit.get("reason_suffix", "") + "，家庭用车需关注安全性"

        if performance:
            crit["horsepower_min"] = 200
            crit["reason_suffix"] = crit.get("reason_suffix", "") + "，注重驾驶性能"

        criteria_list.append(crit)

    return criteria_list


def _format_scenario_recommendation(scenario: str, factors: dict, results: list[dict]) -> str:
    """格式化场景分析推荐结果"""
    lines = [f"=== 用车场景分析推荐 ===\n"]
    lines.append(f"您的场景: {scenario}\n")

    factor_summary = []
    if factors.get("commute_distance"):
        factor_summary.append(f"通勤距离: {factors['commute_distance']}公里/天")
    if factors.get("has_charging") is not None:
        factor_summary.append(f"充电条件: {'有' if factors['has_charging'] else '无'}")
    if factors.get("family_size"):
        factor_summary.append(f"家庭人数: {factors['family_size']}人")
    if factors.get("usage_frequency"):
        freq_map = {"high": "高频", "medium": "中频", "low": "低频"}
        factor_summary.append(f"使用频率: {freq_map.get(factors['usage_frequency'], '中频')}")
    if factors.get("needs_space"):
        factor_summary.append("空间需求: 大空间")
    if factors.get("needs_safety"):
        factor_summary.append("安全需求: 高")
    if factors.get("prefers_economy"):
        factor_summary.append("偏好: 经济性")
    if factors.get("prefers_comfort"):
        factor_summary.append("偏好: 舒适性")
    if factors.get("prefers_performance"):
        factor_summary.append("偏好: 性能")

    if factor_summary:
        lines.append("场景分析: " + " | ".join(factor_summary) + "\n")

    lines.append("--- 不同价位推荐 ---\n")

    for tier_result in results:
        tier_name = tier_result["tier"]
        cars = tier_result.get("cars", [])
        reason = tier_result.get("reason", "")

        seen_models = set()
        unique_cars = []
        for car in cars:
            key = f"{car['brand_name']}_{car['model_name']}"
            if key not in seen_models:
                seen_models.add(key)
                unique_cars.append(car)

        lines.append(f"【{tier_name}价位】")
        if reason:
            lines.append(f"  推荐理由: {reason}")

        if unique_cars:
            for i, car in enumerate(unique_cars[:3], 1):
                img = car.get('image_url', '')
                img_tag = f"\n     [图片: {img}]" if img else ""
                lines.append(
                    f"  {i}. {car['brand_name']} {car['model_name']}\n"
                    f"     价格: {car['msrp']}万 | 类型: {car.get('category', '')}\n"
                    f"     动力: {car.get('horsepower', '')}马力 | 油耗: {car.get('fuel_consumption', '')}L/100km"
                    f"{img_tag}"
                )
        else:
            lines.append("  该价位暂无匹配车型")
        lines.append("")

    return "\n".join(lines)


@tool
def analyze_usage_scenario(scenario: str) -> str:
    """根据用户的实际生活场景描述，分析需求并推荐不同价位的合适车型。

    用户描述自己的生活场景（如通勤距离、充电条件、家庭人数、使用频率等），
    本工具会分析场景因素，并在不同价位段推荐最合适的车型。

    Args:
        scenario: 用户的生活场景描述，如"我每天通勤30公里，家里能装充电桩，周末偶尔带家人郊游"
    """
    factors = _analyze_scenario_factors(scenario)
    criteria_list = _derive_recommendation_criteria(factors)

    results = []
    for crit in criteria_list:
        search_params = {}
        if crit.get("body_type"):
            search_params["body_type"] = crit["body_type"]
        if crit.get("fuel_type"):
            search_params["fuel_type"] = crit["fuel_type"]
        if crit.get("fuel_consumption_max"):
            search_params["fuel_consumption_max"] = crit["fuel_consumption_max"]
        if crit.get("horsepower_min"):
            search_params["horsepower_min"] = crit["horsepower_min"]

        cars = db_queries.search_by_specs(search_params)
        tier_cars = [c for c in cars if crit["min_price"] <= c.get("msrp", 0) <= crit["max_price"]]

        results.append({
            "tier": crit["tier"],
            "cars": tier_cars[:3],
            "reason": crit.get("reason_suffix", ""),
        })

    return _format_scenario_recommendation(scenario, factors, results)


@tool
def search_cars_by_budget(min_price: float, max_price: float, body_type: str = "") -> str:
    """根据预算范围搜索汽车。返回匹配的车型列表，包含品牌、车名、价格、动力等信息。

    Args:
        min_price: 最低价格(万元)
        max_price: 最高价格(万元)
        body_type: 车身类型，可选值: 轿车/SUV/MPV/新能源，留空则不限
    """
    results = db_queries.search_by_budget(min_price, max_price, body_type or None)
    if not results:
        return f"未找到 {min_price}-{max_price}万 价位的{body_type or ''}车型。"

    output = [f"在 {min_price}-{max_price}万 价位找到 {len(results)} 款车型：\n"]
    for i, r in enumerate(results[:10], 1):
        img = r.get('image_url', '')
        img_tag = f"\n   [图片: {img}]" if img else ""
        output.append(
            f"{i}. {r['brand_name']} {r['model_name']} {r['trim_name']}\n"
            f"   价格: {r['msrp']}万 | 类型: {r.get('category', '')}\n"
            f"   动力: {r.get('displacement', '')} {r.get('horsepower', '')}马力 | "
            f"变速箱: {r.get('transmission', '')} | 驱动: {r.get('drive_type', '')}\n"
            f"   油耗: {r.get('fuel_consumption', '')}L/100km | "
            f"尺寸: {r.get('length', '')}x{r.get('width', '')}x{r.get('height', '')}mm"
            f"{img_tag}"
        )
    return "\n".join(output)


@tool
def get_car_details(model_name: str) -> str:
    """获取某款汽车的详细信息，包括所有配置、优缺点等。

    Args:
        model_name: 车型名称，如"秦PLUS"、"Model 3"、"哈弗H6"
    """
    detail = db_queries.get_model_details(model_name)
    if "error" in detail:
        return detail["error"]

    img = detail.get('image_url', '')
    output = [
        f"【{detail['brand']} {detail['model']}】",
        f"类型: {detail.get('category', '')} | 年份: {detail.get('year', '')}",
        f"简介: {detail.get('description', '暂无')}",
        f"[图片: {img}]" if img else "",
        "\n--- 可选配置 ---",
    ]
    for t in detail.get("trims", []):
        output.append(
            f"  {t['name']}: {t['msrp']}万 | {t.get('engine', '')} {t.get('horsepower', '')}马力 | "
            f"{t.get('transmission', '')} | {t.get('fuel_type', '')}"
        )
    if detail.get("pros"):
        output.append("\n--- 优点 ---")
        for p in detail["pros"]:
            output.append(f"  + {p}")
    if detail.get("cons"):
        output.append("\n--- 缺点 ---")
        for c in detail["cons"]:
            output.append(f"  - {c}")
    return "\n".join(output)


@tool
def search_car_reviews(query: str, car_name: str = "") -> str:
    """搜索汽车评测文章和车主口碑，获取专业评测观点。

    Args:
        query: 搜索查询，如"油耗表现"、"空间大小"、"驾驶感受"
        car_name: 限定车型名称，留空则搜索所有车型
    """
    retriever = CarRetriever(top_k=3)
    results = retriever.retrieve_and_format(query, car_name or None)
    return results


@tool
def compare_cars(model_names: list[str]) -> str:
    """对比多款车型的参数、价格和配置差异。

    Args:
        model_names: 要对比的车型名称列表，如["秦PLUS", "Model 3", "哈弗H6"]
    """
    details = db_queries.compare_models(model_names)
    if not details:
        return "未找到指定车型的对比数据。"

    output = ["=== 车型对比 ===\n"]
    for d in details:
        trims = d.get("trims", [])
        price_range = f"{min(t['msrp'] for t in trims)}-{max(t['msrp'] for t in trims)}万" if trims else "暂无"
        best_trim = max(trims, key=lambda t: t.get("horsepower", 0)) if trims else {}
        img = d.get('image_url', '')
        img_line = f"  [图片: {img}]\n" if img else ""
        output.append(
            f"【{d['brand']} {d['model']}】\n"
            f"{img_line}"
            f"  价格: {price_range}\n"
            f"  最强动力: {best_trim.get('horsepower', '')}马力 / {best_trim.get('torque', '')}N·m\n"
            f"  变速箱: {best_trim.get('transmission', '')} | 驱动: {best_trim.get('drive_type', '')}\n"
            f"  油耗: {best_trim.get('fuel_consumption', '')}L/100km\n"
            f"  优点: {', '.join(d.get('pros', [])[:3])}\n"
            f"  缺点: {', '.join(d.get('cons', [])[:2])}\n"
        )
    return "\n".join(output)


@tool
def recommend_cars(requirements: str) -> str:
    """根据用户的自然语言需求，推荐最合适的3-5款汽车。

    Args:
        requirements: 用户需求描述，如"15-20万的家用SUV，省油，空间大"
    """
    # 这个工具作为综合入口，实际逻辑由Agent编排
    return f"已收到推荐需求: {requirements}\n请通过搜索和对比工具获取具体数据后生成推荐。"


@tool
def online_consultation(question: str) -> str:
    """
    在线咨询功能 - 用户可以用自然语言提问关于汽车的问题

    Args:
        question: 用户的问题（自然语言），如"什么是混动汽车？"、"新能源车需要保养吗？"
    
    Returns:
        专业的回答
    """
    from src.agent.chat_tool import OnlineConsultation
    
    consultant = OnlineConsultation()
    return consultant.get_response(question)


@tool
def car_advice(budget: str = "", usage: str = "", preferences: str = "") -> str:
    """
    获取个性化购车建议

    Args:
        budget: 预算范围，如"10-15万"
        usage: 使用场景，如"通勤"、"家庭"、"商务"、"越野"
        preferences: 个人偏好，如"省油"、"空间大"、"性能好"、"颜值高"

    Returns:
        个性化的购车建议
    """
    from src.agent.chat_tool import OnlineConsultation
    
    consultant = OnlineConsultation()
    
    question = "请给我一些购车建议。"
    if budget:
        question += f" 我的预算是{budget}。"
    if usage:
        question += f" 主要用于{usage}。"
    if preferences:
        question += f" 我希望车{preferences}。"
    
    return consultant.get_response(question)


@tool
def maintenance_advice(car_model: str, mileage: str = "") -> str:
    """
    获取汽车保养建议

    Args:
        car_model: 车型名称，如"比亚迪秦PLUS"
        mileage: 当前里程数，如"5000公里"、"2万公里"

    Returns:
        保养建议
    """
    from src.agent.chat_tool import OnlineConsultation
    
    consultant = OnlineConsultation()
    
    question = f"请给{car_model}车型的保养建议。"
    if mileage:
        question += f" 当前里程是{mileage}。"
    
    return consultant.get_response(question)


@tool
def insurance_advice(car_price: str = "", car_type: str = "") -> str:
    """
    获取车险建议

    Args:
        car_price: 车辆价格，如"20万"
        car_type: 车辆类型，如"轿车"、"SUV"、"新能源"

    Returns:
        车险购买建议
    """
    from src.agent.chat_tool import OnlineConsultation
    
    consultant = OnlineConsultation()
    
    question = "请给我一些车险购买建议。"
    if car_price:
        question += f" 我的车价值{car_price}。"
    if car_type:
        question += f" 车型是{car_type}。"
    
    return consultant.get_response(question)
