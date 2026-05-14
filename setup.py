#!/usr/bin/env python3
"""MusicForge - Lightweight AI Music Generation Studio CLI"""

from setuptools import setup, find_packages

with open('README.md', 'r', encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='musicforge',
    version='1.0.0',
    author='gitstq',
    description='Lightweight AI Music Generation Studio CLI - 轻量级AI音乐生成工作室CLI工具',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/gitstq/MusicForge',
    license='MIT',
    packages=find_packages(),
    python_requires='>=3.8',
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Topic :: Multimedia :: Sound/Audio',
        'Topic :: Multimedia :: Sound/Audio :: MIDI',
        'Environment :: Console',
    ],
    entry_points={
        'console_scripts': [
            'musicforge=musicforge.cli:main',
        ],
    },
    keywords=['music', 'midi', 'audio', 'synthesis', 'ai', 'cli', 'generation'],
)
