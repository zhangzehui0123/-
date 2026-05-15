"""LoRA/QLoRA微调配置 - 企业级实现"""
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training, TaskType, PeftConfig
from transformers import BitsAndBytesConfig
import torch
import logging

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import LORA_RANK, LORA_ALPHA, LORA_DROPOUT, LORA_TARGET_MODULES

logger = logging.getLogger(__name__)


def get_bnb_config(load_in_8bit: bool = False) -> BitsAndBytesConfig:
    """获取量化配置(QLoRA) - 企业级支持4-bit和8-bit"""
    if load_in_8bit:
        logger.info("使用8-bit量化配置")
        return BitsAndBytesConfig(
            load_in_8bit=True,
            llm_int8_threshold=6.0,
            llm_int8_has_fp16_weight=False,
        )
    else:
        logger.info("使用4-bit量化配置(QLoRA)")
        return BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16,
            bnb_4bit_use_double_quant=True,
        )


def get_lora_config(task_type: str = "CAUSAL_LM", target_modules: list = None) -> LoraConfig:
    """获取LoRA配置 - 企业级参数"""
    effective_target_modules = target_modules if target_modules else LORA_TARGET_MODULES
    
    logger.info(f"LoRA配置: rank={LORA_RANK}, alpha={LORA_ALPHA}, dropout={LORA_DROPOUT}")
    logger.info(f"目标模块: {effective_target_modules}")
    
    return LoraConfig(
        task_type=getattr(TaskType, task_type),
        r=LORA_RANK,
        lora_alpha=LORA_ALPHA,
        lora_dropout=LORA_DROPOUT,
        target_modules=effective_target_modules,
        bias="none",
        inference_mode=False,
        init_lora_weights="gaussian",
        use_dora=False,
    )


def apply_lora(model, use_quantization: bool = True, load_in_8bit: bool = False):
    """对模型应用LoRA - 企业级实现"""
    if use_quantization:
        model = prepare_model_for_kbit_training(
            model,
            use_gradient_checkpointing=True,
            gradient_checkpointing_kwargs={"use_reentrant": False}
        )

    lora_config = get_lora_config()
    model = get_peft_model(model, lora_config)
    
    # 打印可训练参数信息
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total_params = sum(p.numel() for p in model.parameters())
    logger.info(f"可训练参数: {trainable_params / 1e6:.2f}M / 总参数: {total_params / 1e9:.2f}B")
    model.print_trainable_parameters()
    
    return model


def load_peft_model(base_model, peft_path: str):
    """加载已训练的PEFT模型 - 企业级部署"""
    logger.info(f"加载PEFT模型: {peft_path}")
    peft_config = PeftConfig.from_pretrained(peft_path)
    model = get_peft_model(base_model, peft_config)
    model = model.merge_and_unload()
    logger.info("PEFT模型加载完成")
    return model


def get_adapter_size() -> int:
    """计算LoRA适配器的参数量"""
    # 简化计算：假设每个注意力头有4个投影层(q,k,v,o)
    # adapter_params = 2 * rank * alpha * num_layers * num_heads
    return 2 * LORA_RANK * LORA_ALPHA * 32 * 4  # 假设32层，每层4个注意力头
