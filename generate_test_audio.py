#!/usr/bin/env python3
"""
生成测试用的60秒M4A音频文件
使用语音合成技术创建包含中文内容的测试音频
"""

import numpy as np
import tempfile
import os
from scipy.io import wavfile
import subprocess
import sys

def text_to_speech(text, output_file, duration=60):
    """
    使用系统TTS生成语音文件
    如果系统支持，使用edge-tts或其他TTS工具
    """
    try:
        # 尝试使用edge-tts (需要先安装: pip install edge-tts)
        import edge_tts
        import asyncio
        
        async def generate():
            # 中文女声
            voice = "zh-CN-XiaoxiaoNeural"
            
            # 生成语速，确保60秒内容
            rate = "+0%"  # 正常语速
            
            communicate = edge_tts.Communicate(text, voice, rate=rate)
            await communicate.save(output_file)
            
        asyncio.run(generate())
        print(f"✅ 已生成测试音频: {output_file}")
        
    except ImportError:
        print("⚠️  edge-tts未安装，尝试使用其他方法...")
        try:
            # 生成简单的合成音作为备选
            generate_synthetic_audio(output_file, duration)
        except Exception as e:
            print(f"❌ 生成音频失败: {e}")
            print("💡 请安装edge-tts: pip install edge-tts")
            
    except Exception as e:
        print(f"❌ TTS生成失败: {e}")
        # 生成简单的合成音
        generate_synthetic_audio(output_file, duration)

def generate_synthetic_audio(output_file, duration=60):
    """
    生成简单的合成音频作为测试文件
    """
    # 音频参数
    sample_rate = 16000  # 16kHz
    duration_sec = duration
    
    # 生成时间轴
    t = np.linspace(0, duration_sec, int(sample_rate * duration_sec))
    
    # 生成中文语音模拟信号 (使用多个频率模拟人声)
    # 基础频率 (模拟男声)
    f0 = 150  # 基频
    
    # 创建模拟语音信号
    signal = np.sin(2 * np.pi * f0 * t)
    
    # 添加谐波 (模拟人声特征)
    for harmonic in [2, 3, 4]:
        amplitude = 1.0 / harmonic
        signal += amplitude * np.sin(2 * np.pi * f0 * harmonic * t)
    
    # 添加调制 (模拟语调变化)
    modulation = 0.5 * np.sin(2 * np.pi * 5 * t)  # 5Hz语调变化
    signal *= (1 + modulation)
    
    # 添加一些噪声
    noise = 0.1 * np.random.normal(0, 1, len(signal))
    signal += noise
    
    # 归一化到16位整数范围
    signal = signal / np.max(np.abs(signal)) * 0.8
    audio_data = (signal * 32767).astype(np.int16)
    
    # 先生成WAV文件
    wav_file = output_file.replace('.m4a', '.wav')
    wavfile.write(wav_file, sample_rate, audio_data)
    
    # 转换为M4A格式
    convert_wav_to_m4a(wav_file, output_file)
    
    # 清理临时WAV文件
    if os.path.exists(wav_file):
        os.remove(wav_file)
    
    print(f"✅ 已生成合成测试音频: {output_file}")

def convert_wav_to_m4a(wav_file, m4a_file):
    """
    使用ffmpeg将WAV转换为M4A格式
    """
    try:
        # 检查ffmpeg是否可用
        result = subprocess.run(['ffmpeg', '-version'], 
                                capture_output=True, text=True)
        if result.returncode != 0:
            raise Exception("FFmpeg不可用")
            
        # 使用ffmpeg转换格式
        cmd = [
            'ffmpeg', '-i', wav_file, '-c:a', 'aac', '-b:a', '128k',
            '-y', m4a_file
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"⚠️ 转换警告: {result.stderr}")
            
    except FileNotFoundError:
        print("❌ 未找到FFmpeg，请安装FFmpeg")
        print("Windows: 下载ffmpeg.exe并添加到PATH")
        print("macOS: brew install ffmpeg")
        print("Linux: sudo apt install ffmpeg")
        
        # 如果转换失败，直接保存为WAV
        print(f"💾 保存为WAV格式: {wav_file}")
        os.rename(wav_file, m4a_file.replace('.m4a', '.wav'))
        
    except Exception as e:
        print(f"⚠️ 转换失败: {e}")
        # 保存为WAV
        os.rename(wav_file, m4a_file.replace('.m4a', '.wav'))

def create_test_text():
    """
    创建60秒的中文测试文本内容
    """
    # 大约60秒的中文内容（约150-180字）
    test_text = """
    大家好，这是一个测试音频文件。这个音频将用于测试语音识别功能。
    我们可以用它来验证M4A转文本转换器的准确性。
    这段内容包含了常见的中文词汇和句子结构。
    测试内容包括数字：一二三四五六七八九十，以及时间表达。
    例如：现在是下午三点十五分，今天天气很好。
    我们还可以测试一些专业术语，比如人工智能、机器学习、深度学习。
    这段音频将持续大约60秒钟，包含了足够的内容用于语音识别测试。
    希望这个测试能够帮助验证转换器的性能和准确性。
    谢谢大家的收听，测试到此结束。
    """
    return test_text.strip()

def main():
    """
    主函数：生成测试音频
    """
    print("🎵 生成60秒测试M4A音频文件...")
    
    # 创建测试目录
    test_dir = "m4a"
    if not os.path.exists(test_dir):
        os.makedirs(test_dir)
        print(f"📁 创建目录: {test_dir}")
    
    # 输出文件路径
    output_file = os.path.join(test_dir, "test_60s_chinese.m4a")
    
    # 检查文件是否已存在
    if os.path.exists(output_file):
        print(f"⚠️ 文件已存在: {output_file}")
        overwrite = input("是否覆盖？(y/N): ").strip().lower()
        if overwrite != 'y':
            print("❌ 取消生成")
            return
    
    # 生成测试文本
    test_text = create_test_text()
    print(f"📝 测试文本长度: {len(test_text)} 字符")
    
    # 生成音频
    text_to_speech(test_text, output_file, duration=60)
    
    # 验证文件
    if os.path.exists(output_file):
        file_size = os.path.getsize(output_file) / 1024 / 1024  # MB
        print(f"✅ 文件生成成功: {output_file}")
        print(f"📊 文件大小: {file_size:.2f} MB")
    else:
        # 检查是否有WAV文件
        wav_file = output_file.replace('.m4a', '.wav')
        if os.path.exists(wav_file):
            file_size = os.path.getsize(wav_file) / 1024 / 1024
            print(f"✅ WAV文件生成成功: {wav_file}")
            print(f"📊 文件大小: {file_size:.2f} MB")
        else:
            print("❌ 文件生成失败")

if __name__ == "__main__":
    main()