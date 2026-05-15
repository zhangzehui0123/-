"""快速演示脚本"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database.queries import search_by_budget, get_model_details, compare_models


def demo_search():
    """演示搜索功能"""
    print("=== 搜索演示 ===\n")

    # 按预算搜索
    print("1. 搜索 15-20万 的车型:")
    results = search_by_budget(15, 20)
    for r in results[:5]:
        print(f"   {r['brand_name']} {r['model_name']} {r['trim_name']} - {r['msrp']}万")

    # 获取详情
    print("\n2. 查看比亚迪秦PLUS详情:")
    detail = get_model_details("秦PLUS")
    if "error" not in detail:
        print(f"   品牌: {detail['brand']}")
        print(f"   车系: {detail['model']}")
        print(f"   优点: {', '.join(detail.get('pros', [])[:3])}")
        print(f"   缺点: {', '.join(detail.get('cons', [])[:2])}")

    # 对比
    print("\n3. 对比秦PLUS和凯美瑞:")
    comparison = compare_models(["秦PLUS", "凯美瑞"])
    for c in comparison:
        trims = c.get("trims", [])
        price = trims[0]["msrp"] if trims else "N/A"
        print(f"   {c['brand']} {c['model']}: {price}万")


def demo_database():
    """演示数据库功能"""
    print("\n=== 数据库演示 ===\n")
    from src.database.queries import get_all_brands
    brands = get_all_brands()
    print(f"数据库中共有 {len(brands)} 个品牌:")
    for b in brands:
        print(f"   - {b['name']} ({b['country']})")


def main():
    print("[汽车智能推荐系统 - 演示]\n")
    demo_database()
    demo_search()
    print("\n演示完成！")


if __name__ == "__main__":
    main()
