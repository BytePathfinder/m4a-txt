"""
Whisper离线语音识别模块
"""

import os
import torch
from pathlib import Path
from typing import Optional, Dict, Any

from .exceptions import SpeechRecognitionError

try:
    import whisper
except ImportError:
    raise ImportError("请安装whisper库: pip install openai-whisper")


class WhisperRecognizer:
    """Whisper离线语音识别器"""
    
    # 支持的模型列表
    SUPPORTED_MODELS = ["tiny", "base", "small", "medium", "large"]
    
    # 模型信息
    MODEL_INFO = {
        "tiny": {"size": "39MB", "speed": "最快", "accuracy": "较低"},
        "base": {"size": "74MB", "speed": "快", "accuracy": "中等"},
        "small": {"size": "244MB", "speed": "中等", "accuracy": "良好"},
        "medium": {"size": "769MB", "speed": "慢", "accuracy": "很好"},
        "large": {"size": "1550MB", "speed": "最慢", "accuracy": "最高"}
    }
    
    def __init__(self, 
                 model_name: str = "base",
                 device: str = "auto",
                 language: str = "zh"):
        """
        初始化Whisper识别器
        
        Args:
            model_name: 模型名称 (tiny, base, small, medium, large)
            device: 设备类型 (auto, cpu, cuda)
            language: 识别语言
        """
        self.model_name = model_name
        self.language = self._normalize_language(language)
        self.device = self._determine_device(device)
        self.model = None
        
        # 验证模型名称
        if model_name not in self.SUPPORTED_MODELS:
            raise ValueError(f"不支持的模型: {model_name}，支持的模型: {self.SUPPORTED_MODELS}")
    
    def _normalize_language(self, language: str) -> str:
        """标准化语言代码"""
        language_map = {
            "zh-CN": "zh",
            "zh-cn": "zh", 
            "chinese": "zh",
            "中文": "zh",
            "en-US": "en",
            "en-us": "en",
            "english": "en",
            "英文": "en",
            "ja-JP": "ja",
            "japanese": "ja",
            "日文": "ja",
            "ko-KR": "ko",
            "korean": "ko",
            "韩文": "ko"
        }
        return language_map.get(language.lower(), language.lower())
    
    def _determine_device(self, device: str) -> str:
        """确定使用的设备"""
        if device == "auto":
            if torch.cuda.is_available():
                return "cuda"
            else:
                return "cpu"
        return device
    
    def load_model(self) -> None:
        """加载Whisper模型"""
        if self.model is not None:
            return
        
        try:
            print(f"正在加载Whisper模型: {self.model_name}")
            print(f"模型信息: {self.MODEL_INFO[self.model_name]}")
            print(f"使用设备: {self.device}")
            
            self.model = whisper.load_model(
                self.model_name, 
                device=self.device
            )
            
            print("✅ Whisper模型加载成功")
            
        except Exception as e:
            raise SpeechRecognitionError(f"Whisper模型加载失败: {str(e)}")
    
    def recognize_audio(self, 
                       audio_path: Path,
                       temperature: float = 0.0,
                       beam_size: int = 5,
                       best_of: int = 5,
                       **kwargs) -> str:
        """
        使用Whisper识别音频
        
        Args:
            audio_path: 音频文件路径
            temperature: 温度参数，0.0为确定性输出
            beam_size: 束搜索大小
            best_of: 采样次数
            **kwargs: 其他Whisper参数
            
        Returns:
            识别出的文本
            
        Raises:
            SpeechRecognitionError: 识别失败时抛出
        """
        if not audio_path.exists():
            raise SpeechRecognitionError(f"音频文件不存在: {audio_path}")
        
        # 确保模型已加载
        if self.model is None:
            self.load_model()
        
        try:
            # 准备识别参数
            transcribe_options = {
                "language": self.language,
                "task": "transcribe",  # 转录任务
                "temperature": temperature,
                "beam_size": beam_size,
                "best_of": best_of,
                "no_speech_threshold": 0.6,
                "logprob_threshold": -1.0,
                "compression_ratio_threshold": 2.4,
                **kwargs
            }
            
            # 执行识别
            result = self.model.transcribe(
                str(audio_path),
                **transcribe_options
            )
            
            # 提取文本
            text = result.get("text", "").strip()
            
            if not text:
                raise SpeechRecognitionError("Whisper未能识别出任何文本内容")
            
            return text
            
        except Exception as e:
            if isinstance(e, SpeechRecognitionError):
                raise
            raise SpeechRecognitionError(f"Whisper语音识别失败: {str(e)}")
    
    def recognize_with_segments(self, audio_path: Path, **kwargs) -> Dict[str, Any]:
        """
        识别音频并返回详细信息（包括时间戳）
        
        Args:
            audio_path: 音频文件路径
            **kwargs: Whisper参数
            
        Returns:
            包含文本和时间戳的详细结果
        """
        if not audio_path.exists():
            raise SpeechRecognitionError(f"音频文件不存在: {audio_path}")
        
        if self.model is None:
            self.load_model()
        
        try:
            transcribe_options = {
                "language": self.language,
                "task": "transcribe",
                "temperature": 0.0,
                "beam_size": 5,
                "best_of": 5,
                **kwargs
            }
            
            result = self.model.transcribe(
                str(audio_path),
                **transcribe_options
            )
            
            return {
                "text": result.get("text", "").strip(),
                "segments": result.get("segments", []),
                "language": result.get("language", self.language)
            }
            
        except Exception as e:
            raise SpeechRecognitionError(f"Whisper详细识别失败: {str(e)}")
    
    def get_model_info(self) -> Dict[str, str]:
        """获取当前模型信息"""
        return {
            "model_name": self.model_name,
            "device": self.device,
            "language": self.language,
            **self.MODEL_INFO[self.model_name]
        }
    
    def cleanup(self):
        """清理模型资源"""
        if self.model is not None:
            del self.model
            self.model = None
            
            # 清理GPU缓存
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
    
    @staticmethod
    def list_available_models() -> Dict[str, Dict[str, str]]:
        """列出所有可用的模型"""
        return WhisperRecognizer.MODEL_INFO
    
    @staticmethod
    def check_system_requirements() -> Dict[str, Any]:
        """检查系统要求"""
        return {
            "torch_version": torch.__version__,
            "cuda_available": torch.cuda.is_available(),
            "cuda_version": torch.version.cuda if torch.cuda.is_available() else None,
            "device_count": torch.cuda.device_count() if torch.cuda.is_available() else 0,
            "whisper_available": True  # 如果能导入就是True
        }