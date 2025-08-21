"""
数据模型定义
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class ConversionResult:
    """转换结果数据模型"""
    input_file: Path
    output_file: Optional[Path]
    success: bool
    error_message: Optional[str]
    processing_time: float
    audio_duration: float


@dataclass
class ConversionConfig:
    """转换配置数据模型"""
    language: str = "zh-CN"
    recognition_service: str = "whisper"  # whisper (默认), google, baidu, azure
    output_directory: Optional[Path] = None
    overwrite_existing: bool = False
    log_level: str = "INFO"
    api_key: Optional[str] = None
    secret_key: Optional[str] = None
    # Whisper特定配置
    whisper_model: str = "base"  # tiny, base, small, medium, large
    whisper_device: str = "auto"  # auto, cpu, cuda
    whisper_temperature: float = 0.0  # 0.0-1.0, 降低随机性
    whisper_beam_size: int = 5  # 提高准确率
    whisper_best_of: int = 5  # 多次采样取最佳