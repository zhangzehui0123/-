"""评估主脚本 - 运行所有评估并生成报告"""
import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import EVAL_RESULTS_DIR


def run_finetune_eval(mode="mock") -> dict:
    """运行微调模型评估"""
    from src.finetune.evaluate import evaluate_model
    return evaluate_model(num_samples=20, mode=mode)


def run_rag_eval() -> dict:
    """运行RAG评估"""
    from src.rag.evaluate_rag import run_rag_evaluation
    return run_rag_evaluation()


def run_agent_eval() -> dict:
    """运行Agent评估"""
    from src.agent.evaluate_agent import run_agent_evaluation
    return run_agent_evaluation()


def generate_report(results: dict, output_dir: Path = None) -> str:
    """生成JSON + Markdown报告"""
    if output_dir is None:
        output_dir = EVAL_RESULTS_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # JSON报告
    json_path = output_dir / f"eval_report_{timestamp}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    # Markdown报告
    md_path = output_dir / f"eval_report_{timestamp}.md"
    md = _generate_markdown(results)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md)

    print(f"\n报告已生成:")
    print(f"  JSON: {json_path}")
    print(f"  Markdown: {md_path}")
    return str(md_path)


def _generate_markdown(results: dict) -> str:
    """生成Markdown格式的评估报告"""
    lines = [
        "# 汽车推荐系统评估报告",
        f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
    ]

    # 1. 微调模型评估
    if "finetune" in results:
        ft = results["finetune"]
        lines.extend([
            "## 1. 微调模型评估",
            f"评估模式: {ft.get('mode', 'N/A')}",
            f"测试样本数: {ft.get('num_samples', 0)}",
            "",
            "### 整体指标",
            "| 指标 | 分值 |",
            "|------|------|",
        ])
        overall = ft.get("overall", {})
        for key, value in overall.items():
            lines.append(f"| {key} | {value} |")

        # 事实准确性
        factual = ft.get("factual_accuracy", {})
        lines.extend([
            "",
            "### 事实准确性",
            f"- 价格提取准确率: {factual.get('price_extraction_rate', 'N/A')}",
            f"- 检查样本数: {factual.get('total_price_checks', 0)}",
        ])

        # 按类别
        per_cat = ft.get("per_category", {})
        if per_cat:
            lines.extend([
                "",
                "### 按类别评估",
                "| 类别 | ROUGE-1 | ROUGE-2 | ROUGE-L | 样本数 |",
                "|------|---------|---------|---------|--------|",
            ])
            for cat, scores in per_cat.items():
                r1 = scores.get("rouge1", "N/A")
                r2 = scores.get("rouge2", "N/A")
                rl = scores.get("rougeL", "N/A")
                cnt = scores.get("count", 0)
                lines.append(f"| {cat} | {r1} | {r2} | {rl} | {cnt} |")
        lines.append("")

    # 2. RAG评估
    if "rag" in results:
        rag = results["rag"]
        lines.extend([
            "## 2. RAG系统评估",
            f"测试集大小: {rag.get('test_set_size', 0)}",
            "",
            "### 检索质量",
            "| 指标 | 分值 |",
            "|------|------|",
        ])
        retrieval = rag.get("retrieval", {})
        for key, value in retrieval.items():
            lines.append(f"| {key} | {value} |")

        faith = rag.get("faithfulness", {})
        lines.extend([
            "",
            "### 回答忠实度",
            f"- 平均忠实度评分: {faith.get('avg_faithfulness', 'N/A')}/5.0",
            f"- 最低分: {faith.get('min_score', 'N/A')}",
            f"- 最高分: {faith.get('max_score', 'N/A')}",
        ])

        rel = rag.get("relevance", {})
        lines.extend([
            "",
            "### 回答相关性",
            f"- 相关率: {rel.get('relevance_rate', 'N/A')}",
            f"- 相关样本: {rel.get('relevant_count', 0)}/{rel.get('total', 0)}",
        ])
        lines.append("")

    # 3. Agent评估
    if "agent" in results:
        ag = results["agent"]
        lines.extend([
            "## 3. Agent系统评估",
            f"测试集大小: {ag.get('test_set_size', 0)}",
            "",
            "### 评估指标",
            "| 指标 | 准确率 |",
            "|------|--------|",
        ])

        intent = ag.get("intent_classification", {})
        lines.append(f"| 意图分类 | {intent.get('accuracy', 'N/A')} |")

        tools = ag.get("tool_selection", {})
        lines.append(f"| 工具选择 | {tools.get('accuracy', 'N/A')} |")

        params = ag.get("parameter_extraction", {})
        lines.append(f"| 参数提取 | {params.get('overall', 'N/A')} |")

        e2e = ag.get("end_to_end", {})
        lines.append(f"| 端到端完成率 | {e2e.get('completion_rate', 'N/A')} |")

        # 意图分类详情
        per_intent = intent.get("per_intent", {})
        if per_intent:
            lines.extend([
                "",
                "### 意图分类详情",
                "| 意图 | 准确率 | 正确/总数 |",
                "|------|--------|-----------|",
            ])
            for intent_name, stats in per_intent.items():
                lines.append(f"| {intent_name} | {stats.get('accuracy', 'N/A')} | {stats.get('correct', 0)}/{stats.get('total', 0)} |")

        # 参数提取详情
        lines.extend([
            "",
            "### 参数提取详情",
            f"- 预算准确率: {params.get('budget_accuracy', 'N/A')}",
            f"- 车身类型准确率: {params.get('body_type_accuracy', 'N/A')}",
            f"- 车型名准确率: {params.get('model_name_accuracy', 'N/A')}",
        ])
        lines.append("")

    return "\n".join(lines)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="汽车推荐系统评估")
    parser.add_argument("--module", choices=["all", "finetune", "rag", "agent"], default="all",
                        help="评估模块: all=全部, finetune=微调模型, rag=RAG系统, agent=Agent系统")
    parser.add_argument("--finetune-mode", choices=["mock", "real"], default="mock",
                        help="微调模型评估模式: mock=演示模式, real=真实推理")
    parser.add_argument("--output-dir", default=None, help="报告输出目录")
    args = parser.parse_args()

    output_dir = Path(args.output_dir) if args.output_dir else EVAL_RESULTS_DIR

    print("=" * 50)
    print("  汽车推荐系统评估")
    print("=" * 50)

    results = {}

    if args.module in ("all", "finetune"):
        print("\n[1/3] 运行微调模型评估...")
        results["finetune"] = run_finetune_eval(args.finetune_mode)

    if args.module in ("all", "rag"):
        print("\n[2/3] 运行RAG系统评估...")
        results["rag"] = run_rag_eval()

    if args.module in ("all", "agent"):
        print("\n[3/3] 运行Agent系统评估...")
        results["agent"] = run_agent_eval()

    print("\n" + "=" * 50)
    print("  生成评估报告...")
    generate_report(results, output_dir)
    print("=" * 50)


if __name__ == "__main__":
    main()
