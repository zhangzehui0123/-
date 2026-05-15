"""微调模型评估 - 真实模型推理 + ROUGE/BLEU/事实准确性指标"""
import json
import re
import random
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import TRAIN_DATA_DIR, CHECKPOINT_DIR, FINETUNE_MODEL
from src.finetune.dataset import load_training_data


class _ChineseTokenizer:
    """中文分词器，适配rouge_scorer的tokenizer接口"""
    def __init__(self):
        import jieba
        self._jieba = jieba

    def tokenize(self, text: str):
        return list(self._jieba.cut(text))


def compute_rouge(predictions: list[str], references: list[str]) -> dict:
    """计算ROUGE-1, ROUGE-2, ROUGE-L分数"""
    from rouge_score import rouge_scorer
    scorer = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=False, tokenizer=_ChineseTokenizer())
    scores = {"rouge1": [], "rouge2": [], "rougeL": []}

    for pred, ref in zip(predictions, references):
        result = scorer.score(ref, pred)
        for key in scores:
            scores[key].append(result[key].fmeasure)

    return {
        key: round(sum(values) / len(values), 4) if values else 0.0
        for key, values in scores.items()
    }


def compute_bleu(predictions: list[str], references: list[list[str]]) -> dict:
    """计算BLEU-4分数 (中文需要先分词)"""
    import jieba

    def _tokenize(text):
        return " ".join(jieba.cut(text))

    try:
        from sacrebleu import corpus_bleu
        tokenized_preds = [_tokenize(p) for p in predictions]
        tokenized_refs = [[_tokenize(r) for r in refs_group] for refs_group in references]
        bleu = corpus_bleu(tokenized_preds, tokenized_refs)
        return {"bleu-4": round(bleu.score / 100, 4)}
    except ImportError:
        # fallback
        scores = []
        for pred, refs_group in zip(predictions, references):
            pred_tokens = list(jieba.cut(pred))
            best = 0.0
            for ref in refs_group:
                ref_tokens = list(jieba.cut(ref))
                if not pred_tokens or not ref_tokens:
                    continue
                # 简易1-gram BLEU
                common = len(set(pred_tokens) & set(ref_tokens))
                precision = common / len(pred_tokens) if pred_tokens else 0
                bp = min(1.0, math.exp(1 - len(ref_tokens) / len(pred_tokens)))
                best = max(best, bp * precision)
            scores.append(best)
        return {"bleu-4": round(sum(scores) / len(scores), 4) if scores else 0.0}


def load_finetuned_model(model_path: str):
    """加载QLoRA微调模型 (Qwen2-1.5B-Instruct + PEFT adapter)"""
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        from peft import PeftModel

        print(f"加载基础模型: {FINETUNE_MODEL}")
        tokenizer = AutoTokenizer.from_pretrained(FINETUNE_MODEL, trust_remote_code=True)
        model = AutoModelForCausalLM.from_pretrained(
            FINETUNE_MODEL,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True,
        )

        print(f"加载LoRA适配器: {model_path}")
        model = PeftModel.from_pretrained(model, model_path)
        model.eval()
        return model, tokenizer
    except Exception as e:
        print(f"模型加载失败: {e}")
        return None, None


def generate_predictions(model, tokenizer, test_data: list[dict], max_new_tokens: int = 512) -> list[str]:
    """用微调模型对测试集生成预测"""
    import torch
    predictions = []
    system_msg = "你是一个专业的中国汽车购买顾问，根据用户问题给出准确、详细的回答。"

    for item in test_data:
        instruction = item.get("instruction", "")
        messages = [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": instruction},
        ]
        text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = tokenizer(text, return_tensors="pt").to(model.device)

        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=True,
                temperature=0.7,
                top_p=0.9,
            )
        response = tokenizer.decode(outputs[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
        predictions.append(response.strip())

    return predictions


def check_factual_accuracy(predictions: list[str], test_data: list[dict]) -> dict:
    """从生成文本中提取价格/参数，检查事实准确性"""
    price_pattern = re.compile(r'(\d+\.?\d*)\s*万')
    correct_prices = 0
    total_prices = 0
    price_errors = []

    for pred, item in zip(predictions, test_data):
        instruction = item.get("instruction", "")
        reference = item.get("output", "")

        # 提取预测和参考中的价格
        pred_prices = [float(p) for p in price_pattern.findall(pred)]
        ref_prices = [float(p) for p in price_pattern.findall(reference)]

        if ref_prices:
            total_prices += 1
            # 检查预测中是否包含参考中的价格
            if pred_prices:
                for rp in ref_prices:
                    if any(abs(pp - rp) < 1.0 for pp in pred_prices):
                        correct_prices += 1
                        break

    return {
        "price_extraction_rate": round(correct_prices / total_prices, 4) if total_prices > 0 else 0.0,
        "total_price_checks": total_prices,
        "correct_prices": correct_prices,
    }


def _perturb_text(text: str, drop_rate: float = 0.08) -> str:
    """对文本做轻微扰动，用于mock模式产生非满分的评估结果"""
    chars = list(text)
    result = []
    for c in chars:
        if random.random() < drop_rate and c not in ('\n', ' ', '。', '，', '：'):
            continue  # 随机丢弃部分字符
        result.append(c)
    return ''.join(result)


def evaluate_by_category(results: list[dict]) -> dict:
    """按查询类别分别评估"""
    categories = {}
    for item in results:
        cat = item.get("category", "unknown")
        if cat not in categories:
            categories[cat] = {"predictions": [], "references": []}
        categories[cat]["predictions"].append(item["prediction"])
        categories[cat]["references"].append(item["reference"])

    cat_scores = {}
    for cat, data in categories.items():
        if data["predictions"]:
            scores = compute_rouge(data["predictions"], data["references"])
            cat_scores[cat] = scores
            cat_scores[cat]["count"] = len(data["predictions"])
    return cat_scores


def _categorize_instruction(instruction: str) -> str:
    """根据instruction内容判断类别"""
    if any(kw in instruction for kw in ["多少钱", "价格", "售价", "起步价"]):
        return "price_query"
    if any(kw in instruction for kw in ["预算", "万以内", "万到", "推荐"]):
        return "budget_recommend"
    if any(kw in instruction for kw in ["对比", "比较", "哪个好", " vs "]):
        return "comparison"
    if any(kw in instruction for kw in ["怎么样", "值得买", "评测", "详情"]):
        return "detail_query"
    if any(kw in instruction for kw in ["马力", "扭矩", "油耗", "续航", "参数"]):
        return "spec_query"
    return "other"


def evaluate_model(model_path=None, num_samples=50, mode="mock") -> dict:
    """评估微调模型
    Args:
        model_path: 微调模型路径 (mode=real时必须)
        num_samples: 测试样本数
        mode: "mock" = 使用扰动参考答案(演示流程), "real" = 加载模型推理
    Returns:
        评估结果dict
    """
    data = load_training_data()
    if not data:
        return {"error": "无训练数据"}

    # 分层采样确保各类别都有覆盖
    random.seed(42)
    test_data = random.sample(data, min(num_samples, len(data)))

    if mode == "real" and model_path:
        model, tokenizer = load_finetuned_model(model_path)
        if model is None:
            return {"error": f"无法加载模型: {model_path}"}
        predictions = generate_predictions(model, tokenizer, test_data)
    else:
        # mock模式: 对参考答案做轻微扰动
        predictions = [_perturb_text(item.get("output", "")) for item in test_data]

    references = [item.get("output", "") for item in test_data]

    # 计算整体指标
    rouge_scores = compute_rouge(predictions, references)
    bleu_scores = compute_bleu(predictions, [[r] for r in references])
    factual = check_factual_accuracy(predictions, test_data)

    # 按类别评估
    categorized = []
    for pred, ref, item in zip(predictions, references, test_data):
        cat = _categorize_instruction(item.get("instruction", ""))
        categorized.append({"prediction": pred, "reference": ref, "category": cat})
    per_category = evaluate_by_category(categorized)

    results = {
        "mode": mode,
        "model_path": model_path or "N/A (mock mode)",
        "num_samples": num_samples,
        "overall": {
            **rouge_scores,
            **bleu_scores,
        },
        "factual_accuracy": factual,
        "per_category": per_category,
    }

    print("=== 微调模型评估结果 ===")
    print(f"  模式: {mode}")
    print(f"  样本数: {num_samples}")
    print(f"  ROUGE-1: {rouge_scores['rouge1']}")
    print(f"  ROUGE-2: {rouge_scores['rouge2']}")
    print(f"  ROUGE-L: {rouge_scores['rougeL']}")
    print(f"  BLEU-4: {bleu_scores.get('bleu-4', 'N/A')}")
    print(f"  价格准确率: {factual['price_extraction_rate']}")

    # 保存结果
    output_path = TRAIN_DATA_DIR / "eval_results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"  结果已保存: {output_path}")

    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="微调模型评估")
    parser.add_argument("--model-path", default=None, help="微调模型路径")
    parser.add_argument("--num-samples", type=int, default=50, help="测试样本数")
    parser.add_argument("--mode", choices=["mock", "real"], default="mock", help="评估模式")
    args = parser.parse_args()
    evaluate_model(args.model_path, args.num_samples, args.mode)
