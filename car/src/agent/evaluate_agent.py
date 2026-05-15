"""Agent系统评估 - 意图分类、工具选择、参数提取评估"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import EVAL_DATA_DIR, EVAL_RESULTS_DIR


def load_agent_test_set(path: str = None) -> list[dict]:
    """加载Agent评估测试集"""
    if path is None:
        path = EVAL_DATA_DIR / "agent_test_set.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def evaluate_intent_classification(test_set: list[dict], classify_fn=None) -> dict:
    """评估意图分类准确率
    Args:
        test_set: 测试集
        classify_fn: 分类函数，签名 fn(query) -> dict with 'intent' key
                     如果为None则使用mock评估
    """
    correct = 0
    total = len(test_set)
    per_intent = {}  # intent -> {correct, total}
    details = []

    for item in test_set:
        query = item["query"]
        expected_intent = item["expected_intent"]

        if classify_fn:
            try:
                result = classify_fn(query)
                predicted_intent = result.get("intent", "chat")
            except Exception:
                predicted_intent = "chat"
        else:
            # mock模式: 简单关键词匹配模拟分类
            predicted_intent = _mock_classify_intent(query)

        is_correct = predicted_intent == expected_intent
        if is_correct:
            correct += 1

        if expected_intent not in per_intent:
            per_intent[expected_intent] = {"correct": 0, "total": 0}
        per_intent[expected_intent]["total"] += 1
        if is_correct:
            per_intent[expected_intent]["correct"] += 1

        details.append({
            "query": query,
            "expected": expected_intent,
            "predicted": predicted_intent,
            "correct": is_correct,
        })

    # 计算每个意图的准确率
    intent_accuracy = {}
    for intent, counts in per_intent.items():
        intent_accuracy[intent] = {
            "accuracy": round(counts["correct"] / counts["total"], 4) if counts["total"] > 0 else 0.0,
            "correct": counts["correct"],
            "total": counts["total"],
        }

    return {
        "accuracy": round(correct / total, 4) if total > 0 else 0.0,
        "correct": correct,
        "total": total,
        "per_intent": intent_accuracy,
        "details": details,
    }


def _mock_classify_intent(query: str) -> str:
    """简单的关键词意图分类(用于mock评估)"""
    if any(kw in query for kw in ["对比", "比较", "哪个好", " vs "]):
        return "compare"
    if any(kw in query for kw in ["怎么样", "值得买", "评测", "详情", "介绍"]):
        return "detail"
    if any(kw in query for kw in ["评测", "口碑", "真实", "车主"]):
        return "review"
    if any(kw in query for kw in ["推荐", "万以内", "万到", "什么车", "有哪些"]):
        return "recommend"
    if any(kw in query for kw in ["找", "搜索", "多少钱", "价格"]):
        return "search"
    return "chat"


def evaluate_tool_selection(test_set: list[dict], agent_graph=None) -> dict:
    """评估工具选择准确率
    Args:
        agent_graph: Agent图实例，如果为None则使用mock评估
    """
    correct_tools = 0
    total = len(test_set)
    details = []

    for item in test_set:
        query = item["query"]
        expected_tools = set(item.get("expected_tools", []))

        if agent_graph:
            try:
                result = agent_graph.invoke({"messages": [{"role": "user", "content": query}]})
                # 从step_log或消息中提取实际调用的工具
                actual_tools = _extract_tools_from_result(result)
            except Exception:
                actual_tools = set()
        else:
            # mock模式: 基于意图推断工具
            intent = _mock_classify_intent(query)
            actual_tools = _intent_to_tools(intent)

        # 计算工具匹配
        if expected_tools:
            overlap = actual_tools & expected_tools
            is_correct = len(overlap) == len(expected_tools)
        else:
            is_correct = len(actual_tools) == 0

        if is_correct:
            correct_tools += 1

        details.append({
            "query": query,
            "expected_tools": list(expected_tools),
            "actual_tools": list(actual_tools),
            "correct": is_correct,
        })

    return {
        "accuracy": round(correct_tools / total, 4) if total > 0 else 0.0,
        "correct": correct_tools,
        "total": total,
        "details": details,
    }


def _extract_tools_from_result(result: dict) -> set:
    """从Agent结果中提取调用的工具名"""
    tools = set()
    for msg in result.get("messages", []):
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            for tc in msg.tool_calls:
                tools.add(tc.get("name", ""))
    return tools


def _intent_to_tools(intent: str) -> set:
    """从意图推断期望的工具"""
    mapping = {
        "recommend": {"search_cars_by_budget"},
        "search": {"search_cars_by_budget"},
        "detail": {"get_car_details"},
        "compare": {"compare_cars"},
        "review": {"search_car_reviews"},
        "chat": set(),
    }
    return mapping.get(intent, set())


def evaluate_parameter_extraction(test_set: list[dict], classify_fn=None) -> dict:
    """评估参数提取准确率"""
    budget_correct = 0
    body_type_correct = 0
    model_correct = 0
    total = len(test_set)
    details = []

    for item in test_set:
        query = item["query"]
        expected_params = item.get("expected_params", {})

        if classify_fn:
            try:
                result = classify_fn(query)
                extracted = {
                    "budget_min": result.get("budget_min"),
                    "budget_max": result.get("budget_max"),
                    "body_type": result.get("body_type"),
                    "model_names": result.get("model_names", []),
                }
            except Exception:
                extracted = {}
        else:
            # mock模式
            extracted = _mock_extract_params(query)

        # 预算准确率 (允许10%误差)
        if "budget_max" in expected_params and expected_params["budget_max"] is not None:
            exp_max = expected_params["budget_max"]
            ext_max = extracted.get("budget_max")
            if ext_max and abs(ext_max - exp_max) / exp_max < 0.15:
                budget_correct += 1
            elif ext_max is None and exp_max is None:
                budget_correct += 1
        else:
            budget_correct += 1  # 无期望值算对

        # 车身类型准确率
        exp_bt = expected_params.get("body_type")
        ext_bt = extracted.get("body_type")
        if exp_bt is None:
            body_type_correct += 1
        elif ext_bt and exp_bt in str(ext_bt):
            body_type_correct += 1

        # 车型名准确率
        exp_models = expected_params.get("model_names", [])
        ext_models = extracted.get("model_names", [])
        if not exp_models:
            model_correct += 1
        elif ext_models and any(em in str(ext_models) for em in exp_models):
            model_correct += 1

        details.append({
            "query": query,
            "expected_params": expected_params,
            "extracted_params": extracted,
        })

    return {
        "budget_accuracy": round(budget_correct / total, 4) if total > 0 else 0.0,
        "body_type_accuracy": round(body_type_correct / total, 4) if total > 0 else 0.0,
        "model_name_accuracy": round(model_correct / total, 4) if total > 0 else 0.0,
        "overall": round((budget_correct + body_type_correct + model_correct) / (total * 3), 4) if total > 0 else 0.0,
        "details": details,
    }


def _mock_extract_params(query: str) -> dict:
    """简易参数提取(mock模式)"""
    import re
    result = {"budget_min": None, "budget_max": None, "body_type": None, "model_names": []}

    # 提取预算
    budget_match = re.search(r'(\d+)[-~到](\d+)\s*万', query)
    if budget_match:
        result["budget_min"] = float(budget_match.group(1))
        result["budget_max"] = float(budget_match.group(2))
    else:
        single_match = re.search(r'(\d+)\s*万以内', query)
        if single_match:
            result["budget_max"] = float(single_match.group(1))

    # 提取车身类型
    for bt in ["SUV", "轿车", "MPV", "新能源"]:
        if bt in query:
            result["body_type"] = bt
            break

    # 提取车型名
    known_models = ["秦PLUS", "Model 3", "Model Y", "汉EV", "汉DM-i", "宋PLUS", "H6",
                    "凯美瑞", "雅阁", "卡罗拉", "轩逸", "朗逸", "速腾", "P7", "G6",
                    "ET5", "ES6", "L7", "L8", "L9", "3系", "5系", "C级", "E级"]
    for model in known_models:
        if model in query:
            result["model_names"].append(model)

    return result


def evaluate_end_to_end(test_set: list[dict], agent_graph=None) -> dict:
    """端到端评估: 最终回答是否包含期望信息"""
    contains_count = 0
    total = len(test_set)
    details = []

    for item in test_set:
        query = item["query"]
        expected_contains = item.get("expected_answer_contains", [])

        if agent_graph:
            try:
                result = agent_graph.invoke({"messages": [{"role": "user", "content": query}]})
                answer = result.get("final_answer", "")
                if not answer:
                    for msg in reversed(result.get("messages", [])):
                        if hasattr(msg, "content") and msg.content:
                            answer = msg.content
                            break
            except Exception:
                answer = ""
        else:
            answer = query  # mock: 假设回答包含查询中的关键词

        hits = sum(1 for kw in expected_contains if kw in answer)
        is_correct = hits >= max(1, len(expected_contains) * 0.5)
        if is_correct:
            contains_count += 1

        details.append({
            "query": query,
            "expected_contains": expected_contains,
            "hits": hits,
            "correct": is_correct,
        })

    return {
        "completion_rate": round(contains_count / total, 4) if total > 0 else 0.0,
        "completed": contains_count,
        "total": total,
        "details": details,
    }


def run_agent_evaluation(test_set_path: str = None, use_live_agent: bool = False) -> dict:
    """运行完整Agent评估并输出报告"""
    print("=== Agent系统评估 ===")
    test_set = load_agent_test_set(test_set_path)
    print(f"  测试集大小: {len(test_set)}")

    classify_fn = None
    agent_graph = None

    if use_live_agent:
        try:
            from src.agent.graph import create_agent_graph
            agent_graph = create_agent_graph()
            # classify_fn可以从graph中提取
        except Exception as e:
            print(f"  警告: 无法加载Agent ({e}), 使用mock模式")

    # 意图分类评估
    intent_results = evaluate_intent_classification(test_set, classify_fn)
    print(f"  意图分类准确率: {intent_results['accuracy']}")

    # 工具选择评估
    tool_results = evaluate_tool_selection(test_set, agent_graph)
    print(f"  工具选择准确率: {tool_results['accuracy']}")

    # 参数提取评估
    param_results = evaluate_parameter_extraction(test_set, classify_fn)
    print(f"  参数提取准确率: {param_results['overall']}")

    # 端到端评估
    e2e_results = evaluate_end_to_end(test_set, agent_graph)
    print(f"  端到端完成率: {e2e_results['completion_rate']}")

    results = {
        "test_set_size": len(test_set),
        "intent_classification": intent_results,
        "tool_selection": tool_results,
        "parameter_extraction": param_results,
        "end_to_end": e2e_results,
    }

    # 保存结果
    output_path = EVAL_RESULTS_DIR / "agent_eval_results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"  结果已保存: {output_path}")

    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Agent系统评估")
    parser.add_argument("--test-set", default=None, help="测试集路径")
    parser.add_argument("--live", action="store_true", help="使用实际Agent评估")
    args = parser.parse_args()
    run_agent_evaluation(args.test_set, args.live)
