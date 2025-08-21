"""
异常类定义
"""


class M4AConverterError(Exception):
    """基础异常类"""
    pass


class AudioProcessingError(M4AConverterError):
    """音频处理相关错误"""
    pass


class SpeechRecognitionError(M4AConverterError):
    """语音识别相关错误"""
    pass


class FileOperationError(M4AConverterError):
    """文件操作相关错误"""
    pass


class ConfigurationError(M4AConverterError):
    """配置相关错误"""
    pass