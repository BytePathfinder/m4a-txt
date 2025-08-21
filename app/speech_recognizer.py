"""
语音识别模块
"""

import os
from pathlib import Path
from typing import Optional
from .exceptions import SpeechRecognitionError
from .whisper_recognizer import WhisperRecognizer

try:
    import speech_recognition as sr
except ImportError:
    raise ImportError("请安装speech_recognition库: pip install SpeechRecognition")


class SpeechRecognizer:
    """语音识别器"""
    
    def __init__(self, language: str = "zh-CN", config: Optional[dict] = None):
        """
        初始化语音识别器
        
        Args:
            language: 识别语言，默认为中文
            config: 配置字典，包含Whisper等参数
        """
        self.language = language
        self.service = "whisper"  # 默认使用Whisper离线识别
        self.config = config or {}
        
        # 初始化Whisper识别器
        self.whisper_recognizer = None
        
        # 初始化传统识别器（作为备选）
        self.recognizer = sr.Recognizer()
        
        # 配置识别参数
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8
        
        # API密钥配置
        self.api_keys = {
            'baidu': {
                'app_id': None,
                'api_key': None,
                'secret_key': None
            },
            'azure': {
                'key': None,
                'region': None
            }
        }
    
    def set_recognition_service(self, service: str):
        """
        设置识别服务
        
        Args:
            service: 识别服务名称 (google, baidu, azure)
        """
        supported_services = ['whisper', 'google', 'baidu', 'azure']
        if service not in supported_services:
            raise SpeechRecognitionError(f"不支持的识别服务: {service}，支持的服务: {supported_services}")
        self.service = service
    
    def set_api_keys(self, service: str, **kwargs):
        """
        设置API密钥
        
        Args:
            service: 服务名称
            **kwargs: API密钥参数
        """
        if service == 'baidu':
            self.api_keys['baidu'].update(kwargs)
        elif service == 'azure':
            self.api_keys['azure'].update(kwargs)
    
    def recognize_audio(self, audio_path: Path) -> str:
        """
        执行语音识别转换
        
        Args:
            audio_path: 音频文件路径
            
        Returns:
            识别出的文本内容
            
        Raises:
            SpeechRecognitionError: 识别失败时抛出
        """
        if not audio_path.exists():
            raise SpeechRecognitionError(f"音频文件不存在: {audio_path}")
        
        try:
            # 根据服务类型进行识别
            if self.service == 'whisper':
                return self._recognize_with_whisper(audio_path)
            else:
                # 传统在线服务需要先加载音频数据
                with sr.AudioFile(str(audio_path)) as source:
                    # 调整环境噪音
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
                    # 录制音频数据
                    audio_data = self.recognizer.record(source)
                
                if self.service == 'google':
                    return self._recognize_with_google(audio_data)
                elif self.service == 'baidu':
                    return self._recognize_with_baidu(audio_data)
                elif self.service == 'azure':
                    return self._recognize_with_azure(audio_data)
                else:
                    raise SpeechRecognitionError(f"未实现的识别服务: {self.service}")
                
        except sr.UnknownValueError:
            raise SpeechRecognitionError("无法识别音频内容，可能是音频质量问题或语音不清晰")
        except sr.RequestError as e:
            raise SpeechRecognitionError(f"识别服务请求失败: {str(e)}")
        except Exception as e:
            if isinstance(e, SpeechRecognitionError):
                raise
            raise SpeechRecognitionError(f"语音识别过程中发生错误: {str(e)}")
    
    def _recognize_with_whisper(self, audio_path: Path) -> str:
        """
        使用Whisper离线语音识别服务
        
        Args:
            audio_path: 音频文件路径
            
        Returns:
            识别结果文本
        """
        try:
            # 初始化Whisper识别器（如果还没有）
            if self.whisper_recognizer is None:
                whisper_config = self.config.get('whisper', {})
                self.whisper_recognizer = WhisperRecognizer(
                    model_name=whisper_config.get('model', 'base'),
                    device=whisper_config.get('device', 'auto'),
                    language=self.language
                )
            
            # 执行识别
            result = self.whisper_recognizer.recognize_audio(
                audio_path,
                temperature=self.config.get('whisper', {}).get('temperature', 0.0),
                beam_size=self.config.get('whisper', {}).get('beam_size', 5),
                best_of=self.config.get('whisper', {}).get('best_of', 5)
            )
            
            return result if result else ""
            
        except Exception as e:
            raise SpeechRecognitionError(f"Whisper离线识别失败: {str(e)}")
    
    def _recognize_with_google(self, audio_data) -> str:
        """
        使用Google语音识别服务
        
        Args:
            audio_data: 音频数据
            
        Returns:
            识别结果文本
        """
        try:
            # Google语音识别支持免费使用，但有限制
            result = self.recognizer.recognize_google(
                audio_data, 
                language=self.language,
                show_all=False
            )
            return result if result else ""
        except Exception as e:
            raise SpeechRecognitionError(f"Google语音识别失败: {str(e)}")
    
    def _recognize_with_baidu(self, audio_data) -> str:
        """
        使用百度语音识别服务（通过第三方库）
        
        Args:
            audio_data: 音频数据
            
        Returns:
            识别结果文本
        """
        # 注意：当前版本的speech_recognition库可能不支持百度API
        # 这里提供一个备用实现，使用Google服务作为替代
        try:
            # 尝试使用百度API（如果有第三方库支持）
            baidu_config = self.api_keys['baidu']
            if not all([baidu_config['app_id'], baidu_config['api_key'], baidu_config['secret_key']]):
                # 如果没有配置百度API，回退到Google服务
                return self._recognize_with_google(audio_data)
            
            # 这里可以集成百度语音识别SDK
            # 目前作为示例，使用Google服务作为替代
            return self._recognize_with_google(audio_data)
            
        except Exception as e:
            raise SpeechRecognitionError(f"百度语音识别失败，尝试使用Google服务: {str(e)}")
    
    def _recognize_with_azure(self, audio_data) -> str:
        """
        使用Azure语音识别服务
        
        Args:
            audio_data: 音频数据
            
        Returns:
            识别结果文本
        """
        azure_config = self.api_keys['azure']
        if not all([azure_config['key'], azure_config['region']]):
            raise SpeechRecognitionError("Azure语音识别需要配置key和region")
        
        try:
            result = self.recognizer.recognize_azure(
                audio_data,
                key=azure_config['key'],
                region=azure_config['region'],
                language=self.language
            )
            return result if result else ""
        except Exception as e:
            raise SpeechRecognitionError(f"Azure语音识别失败: {str(e)}")
    
    def test_microphone(self) -> bool:
        """
        测试麦克风是否可用（用于调试）
        
        Returns:
            麦克风是否可用
        """
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            return True
        except Exception:
            return False
    
    def get_whisper_info(self) -> dict:
        """
        获取Whisper模型信息
        
        Returns:
            Whisper模型信息字典
        """
        if self.whisper_recognizer is None:
            return {"status": "未初始化"}
        
        return self.whisper_recognizer.get_model_info()
    
    def cleanup(self):
        """清理资源"""
        if self.whisper_recognizer is not None:
            self.whisper_recognizer.cleanup()
            self.whisper_recognizer = None