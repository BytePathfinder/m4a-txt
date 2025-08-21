"""
音频处理模块
"""

import os
from pathlib import Path
from typing import Optional
from .exceptions import AudioProcessingError

try:
    from pydub import AudioSegment
    from pydub.exceptions import CouldntDecodeError
except ImportError:
    raise ImportError("请安装pydub库: pip install pydub")


class AudioProcessor:
    """音频处理器"""
    
    def __init__(self):
        """初始化音频处理器"""
        self.supported_formats = ['.m4a', '.mp4', '.aac']
        self.temp_dir = Path("temp_audio")
        self.temp_dir.mkdir(exist_ok=True)
    
    def validate_audio_file(self, file_path: Path) -> bool:
        """
        验证音频文件的有效性
        
        Args:
            file_path: 音频文件路径
            
        Returns:
            文件是否有效
        """
        if not file_path.exists():
            return False
        
        if file_path.suffix.lower() not in self.supported_formats:
            return False
        
        try:
            # 尝试加载音频文件来验证其有效性
            AudioSegment.from_file(str(file_path))
            return True
        except (CouldntDecodeError, Exception):
            return False
    
    def get_audio_duration(self, file_path: Path) -> float:
        """
        获取音频文件时长
        
        Args:
            file_path: 音频文件路径
            
        Returns:
            音频时长（秒）
            
        Raises:
            AudioProcessingError: 获取时长失败时抛出
        """
        try:
            if not self.validate_audio_file(file_path):
                raise AudioProcessingError(f"无效的音频文件: {file_path}")
            
            audio = AudioSegment.from_file(str(file_path))
            return len(audio) / 1000.0  # 转换为秒
        except Exception as e:
            raise AudioProcessingError(f"获取音频时长失败: {str(e)}")
    
    def convert_m4a_to_wav(self, m4a_path: Path) -> Path:
        """
        将M4A文件转换为WAV格式
        
        Args:
            m4a_path: M4A文件路径
            
        Returns:
            转换后的WAV文件路径
            
        Raises:
            AudioProcessingError: 音频转换失败时抛出
        """
        try:
            if not self.validate_audio_file(m4a_path):
                raise AudioProcessingError(f"无效的M4A文件: {m4a_path}")
            
            # 生成输出文件路径
            wav_filename = m4a_path.stem + ".wav"
            wav_path = self.temp_dir / wav_filename
            
            # 加载M4A文件
            audio = AudioSegment.from_file(str(m4a_path))
            
            # 转换为WAV格式，设置适合语音识别的参数
            audio = audio.set_frame_rate(16000)  # 16kHz采样率
            audio = audio.set_channels(1)        # 单声道
            audio = audio.set_sample_width(2)    # 16位深度
            
            # 导出为WAV文件
            audio.export(str(wav_path), format="wav")
            
            return wav_path
            
        except Exception as e:
            raise AudioProcessingError(f"M4A转WAV失败: {str(e)}")
    
    def cleanup_temp_files(self):
        """清理临时文件"""
        try:
            if self.temp_dir.exists():
                for file in self.temp_dir.glob("*.wav"):
                    file.unlink()
        except Exception:
            pass  # 忽略清理错误