#!/usr/bin/env python3
"""
Setup script for M4A to Text Converter
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the contents of README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

# Read requirements
requirements = []
with open('requirements.txt', 'r', encoding='utf-8') as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name="m4a-to-text-converter",
    version="1.0.0",
    author="M4A Converter Team",
    author_email="",
    description="Privacy-focused offline audio to text converter using OpenAI Whisper",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/m4a-to-text-converter",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Multimedia :: Sound/Audio :: Speech",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Text Processing :: Linguistic",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "m4a-converter=m4a_converter.cli:main",
        ],
    },
    keywords="audio speech recognition whisper m4a text converter offline privacy",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/m4a-to-text-converter/issues",
        "Source": "https://github.com/yourusername/m4a-to-text-converter",
        "Documentation": "https://github.com/yourusername/m4a-to-text-converter#readme",
    },
)