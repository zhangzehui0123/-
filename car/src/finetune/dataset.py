"""微调数据集处理"""
import json
from pathlib import Path
from datasets import Dataset

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import TRAIN_DATA_DIR, FINETUNE_MODEL


def load_training_data(jsonl_path=None) -> list[dict]:
    """加载JSONL训练数据"""
    path = jsonl_path or TRAIN_DATA_DIR / "train_data.jsonl"
    data = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                data.append(json.loads(line))
    return data


def format_chat_template(example: dict) -> dict:
    """将训练数据格式化为Qwen2 chat模板"""
    instruction = example.get("instruction", "")
    output = example.get("output", "")
    return {
        "messages": [
            {"role": "system", "content": "你是一个专业的中国汽车购买顾问，能够回答关于汽车价格、参数、优缺点等问题。"},
            {"role": "user", "content": instruction},
            {"role": "assistant", "content": output},
        ]
    }


def prepare_dataset(jsonl_path=None, test_size=0.1) -> tuple:
    """准备训练和验证数据集"""
    raw_data = load_training_data(jsonl_path)
    formatted = [format_chat_template(d) for d in raw_data]

    dataset = Dataset.from_list(formatted)
    split = dataset.train_test_split(test_size=test_size, seed=42)

    train_dataset = split["train"]
    eval_dataset = split["test"]

    print(f"训练集: {len(train_dataset)} 条, 验证集: {len(eval_dataset)} 条")
    return train_dataset, eval_dataset
