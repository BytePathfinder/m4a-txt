"""
文件管理模块
"""

import os
from pathlib import Path
from typing import List, Optional
from .exceptions import FileOperationError


class FileManager:
    """文件管理器"""
    
    def __init__(self, output_directory: Optional[Path] = None):
        """
        初始化文件管理器
        
        Args:
            output_directory: 默认输出目录
        """
        self.supported_extensions = ['.m4a', '.mp4', '.aac']
        self.output_directory = output_directory or Path("output")
        self.ensure_output_directory()
    
    def ensure_output_directory(self):
        """确保输出目录存在"""
        try:
            self.output_directory.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            raise FileOperationError(f"无法创建输出目录 {self.output_directory}: {str(e)}")
    
    def find_m4a_files(self, directory: Path) -> List[Path]:
        """
        扫描目录中的M4A文件
        
        Args:
            directory: 目录路径
            
        Returns:
            M4A文件路径列表
            
        Raises:
            FileOperationError: 目录访问失败时抛出
        """
        if not directory.exists():
            raise FileOperationError(f"目录不存在: {directory}")
        
        if not directory.is_dir():
            raise FileOperationError(f"路径不是目录: {directory}")
        
        try:
            m4a_files = []
            
            # 递归搜索所有支持的音频文件
            for ext in self.supported_extensions:
                # 使用glob模式匹配文件
                pattern = f"**/*{ext}"
                files = list(directory.glob(pattern))
                m4a_files.extend(files)
            
            # 去重并排序
            m4a_files = list(set(m4a_files))
            m4a_files.sort()
            
            return m4a_files
            
        except Exception as e:
            raise FileOperationError(f"扫描目录失败 {directory}: {str(e)}")
    
    def find_single_file(self, file_path: Path) -> List[Path]:
        """
        处理单个文件路径
        
        Args:
            file_path: 文件路径
            
        Returns:
            包含单个文件的列表
            
        Raises:
            FileOperationError: 文件不存在或格式不支持时抛出
        """
        if not file_path.exists():
            raise FileOperationError(f"文件不存在: {file_path}")
        
        if not file_path.is_file():
            raise FileOperationError(f"路径不是文件: {file_path}")
        
        if file_path.suffix.lower() not in self.supported_extensions:
            raise FileOperationError(f"不支持的文件格式: {file_path.suffix}")
        
        return [file_path]
    
    def save_text_to_file(self, text: str, output_path: Path, overwrite: bool = False) -> bool:
        """
        保存文本到文件
        
        Args:
            text: 要保存的文本内容
            output_path: 输出文件路径
            overwrite: 是否覆盖已存在的文件
            
        Returns:
            保存是否成功
            
        Raises:
            FileOperationError: 文件保存失败时抛出
        """
        try:
            # 检查文件是否已存在
            if output_path.exists() and not overwrite:
                raise FileOperationError(f"文件已存在且不允许覆盖: {output_path}")
            
            # 确保输出目录存在
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 保存文本文件，使用UTF-8编码
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text)
            
            return True
            
        except Exception as e:
            raise FileOperationError(f"保存文件失败 {output_path}: {str(e)}")
    
    def generate_output_filename(self, input_path: Path, output_dir: Optional[Path] = None) -> Path:
        """
        生成输出文件名
        
        Args:
            input_path: 输入文件路径
            output_dir: 输出目录（可选）
            
        Returns:
            输出文件路径
        """
        # 使用指定的输出目录或默认输出目录
        target_dir = output_dir or self.output_directory
        
        # 生成输出文件名：原文件名（去除扩展名）+ .txt
        output_filename = input_path.stem + ".txt"
        output_path = target_dir / output_filename
        
        return output_path
    
    def check_file_exists(self, file_path: Path) -> bool:
        """
        检查文件是否存在
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件是否存在
        """
        return file_path.exists() and file_path.is_file()
    
    def get_file_info(self, file_path: Path) -> dict:
        """
        获取文件信息
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件信息字典
        """
        if not self.check_file_exists(file_path):
            return {}
        
        try:
            stat = file_path.stat()
            return {
                'name': file_path.name,
                'size': stat.st_size,
                'modified': stat.st_mtime,
                'extension': file_path.suffix.lower()
            }
        except Exception:
            return {}
    
    def cleanup_temp_files(self, temp_dir: Path):
        """
        清理临时文件
        
        Args:
            temp_dir: 临时目录路径
        """
        try:
            if temp_dir.exists() and temp_dir.is_dir():
                for file in temp_dir.glob("*"):
                    if file.is_file():
                        file.unlink()
        except Exception:
            pass  # 忽略清理错误
    
    def create_backup(self, file_path: Path) -> Optional[Path]:
        """
        创建文件备份
        
        Args:
            file_path: 要备份的文件路径
            
        Returns:
            备份文件路径，失败时返回None
        """
        try:
            if not self.check_file_exists(file_path):
                return None
            
            backup_path = file_path.with_suffix(file_path.suffix + '.backup')
            backup_path.write_bytes(file_path.read_bytes())
            return backup_path
            
        except Exception:
            return None