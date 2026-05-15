"""生成微调训练数据 - 从数据库自动生成汽车问答对"""
import json
import random
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import TRAIN_DATA_DIR, DB_PATH
from src.database.queries import search_by_budget, get_model_details, compare_models


# 问题模板
QUESTION_TEMPLATES = {
    "price_query": [
        "{brand} {model}多少钱？",
        "{brand} {model}的价格是多少？",
        "{brand} {model}售价如何？",
    ],
    "budget_recommend": [
        "{min_price}-{max_price}万预算买什么{body_type}好？",
        "{min_price}到{max_price}万有什么{body_type}推荐？",
        "我想买一辆{min_price}-{max_price}万的{body_type}，有什么推荐？",
    ],
    "detail_query": [
        "{brand} {model}怎么样？",
        "{brand} {model}值得买吗？",
        "介绍一下{brand} {model}",
        "{brand} {model}的优缺点是什么？",
    ],
    "comparison": [
        "{model_a}和{model_b}哪个好？",
        "{model_a}对比{model_b}怎么样？",
        "{model_a}跟{model_b}比有什么优缺点？",
    ],
    "spec_query": [
        "{brand} {model}的油耗是多少？",
        "{brand} {model}动力怎么样？",
        "{brand} {model}的空间大吗？",
        "{brand} {model}有什么配置？",
    ],
}


def generate_price_qa(car: dict) -> dict:
    """生成价格相关问答"""
    template = random.choice(QUESTION_TEMPLATES["price_query"])
    question = template.format(brand=car["brand"], model=car["model"])
    trims_info = []
    for t in car.get("trims", []):
        trim_name = t.get("name") or t.get("trim", "")
        trims_info.append(f"{trim_name}售价{t['msrp']}万元")
    answer = f"{car['brand']} {car['model']}的售价区间为：{'；'.join(trims_info)}。"
    return {"instruction": question, "output": answer}


def generate_budget_qa(min_p, max_p, body_type) -> dict:
    """生成预算推荐问答"""
    template = random.choice(QUESTION_TEMPLATES["budget_recommend"])
    question = template.format(min_price=min_p, max_price=max_p, body_type=body_type)
    cars = search_by_budget(min_p, max_p, body_type)
    if not cars:
        return None
    answer_parts = [f"{min_p}-{max_p}万价位的{body_type}推荐如下：\n"]
    for i, c in enumerate(cars[:5], 1):
        answer_parts.append(
            f"{i}. {c['brand_name']} {c['model_name']} {c['trim_name']}，"
            f"售价{c['msrp']}万元，{c.get('horsepower', '')}马力，"
            f"{c.get('transmission', '')}变速箱，"
            f"油耗{c.get('fuel_consumption', '')}L/100km。"
        )
    return {"instruction": question, "output": "\n".join(answer_parts)}


def generate_detail_qa(car: dict) -> dict:
    """生成详情问答"""
    template = random.choice(QUESTION_TEMPLATES["detail_query"])
    question = template.format(brand=car["brand"], model=car["model"])

    trims = car.get("trims", [])
    pros = car.get("pros", [])
    cons = car.get("cons", [])

    best_trim = trims[0] if trims else {}
    answer = f"{car['brand']} {car['model']}是一款{car.get('category', '')}。\n"
    answer += f"价格区间: {best_trim.get('msrp', '')}万元起\n"
    if best_trim:
        answer += f"动力方面搭载{best_trim.get('engine', '')}发动机，最大马力{best_trim.get('horsepower', '')}匹，"
        answer += f"匹配{best_trim.get('transmission', '')}变速箱。\n"
    if pros:
        answer += f"优点：{'、'.join(pros[:3])}。\n"
    if cons:
        answer += f"缺点：{'、'.join(cons[:2])}。\n"
    answer += "总体来说是一款性价比不错的车型。"
    return {"instruction": question, "output": answer}


def generate_comparison_qa(model_a: dict, model_b: dict) -> dict:
    """生成对比问答"""
    template = random.choice(QUESTION_TEMPLATES["comparison"])
    question = template.format(model_a=model_a["model"], model_b=model_b["model"])

    a_trims = model_a.get("trims", [])
    b_trims = model_b.get("trims", [])
    a_price = a_trims[0]["msrp"] if a_trims else 0
    b_price = b_trims[0]["msrp"] if b_trims else 0
    a_hp = a_trims[0].get("horsepower", 0) if a_trims else 0
    b_hp = b_trims[0].get("horsepower", 0) if b_trims else 0

    answer = f"{model_a['model']}与{model_b['model']}对比：\n"
    answer += f"价格：{model_a['model']}约{a_price}万，{model_b['model']}约{b_price}万。\n"
    answer += f"动力：{model_a['model']}最大{a_hp}马力，{model_b['model']}最大{b_hp}马力。\n"
    if model_a.get("pros"):
        answer += f"{model_a['model']}的优势：{'、'.join(model_a['pros'][:2])}。\n"
    if model_b.get("pros"):
        answer += f"{model_b['model']}的优势：{'、'.join(model_b['pros'][:2])}。\n"
    answer += f"建议根据个人需求和预算选择。"
    return {"instruction": question, "output": answer}


def generate_all_training_data(num_samples: int = 500) -> list[dict]:
    """生成所有训练数据"""
    training_data = []

    # 获取所有车型
    from config import SAMPLE_DATA_DIR
    sample_file = SAMPLE_DATA_DIR / "cars.json"
    if sample_file.exists():
        with open(sample_file, "r", encoding="utf-8-sig") as f:
            all_cars = json.load(f)

        # 按车型分组
        model_map = {}
        for c in all_cars:
            key = (c["brand"], c["model"])
            if key not in model_map:
                model_map[key] = {
                    "brand": c["brand"], "model": c["model"],
                    "category": c.get("category", ""),
                    "trims": [], "pros": c.get("pros", []), "cons": c.get("cons", []),
                }
            model_map[key]["trims"].append(c)

        models = list(model_map.values())

        # 生成价格问答
        for m in models:
            qa = generate_price_qa(m)
            training_data.append(qa)

        # 生成详情问答
        for m in models:
            qa = generate_detail_qa(m)
            training_data.append(qa)

        # 生成预算推荐问答
        budget_ranges = [
            (5, 10, "轿车"), (5, 10, "SUV"), (10, 15, "轿车"), (10, 15, "SUV"),
            (15, 20, "轿车"), (15, 20, "SUV"), (20, 30, "轿车"), (20, 30, "SUV"),
            (30, 50, "轿车"), (30, 50, "SUV"),
        ]
        for min_p, max_p, bt in budget_ranges:
            for _ in range(3):
                qa = generate_budget_qa(min_p, max_p, bt)
                if qa:
                    training_data.append(qa)

        # 生成对比问答
        model_list = list(models)
        for _ in range(min(50, len(model_list) * 2)):
            a, b = random.sample(model_list, 2)
            qa = generate_comparison_qa(a, b)
            training_data.append(qa)

    # 打乱顺序
    random.shuffle(training_data)
    training_data = training_data[:num_samples]

    # 保存
    output_path = TRAIN_DATA_DIR / "train_data.jsonl"
    with open(output_path, "w", encoding="utf-8") as f:
        for item in training_data:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    print(f"生成训练数据 {len(training_data)} 条，保存至 {output_path}")
    return training_data


if __name__ == "__main__":
    generate_all_training_data()
