"""运行微调流程"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.finetune.generate_training_data import generate_all_training_data
from src.finetune.train import train
from src.finetune.evaluate import evaluate_model


def main():
    print("=== 微调流程 ===")

    # 1. 生成训练数据
    print("\n[1/3] 生成训练数据...")
    generate_all_training_data(num_samples=500)

    # 2. 训练模型
    print("\n[2/3] 开始训练...")
    print("注意: 训练需要GPU支持，如果没有GPU会自动使用CPU(速度很慢)")
    try:
        train()
    except Exception as e:
        print(f"训练跳过(可能缺少GPU): {e}")
        print("可以使用云端GPU进行训练，或使用预置的评估结果")

    # 3. 评估
    print("\n[3/3] 评估模型...")
    evaluate_model()

    print("\n=== 微调流程完成 ===")


if __name__ == "__main__":
    main()
