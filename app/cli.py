"""
命令行接口模块
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from .models import ConversionConfig
from .converter import M4AConverter
from .exceptions import M4AConverterError


def create_parser() -> argparse.ArgumentParser:
    """
    创建命令行参数解析器
    
    Returns:
        配置好的参数解析器
    """
    parser = argparse.ArgumentParser(
        prog='m4a-converter',
        description='M4A音频文件转文本工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  %(prog)s input.m4a                          # 转换单个文件
  %(prog)s /path/to/audio/                    # 转换目录中的所有音频文件
  %(prog)s input.m4a -o /path/to/output/      # 指定输出目录
  %(prog)s input.m4a -l en-US                # 指定识别语言为英语
  %(prog)s input.m4a -s baidu --api-key KEY  # 使用百度语音识别服务
  %(prog)s input.m4a --config config.yaml    # 使用配置文件

支持的音频格式: M4A, MP4, AAC
支持的语音识别服务: Google (默认), Baidu, Azure
        """
    )
    
    # 必需参数
    parser.add_argument(
        'input',
        nargs='?',  # 使input参数可选
        help='输入文件或目录路径'
    )
    
    # 可选参数
    parser.add_argument(
        '-o', '--output',
        type=str,
        help='输出目录路径 (默认: ./output)'
    )
    
    parser.add_argument(
        '-l', '--language',
        type=str,
        default='zh-CN',
        help='识别语言代码 (默认: zh-CN)'
    )
    
    parser.add_argument(
        '-s', '--service',
        type=str,
        choices=['whisper', 'google', 'baidu', 'azure'],
        default='whisper',
        help='语音识别服务 (默认: whisper 离线识别)'
    )
    
    parser.add_argument(
        '--api-key',
        type=str,
        help='API密钥 (百度/Azure服务需要)'
    )
    
    parser.add_argument(
        '--secret-key',
        type=str,
        help='Secret密钥 (百度服务需要)'
    )
    
    parser.add_argument(
        '--overwrite',
        action='store_true',
        help='覆盖已存在的输出文件'
    )
    
    parser.add_argument(
        '--log-level',
        type=str,
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
        default='INFO',
        help='日志级别 (默认: INFO)'
    )
    
    parser.add_argument(
        '--config',
        type=str,
        help='配置文件路径 (YAML格式)'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version='%(prog)s 1.0.0'
    )
    
    # Whisper特定参数
    parser.add_argument(
        '--whisper-model',
        type=str,
        choices=['tiny', 'base', 'small', 'medium', 'large'],
        default='base',
        help='Whisper模型大小 (默认: base)'
    )
    
    parser.add_argument(
        '--whisper-device',
        type=str,
        choices=['auto', 'cpu', 'cuda'],
        default='auto',
        help='Whisper运行设备 (默认: auto)'
    )
    
    parser.add_argument(
        '--test',
        action='store_true',
        help='测试语音识别服务连接'
    )
    
    parser.add_argument(
        '--formats',
        action='store_true',
        help='显示支持的音频格式'
    )
    
    parser.add_argument(
        '--whisper-info',
        action='store_true',
        help='显示Whisper模型信息'
    )
    
    parser.add_argument(
        '--list-models',
        action='store_true',
        help='列出可用的Whisper模型'
    )
    
    return parser


def load_config_file(config_path: str) -> dict:
    """
    加载YAML配置文件
    
    Args:
        config_path: 配置文件路径
        
    Returns:
        配置字典
        
    Raises:
        FileNotFoundError: 配置文件不存在
        yaml.YAMLError: YAML格式错误
    """
    try:
        import yaml
    except ImportError:
        raise ImportError("需要安装PyYAML库来支持配置文件: pip install PyYAML")
    
    config_file = Path(config_path)
    if not config_file.exists():
        raise FileNotFoundError(f"配置文件不存在: {config_path}")
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f) or {}
    except yaml.YAMLError as e:
        raise ValueError(f"配置文件格式错误: {e}")


def merge_config(args: argparse.Namespace, file_config: Optional[dict] = None) -> ConversionConfig:
    """
    合并命令行参数和配置文件
    
    Args:
        args: 命令行参数
        file_config: 配置文件内容
        
    Returns:
        合并后的配置对象
    """
    # 创建解析器来获取默认值
    parser = create_parser()
    defaults = parser.parse_args(['dummy_input'])  # 获取默认值
    
    # 默认配置
    config_dict = {
        'language': 'zh-CN',
        'recognition_service': 'whisper',
        'output_directory': Path('./output'),
        'overwrite_existing': False,
        'log_level': 'INFO',
        'api_key': None,
        'secret_key': None,
        # Whisper默认配置
        'whisper_model': 'base',
        'whisper_device': 'auto',
        'whisper_temperature': 0.0,
        'whisper_beam_size': 5,
        'whisper_best_of': 5
    }
    
    # 应用配置文件
    if file_config:
        # 处理嵌套配置
        if 'recognition' in file_config:
            recognition_config = file_config['recognition']
            if 'language' in recognition_config:
                config_dict['language'] = recognition_config['language']
            if 'service' in recognition_config:
                config_dict['recognition_service'] = recognition_config['service']
            if 'api_key' in recognition_config:
                config_dict['api_key'] = recognition_config['api_key']
            if 'secret_key' in recognition_config:
                config_dict['secret_key'] = recognition_config['secret_key']
        
        if 'output' in file_config:
            output_config = file_config['output']
            if 'directory' in output_config:
                config_dict['output_directory'] = Path(output_config['directory'])
            if 'overwrite_existing' in output_config:
                config_dict['overwrite_existing'] = output_config['overwrite_existing']
        
        if 'logging' in file_config:
            logging_config = file_config['logging']
            if 'level' in logging_config:
                config_dict['log_level'] = logging_config['level']
        
        # 处理Whisper配置
        if 'whisper' in file_config:
            whisper_config = file_config['whisper']
            if 'model' in whisper_config:
                config_dict['whisper_model'] = whisper_config['model']
            if 'device' in whisper_config:
                config_dict['whisper_device'] = whisper_config['device']
            if 'temperature' in whisper_config:
                config_dict['whisper_temperature'] = whisper_config['temperature']
            if 'beam_size' in whisper_config:
                config_dict['whisper_beam_size'] = whisper_config['beam_size']
            if 'best_of' in whisper_config:
                config_dict['whisper_best_of'] = whisper_config['best_of']
    
    # 应用命令行参数（优先级最高）
    # 只有当参数不是默认值时才覆盖
    if hasattr(args, 'output') and args.output:
        config_dict['output_directory'] = Path(args.output)
    if hasattr(args, 'language') and args.language != defaults.language:
        config_dict['language'] = args.language
    if hasattr(args, 'service') and args.service != defaults.service:
        config_dict['recognition_service'] = args.service
    if hasattr(args, 'api_key') and args.api_key:
        config_dict['api_key'] = args.api_key
    if hasattr(args, 'secret_key') and args.secret_key:
        config_dict['secret_key'] = args.secret_key
    if hasattr(args, 'overwrite') and args.overwrite != defaults.overwrite:
        config_dict['overwrite_existing'] = args.overwrite
    if hasattr(args, 'log_level') and args.log_level != defaults.log_level:
        config_dict['log_level'] = args.log_level
    
    # Whisper参数
    if hasattr(args, 'whisper_model') and args.whisper_model != defaults.whisper_model:
        config_dict['whisper_model'] = args.whisper_model
    if hasattr(args, 'whisper_device') and args.whisper_device != defaults.whisper_device:
        config_dict['whisper_device'] = args.whisper_device
    
    return ConversionConfig(**config_dict)


def validate_config(config: ConversionConfig) -> None:
    """
    验证配置的有效性
    
    Args:
        config: 配置对象
        
    Raises:
        ValueError: 配置无效
    """
    # 验证语音识别服务配置
    if config.recognition_service == 'baidu':
        if not config.api_key or not config.secret_key:
            raise ValueError("百度语音识别服务需要配置api_key和secret_key")
    
    elif config.recognition_service == 'azure':
        if not config.api_key:
            raise ValueError("Azure语音识别服务需要配置api_key")
    
    # 验证语言代码格式
    if not config.language or len(config.language) < 2:
        raise ValueError(f"无效的语言代码: {config.language}")


def show_formats():
    """显示支持的音频格式"""
    print("支持的音频格式:")
    print("  - M4A (.m4a)")
    print("  - MP4 (.mp4)")
    print("  - AAC (.aac)")
    print("\n注意: 需要安装ffmpeg来处理这些格式")


def show_whisper_models():
    """显示可用的Whisper模型"""
    try:
        from .whisper_recognizer import WhisperRecognizer
        
        print("可用的Whisper模型:")
        print("-" * 60)
        print(f"{'模型':8} | {'大小':8} | {'速度':8} | {'准确率'}")
        print("-" * 60)
        
        models = WhisperRecognizer.list_available_models()
        for model_name, info in models.items():
            print(f"{model_name:8} | {info['size']:8} | {info['speed']:8} | {info['accuracy']}")
        
        print("-" * 60)
        print("推荐:")
        print("  - tiny:   快速处理，准确率较低")
        print("  - base:   平衡选择，适合大多数场景")
        print("  - small:  更高准确率，处理时间较长")
        print("  - medium: 高准确率，需要更多资源")
        print("  - large:  最高准确率，资源消耗最大")
        
    except ImportError:
        print("❌ Whisper未安装，请运行: pip install openai-whisper")
    except Exception as e:
        print(f"❌ 获取Whisper模型信息失败: {e}")


def show_whisper_info():
    """显示Whisper模型信息"""
    try:
        from .whisper_recognizer import WhisperRecognizer
        
        print("Whisper离线语音识别模型信息:")
        print("=" * 50)
        
        models = WhisperRecognizer.list_available_models()
        for model_name, info in models.items():
            print(f"模型: {model_name}")
            print(f"  大小: {info['size']}")
            print(f"  速度: {info['speed']}")
            print(f"  准确率: {info['accuracy']}")
            print()
        
        # 显示系统要求
        sys_info = WhisperRecognizer.check_system_requirements()
        print("系统信息:")
        print(f"  PyTorch版本: {sys_info['torch_version']}")
        print(f"  CUDA可用: {'是' if sys_info['cuda_available'] else '否'}")
        if sys_info['cuda_available']:
            print(f"  CUDA版本: {sys_info['cuda_version']}")
            print(f"  GPU数量: {sys_info['device_count']}")
        
        print("\n推荐配置:")
        print("  - 日常使用: base模型 (平衡速度和准确率)")
        print("  - 高准确率: small或medium模型")
        print("  - 资源受限: tiny模型")
        print("  - 有GPU: 自动使用CUDA加速")
        
    except ImportError:
        print("❌ Whisper未安装，请运行: pip install openai-whisper")
    except Exception as e:
        print(f"❌ 获取Whisper信息失败: {e}")


def test_service(config: ConversionConfig) -> bool:
    """
    测试语音识别服务
    
    Args:
        config: 配置对象
        
    Returns:
        测试是否成功
    """
    try:
        converter = M4AConverter(config)
        result = converter.test_speech_recognition()
        converter.cleanup()
        return result
    except Exception as e:
        print(f"服务测试失败: {e}")
        return False


def main():
    """主函数"""
    parser = create_parser()
    args = parser.parse_args()
    
    try:
        # 处理特殊命令
        if args.formats:
            show_formats()
            return 0
        
        if args.list_models:
            show_whisper_models()
            return 0
        
        if args.whisper_info:
            show_whisper_info()
            return 0
        
        # 加载配置文件
        file_config = None
        if args.config:
            try:
                file_config = load_config_file(args.config)
                print(f"已加载配置文件: {args.config}")
            except Exception as e:
                print(f"加载配置文件失败: {e}", file=sys.stderr)
                return 1
        
        # 合并配置
        config = merge_config(args, file_config)
        
        # 验证配置
        validate_config(config)
        
        # 测试服务
        if args.test:
            print(f"测试语音识别服务: {config.recognition_service}")
            if test_service(config):
                print("✓ 服务连接正常")
                return 0
            else:
                print("✗ 服务连接失败")
                return 1
        
        # 检查是否提供了输入参数
        if not args.input:
            print("错误: 需要提供输入文件或目录路径", file=sys.stderr)
            parser.print_help()
            return 1
        
        # 验证输入路径
        input_path = Path(args.input)
        if not input_path.exists():
            print(f"错误: 输入路径不存在: {input_path}", file=sys.stderr)
            return 1
        
        # 创建转换器并运行
        print(f"M4A转文本工具 v1.0.0")
        print(f"输入: {input_path}")
        print(f"输出: {config.output_directory}")
        print(f"语言: {config.language}")
        print(f"服务: {config.recognition_service}")
        print("-" * 50)
        
        converter = M4AConverter(config)
        converter.run(str(input_path))
        
        return 0
        
    except KeyboardInterrupt:
        print("\n用户中断操作")
        return 130
    except M4AConverterError as e:
        print(f"转换错误: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"未知错误: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())