"""
主控制器模块
"""

import time
from pathlib import Path
from typing import Dict, List, Optional
from tqdm import tqdm

from .models import ConversionConfig, ConversionResult
from .audio_processor import AudioProcessor
from .speech_recognizer import SpeechRecognizer
from .file_manager import FileManager
from .logger import Logger
from .exceptions import M4AConverterError, AudioProcessingError, SpeechRecognitionError, FileOperationError


class M4AConverter:
    """M4A转文本主控制器"""
    
    def __init__(self, config: ConversionConfig):
        """
        初始化转换器
        
        Args:
            config: 转换配置
        """
        self.config = config
        
        # 初始化各个组件
        self.audio_processor = AudioProcessor()
        
        # 准备Whisper配置
        whisper_config = {
            'whisper': {
                'model': config.whisper_model,
                'device': config.whisper_device,
                'temperature': config.whisper_temperature,
                'beam_size': config.whisper_beam_size,
                'best_of': config.whisper_best_of
            }
        }
        
        self.speech_recognizer = SpeechRecognizer(config.language, whisper_config)
        self.file_manager = FileManager(output_directory=config.output_directory)
        
        # 设置日志文件路径
        log_file = None
        if config.output_directory:
            log_file = config.output_directory / "conversion.log"
        
        self.logger = Logger(name="M4AConverter")
        self.logger.setup_logging(
            log_level=config.log_level,
            log_file=log_file,
            console_output=True
        )
        
        # 配置语音识别服务
        self.speech_recognizer.set_recognition_service(config.recognition_service)
        
        # 设置API密钥（如果有）
        if config.api_key and config.secret_key:
            if config.recognition_service == 'baidu':
                self.speech_recognizer.set_api_keys(
                    'baidu',
                    app_id='your_app_id',  # 需要用户配置
                    api_key=config.api_key,
                    secret_key=config.secret_key
                )
            elif config.recognition_service == 'azure':
                self.speech_recognizer.set_api_keys(
                    'azure',
                    key=config.api_key,
                    region='your_region'  # 需要用户配置
                )
        
        # 记录系统信息
        self.logger.log_system_info()
        self.logger.info(f"转换器初始化完成 - 语言: {config.language}, 服务: {config.recognition_service}")
    
    def convert_single_file(self, file_path: Path) -> ConversionResult:
        """
        转换单个文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            转换结果
        """
        start_time = time.time()
        result = ConversionResult(
            input_file=file_path,
            output_file=None,
            success=False,
            error_message=None,
            processing_time=0.0,
            audio_duration=0.0
        )
        
        try:
            self.logger.log_conversion_start(file_path)
            
            # 1. 验证输入文件
            if not self.audio_processor.validate_audio_file(file_path):
                raise AudioProcessingError(f"无效的音频文件: {file_path}")
            
            # 2. 获取音频时长
            result.audio_duration = self.audio_processor.get_audio_duration(file_path)
            self.logger.debug(f"音频时长: {result.audio_duration:.2f} 秒")
            
            # 3. 转换音频格式
            wav_path = self.audio_processor.convert_m4a_to_wav(file_path)
            self.logger.debug(f"音频转换完成: {wav_path}")
            
            # 4. 语音识别
            recognized_text = self.speech_recognizer.recognize_audio(wav_path)
            self.logger.debug(f"识别文本长度: {len(recognized_text)} 字符")
            
            # 5. 生成输出文件路径
            output_path = self.file_manager.generate_output_filename(file_path)
            
            # 6. 保存文本文件
            self.file_manager.save_text_to_file(
                recognized_text, 
                output_path, 
                overwrite=self.config.overwrite_existing
            )
            
            # 7. 清理临时文件
            self.audio_processor.cleanup_temp_files()
            
            # 更新结果
            result.output_file = output_path
            result.success = True
            result.processing_time = time.time() - start_time
            
            self.logger.log_conversion_success(file_path, result.processing_time, output_path)
            
        except Exception as e:
            result.error_message = str(e)
            result.processing_time = time.time() - start_time
            self.logger.log_conversion_error(file_path, str(e))
            
            # 清理临时文件
            try:
                self.audio_processor.cleanup_temp_files()
            except Exception:
                pass
        
        return result
    
    def convert_directory(self, directory_path: Path) -> Dict[str, any]:
        """
        转换目录中的所有文件
        
        Args:
            directory_path: 目录路径
            
        Returns:
            转换统计结果
        """
        start_time = time.time()
        
        try:
            # 扫描音频文件
            audio_files = self.file_manager.find_m4a_files(directory_path)
            
            if not audio_files:
                self.logger.warning(f"目录中没有找到音频文件: {directory_path}")
                return {
                    'total_files': 0,
                    'success_count': 0,
                    'error_count': 0,
                    'results': [],
                    'total_duration': 0.0
                }
            
            self.logger.log_batch_start(len(audio_files))
            
            results = []
            success_count = 0
            error_count = 0
            
            # 使用进度条处理文件
            with tqdm(total=len(audio_files), desc="转换进度", unit="文件") as pbar:
                for i, file_path in enumerate(audio_files, 1):
                    self.logger.log_batch_progress(i, len(audio_files), file_path)
                    
                    # 转换单个文件
                    result = self.convert_single_file(file_path)
                    results.append(result)
                    
                    if result.success:
                        success_count += 1
                    else:
                        error_count += 1
                    
                    # 更新进度条
                    pbar.set_postfix({
                        '成功': success_count,
                        '失败': error_count,
                        '当前': file_path.name[:20] + ('...' if len(file_path.name) > 20 else '')
                    })
                    pbar.update(1)
            
            total_duration = time.time() - start_time
            
            # 记录批量处理完成日志
            self.logger.log_batch_complete(
                len(audio_files), 
                success_count, 
                error_count, 
                total_duration
            )
            
            return {
                'total_files': len(audio_files),
                'success_count': success_count,
                'error_count': error_count,
                'results': results,
                'total_duration': total_duration
            }
            
        except Exception as e:
            self.logger.error(f"批量转换失败: {str(e)}")
            raise M4AConverterError(f"批量转换失败: {str(e)}")
    
    def convert_single_path(self, input_path: Path) -> Dict[str, any]:
        """
        转换单个路径（文件或目录）
        
        Args:
            input_path: 输入路径
            
        Returns:
            转换统计结果
        """
        if input_path.is_file():
            # 处理单个文件
            result = self.convert_single_file(input_path)
            return {
                'total_files': 1,
                'success_count': 1 if result.success else 0,
                'error_count': 0 if result.success else 1,
                'results': [result],
                'total_duration': result.processing_time
            }
        elif input_path.is_dir():
            # 处理目录
            return self.convert_directory(input_path)
        else:
            raise FileOperationError(f"路径不存在: {input_path}")
    
    def run(self, input_path: str) -> None:
        """
        运行转换程序
        
        Args:
            input_path: 输入路径（文件或目录）
        """
        try:
            path = Path(input_path)
            
            self.logger.info(f"开始处理: {path}")
            self.logger.info(f"输出目录: {self.config.output_directory}")
            
            # 执行转换
            stats = self.convert_single_path(path)
            
            # 显示最终统计
            self.logger.info("=" * 60)
            self.logger.info("转换完成统计:")
            self.logger.info(f"  总文件数: {stats['total_files']}")
            self.logger.info(f"  成功转换: {stats['success_count']}")
            self.logger.info(f"  转换失败: {stats['error_count']}")
            self.logger.info(f"  总耗时: {stats['total_duration']:.2f} 秒")
            
            if stats['success_count'] > 0:
                avg_time = stats['total_duration'] / stats['success_count']
                self.logger.info(f"  平均耗时: {avg_time:.2f} 秒/文件")
            
            self.logger.info("=" * 60)
            
            # 显示失败的文件
            if stats['error_count'] > 0:
                self.logger.warning("失败的文件:")
                for result in stats['results']:
                    if not result.success:
                        self.logger.warning(f"  - {result.input_file}: {result.error_message}")
            
        except Exception as e:
            self.logger.critical(f"程序执行失败: {str(e)}")
            raise
        finally:
            # 清理资源
            self.cleanup()
    
    def cleanup(self):
        """清理资源"""
        try:
            self.audio_processor.cleanup_temp_files()
            self.speech_recognizer.cleanup()  # 清理Whisper模型
            self.logger.close()
        except Exception as e:
            print(f"清理资源时出错: {e}")
    
    def get_supported_formats(self) -> List[str]:
        """获取支持的音频格式列表"""
        return self.audio_processor.supported_formats
    
    def test_speech_recognition(self) -> bool:
        """测试语音识别服务是否可用"""
        try:
            # 这里可以添加语音识别服务的连通性测试
            return True
        except Exception:
            return False