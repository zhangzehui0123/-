"""微调训练脚本 - 企业级实现，使用TRL SFTTrainer进行QLoRA微调"""
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments
from trl import SFTTrainer
from peft import LoraConfig, TaskType
import torch
import logging
import os

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import (
    FINETUNE_MODEL, TRAIN_EPOCHS, TRAIN_BATCH_SIZE,
    GRADIENT_ACCUMULATION_STEPS, LEARNING_RATE, CHECKPOINT_DIR,
    FINETUNE_OUTPUT_DIR, WEIGHT_DECAY, WARMUP_RATIO, LOGGING_STEPS,
    EVALUATION_STRATEGY, LORA_RANK, LORA_ALPHA
)
from src.finetune.dataset import prepare_dataset
from src.finetune.lora_config import get_bnb_config, get_lora_config

# 设置日志
logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def train(
    model_name: str = None,
    output_dir: str = None,
    epochs: int = None,
    batch_size: int = None,
    learning_rate: float = None,
    load_in_8bit: bool = False,
    use_wandb: bool = False,
):
    """执行微调训练（企业级实现）"""
    model_name = model_name or FINETUNE_MODEL
    output_dir = str(output_dir or FINETUNE_OUTPUT_DIR)
    epochs = epochs or TRAIN_EPOCHS
    batch_size = batch_size or TRAIN_BATCH_SIZE
    lr = learning_rate or LEARNING_RATE

    logger.info(f"=== 开始企业级微调训练 ===")
    logger.info(f"基座模型: {model_name}")
    logger.info(f"输出目录: {output_dir}")
    logger.info(f"训练轮数: {epochs}, 批大小: {batch_size}, 学习率: {lr}")
    logger.info(f"LoRA配置: rank={LORA_RANK}, alpha={LORA_ALPHA}")
    logger.info(f"CUDA可用: {torch.cuda.is_available()}, GPU数量: {torch.cuda.device_count()}")

    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)

    # 加载分词器
    logger.info("加载分词器...")
    tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"
    logger.info(f"分词器加载完成: {tokenizer.name_or_path}")

    # 加载模型 (4-bit/8-bit量化)
    logger.info(f"加载模型 (量化: {'8-bit' if load_in_8bit else '4-bit'})...")
    bnb_config = get_bnb_config(load_in_8bit=load_in_8bit)
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True,
        attn_implementation="flash_attention_2" if torch.cuda.is_available() else "eager",
        use_cache=False,  # 禁用缓存以支持梯度检查点
    )
    logger.info(f"模型加载完成: {model_name}")

    # 准备数据集
    logger.info("准备数据集...")
    train_dataset, eval_dataset = prepare_dataset()
    logger.info(f"训练样本数: {len(train_dataset)}, 验证样本数: {len(eval_dataset)}")

    # LoRA配置
    lora_config = get_lora_config()

    # 计算总batch大小
    effective_batch_size = batch_size * GRADIENT_ACCUMULATION_STEPS * (torch.cuda.device_count() if torch.cuda.is_available() else 1)
    logger.info(f"有效批大小: {effective_batch_size}")

    # 训练参数（企业级配置）
    training_args = TrainingArguments(
        output_dir=output_dir,
        num_train_epochs=epochs,
        per_device_train_batch_size=batch_size,
        per_device_eval_batch_size=batch_size * 2,
        gradient_accumulation_steps=GRADIENT_ACCUMULATION_STEPS,
        learning_rate=lr,
        lr_scheduler_type="cosine",
        warmup_ratio=WARMUP_RATIO,
        weight_decay=WEIGHT_DECAY,
        logging_steps=LOGGING_STEPS,
        eval_strategy=EVALUATION_STRATEGY,
        eval_steps=50,
        save_strategy=EVALUATION_STRATEGY,
        save_steps=100,
        save_total_limit=5,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
        report_to="wandb" if use_wandb else "none",
        fp16=torch.cuda.is_available() and torch.cuda.is_bf16_supported() == False,
        bf16=torch.cuda.is_available() and torch.cuda.is_bf16_supported(),
        gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False},
        optim="paged_adamw_8bit",
        max_grad_norm=1.0,
        seed=42,
        data_seed=42,
        disable_tqdm=False,
        dataloader_num_workers=4,
        dataloader_pin_memory=True,
        fsdp="full_shard auto_wrap",
        fsdp_transformer_layer_cls_to_wrap="Qwen2ForCausalLM",
    )

    # 创建Trainer
    logger.info("创建SFTTrainer...")
    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=eval_dataset,
        processing_class=tokenizer,
        peft_config=lora_config,
        dataset_text_field="text",
        max_seq_length=512,
        packing=False,
        neftune_noise_alpha=5,
    )

    # 打印训练配置摘要
    logger.info("=== 训练配置摘要 ===")
    logger.info(f"训练步数: {trainer.state.max_steps}")
    logger.info(f"优化器: {training_args.optim}")
    logger.info(f"混合精度: {'BF16' if training_args.bf16 else 'FP16' if training_args.fp16 else 'FP32'}")

    # 开始训练
    logger.info("开始训练...")
    trainer.train()

    # 保存模型
    final_path = f"{output_dir}/final"
    trainer.save_model(final_path)
    tokenizer.save_pretrained(final_path)
    logger.info(f"训练完成，模型保存至: {final_path}")

    # 评估最终模型
    logger.info("评估最终模型...")
    eval_results = trainer.evaluate()
    logger.info(f"最终评估结果: {eval_results}")

    return trainer


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="企业级微调训练")
    parser.add_argument("--model", type=str, default=None, help="模型名称")
    parser.add_argument("--output_dir", type=str, default=None, help="输出目录")
    parser.add_argument("--epochs", type=int, default=None, help="训练轮数")
    parser.add_argument("--batch_size", type=int, default=None, help="批大小")
    parser.add_argument("--learning_rate", type=float, default=None, help="学习率")
    parser.add_argument("--8bit", action="store_true", help="使用8-bit量化")
    parser.add_argument("--wandb", action="store_true", help="使用WANDB监控")
    
    args = parser.parse_args()
    
    train(
        model_name=args.model,
        output_dir=args.output_dir,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        load_in_8bit=args.__dict__["8bit"],
        use_wandb=args.wandb,
    )
