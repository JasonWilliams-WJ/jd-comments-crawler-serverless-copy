# -*- coding: utf-8 -*-
"""
CI脚本，为每个云函数分别安装本目录下requirements.txt文件中的依赖到本级目录。

使用方式：
- 本地或者云端运行`python3 install_requirements.py`即可使用。
- Coding的CI环境中请使用`python3.7`以约束版本。

备注：
- 根目录下requirements.txt不在云端使用，主要用以开发者在本地配置环境。
"""
import os
import sys
import subprocess

for directory in os.listdir():
    if os.path.isdir(directory) and 'requirements.txt' in os.listdir(directory):
        subprocess.check_call(['pip3', 'install', '-r', os.path.join(directory, 'requirements.txt'), '-t', directory])
