"""
日志记录模块
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional


class Logger:
    """日志记录器"""
    
    def __init__(self, name: str = "M4AConverter"):
        """
        初始化日志记录器
        
        Args:
            name: 日志记录器名称
        """
        self.name = name
        self.logger = logging.getLogger(name)
        self.log_file = None
        self.console_handler = None
        self.file_handler = None
        
        # 防止重复添加处理器
        if not self.logger.handlers:
            self.setup_logging()
    
    def setup_logging(self, log_level: str = "INFO", log_file: Optional[Path] = None, 
                     console_output: bool = True):
        """
        配置日志系统
        
        Args:
            log_level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            log_file: 日志文件路径（可选）
            console_output: 是否输出到控制台
        """
        # 设置日志级别
        level = getattr(logging, log_level.upper(), logging.INFO)
        self.logger.setLevel(level)
        
        # 清除现有处理器
        self.logger.handlers.clear()
        
        # 创建格式化器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 控制台处理器
        if console_output:
            self.console_handler = logging.StreamHandler(sys.stdout)
            self.console_handler.setLevel(level)
            self.console_handler.setFormatter(formatter)
            self.logger.addHandler(self.console_handler)
        
        # 文件处理器
        if log_file:
            self.log_file = log_file
            # 确保日志文件目录存在
            log_file.parent.mkdir(parents=True, exist_ok=True)
            
            self.file_handler = logging.FileHandler(log_file, encoding='utf-8')
            self.file_handler.setLevel(level)
            self.file_handler.setFormatter(formatter)
            self.logger.addHandler(self.file_handler)
        
        # 防止日志传播到根记录器
        self.logger.propagate = False
    
    def log_conversion_start(self, file_path: Path):
        """
        记录转换开始日志
        
        Args:
            file_path: 文件路径
        """
        self.logger.info(f"开始转换文件: {file_path}")
        self.logger.debug(f"文件大小: {file_path.stat().st_size if file_path.exists() else 'unknown'} 字节")
    
    def log_conversion_success(self, file_path: Path, duration: float, output_path: Optional[Path] = None):
        """
        记录转换成功日志
        
        Args:
            file_path: 输入文件路径
            duration: 处理时长（秒）
            output_path: 输出文件路径（可选）
        """
        self.logger.info(f"转换成功: {file_path} -> {output_path or 'N/A'}")
        self.logger.info(f"处理时长: {duration:.2f} 秒")
        
        if output_path and output_path.exists():
            self.logger.debug(f"输出文件大小: {output_path.stat().st_size} 字节")
    
    def log_conversion_error(self, file_path: Path, error: str):
        """
        记录转换错误日志
        
        Args:
            file_path: 文件路径
            error: 错误信息
        """
        self.logger.error(f"转换失败: {file_path}")
        self.logger.error(f"错误信息: {error}")
    
    def log_batch_start(self, total_files: int):
        """
        记录批量处理开始日志
        
        Args:
            total_files: 总文件数
        """
        self.logger.info(f"开始批量处理，共 {total_files} 个文件")
    
    def log_batch_progress(self, current: int, total: int, file_path: Path):
        """
        记录批量处理进度日志
        
        Args:
            current: 当前处理的文件序号
            total: 总文件数
            file_path: 当前处理的文件路径
        """
        progress = (current / total) * 100
        self.logger.info(f"进度: {current}/{total} ({progress:.1f}%) - 处理: {file_path.name}")
    
    def log_batch_complete(self, total_files: int, success_count: int, error_count: int, total_duration: float):
        """
        记录批量处理完成日志
        
        Args:
            total_files: 总文件数
            success_count: 成功处理的文件数
            error_count: 失败的文件数
            total_duration: 总处理时长
        """
        self.logger.info("=" * 50)
        self.logger.info("批量处理完成")
        self.logger.info(f"总文件数: {total_files}")
        self.logger.info(f"成功: {success_count}")
        self.logger.info(f"失败: {error_count}")
        self.logger.info(f"总耗时: {total_duration:.2f} 秒")
        self.logger.info("=" * 50)
    
    def log_system_info(self):
        """记录系统信息"""
        import platform
        import psutil
        
        self.logger.info("系统信息:")
        self.logger.info(f"  操作系统: {platform.system()} {platform.release()}")
        self.logger.info(f"  Python版本: {platform.python_version()}")
        self.logger.info(f"  CPU核心数: {psutil.cpu_count()}")
        self.logger.info(f"  内存: {psutil.virtual_memory().total / (1024**3):.1f} GB")
    
    def debug(self, message: str):
        """记录调试信息"""
        self.logger.debug(message)
    
    def info(self, message: str):
        """记录信息"""
        self.logger.info(message)
    
    def warning(self, message: str):
        """记录警告"""
        self.logger.warning(message)
    
    def error(self, message: str):
        """记录错误"""
        self.logger.error(message)
    
    def critical(self, message: str):
        """记录严重错误"""
        self.logger.critical(message)
    
    def close(self):
        """关闭日志记录器"""
        if self.file_handler:
            self.file_handler.close()
            self.logger.removeHandler(self.file_handler)
        
        if self.console_handler:
            self.logger.removeHandler(self.console_handler)