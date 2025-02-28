#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : tree.py
Author      : wzw
Date Created: 2025/2/28
Description : Add your script's purpose here.
"""
import os

def print_tree(start_path, indent=""):
    # 打印当前目录名称
    print(indent + os.path.basename(start_path) + "/")
    indent += "    "  # 增加缩进
    try:
        for entry in os.listdir(start_path):
            path = os.path.join(start_path, entry)
            if os.path.isdir(path):
                print_tree(path, indent)
            else:
                print(indent + entry)
    except PermissionError:
        print(indent + "[拒绝访问]")

if __name__ == '__main__':
    # 从当前目录开始扫描
    print_tree(r"D:\ComputerScience\Python\temp\bilibili-extension\chrome-extension-react-antd-template-master")
