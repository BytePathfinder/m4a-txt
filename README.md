# 🎵 M4A转文本转换器

基于OpenAI Whisper的隐私保护离线语音识别工具。

## 🔒 隐私保护
- ✅ **100%离线处理** - 数据不上传服务器
- ✅ **无API密钥** - 完全离线运行
- ✅ **无使用限制** - 无限处理音频文件

## ✨ 核心功能
- 🎵 支持M4A、MP4、AAC格式
- 🌍 支持99种语言识别
- 🤖 基于OpenAI Whisper AI技术
- 📁 支持单文件和批量处理
- ⚙️ 灵活配置和实时进度显示

## 🚀 快速开始

### 安装
```bash
pip install -r requirements.txt
python main.py your_audio.m4a
```

### 系统要求
- Python 3.8+
- FFmpeg（音频处理）

### FFmpeg安装
**Windows**: 下载并添加到PATH  
**macOS**: `brew install ffmpeg`  
**Linux**: `sudo apt install ffmpeg`

## 🎯 使用示例

### 基础使用
```bash
# 转换单个文件
python main.py recording.m4a

# 批量转换目录
python main.py /path/to/audio/

# 指定输出目录
python main.py audio.m4a -o /output/
```

### 模型选择
```bash
# 查看模型
python main.py --list-models

# 推荐日常使用
python main.py audio.m4a --whisper-model base

# 高精度需求
python main.py audio.m4a --whisper-model small
```

### GPU加速
```bash
python main.py audio.m4a --whisper-device cuda
```

## 📊 模型对比
| 模型 | 大小 | 速度 | 准确率 |
|------|------|------|--------|
| tiny | 39MB | ⚡⚡⚡⚡⚡ | ⭐⭐ |
| base | 74MB | ⚡⚡⚡⚡ | ⭐⭐⭐ |
| small | 244MB | ⚡⚡⚡ | ⭐⭐⭐⭐ |

## 🆘 帮助
```bash
python main.py --help
```

## 📄 许可证
MIT License