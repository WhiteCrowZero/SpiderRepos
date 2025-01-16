#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 统计py代码数量.py
Author      : wzw
Date Created: 2025/1/16
Description : 统计一个文件/文件夹中所有.py文件的代码行数，并进行分类，包括注释、代码、空行
"""

import os
import json


def parse_py_file(file_path):
    """解析单个Python文件，统计代码行数，注释行数，空行数"""
    # 初始化统计数据
    file_info = {
        "file_name": os.path.basename(file_path),  # 文件名
        "file_lines": 0,  # 文件总行数
        "code_lines": 0,  # 代码行数
        "comment_lines": 0,  # 注释行数
        "blank_lines": 0,  # 空行数
    }

    in_multiline_comment = False  # 标志：是否在多行注释块中

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            lines = file.readlines()  # 一次性读取所有行到内存
        for line in lines:
            file_info["file_lines"] += 1
            stripped_line = line.strip()

            if not stripped_line:  # 空行
                file_info["blank_lines"] += 1
            elif stripped_line.startswith("#"):  # 单行注释行
                file_info["comment_lines"] += 1
            elif in_multiline_comment:  # 当前处于多行注释块中
                file_info["comment_lines"] += 1
                if stripped_line.endswith("'''") or stripped_line.endswith('"""'):  # 多行注释结束判断
                    in_multiline_comment = False
            elif stripped_line.startswith("'''") or stripped_line.startswith('"""'):  # 多行注释开始判断
                in_multiline_comment = True
                file_info["comment_lines"] += 1
                if (stripped_line.endswith("'''") and stripped_line != "'''") or (
                        stripped_line.endswith('"""') and stripped_line != '"""'):  # 多行注释可能只写一行
                    in_multiline_comment = False
            else:  # 代码行
                file_info["code_lines"] += 1
    except FileNotFoundError:
        print(f"文件 {file_path} 未找到，跳过处理")
    except UnicodeDecodeError:
        print(f"文件 {file_path} 编码错误，跳过处理")
    except Exception as e:
        print(f"读取文件 {file_path} 时发生错误: {e}")

    return file_info


def process_py_file(file_path: str, code_info: dict) -> None:
    """处理单个 Python 文件并更新总共的统计信息"""
    file_info = parse_py_file(file_path)
    code_info["total_lines"] += file_info["file_lines"]
    code_info["file_counts"] += 1
    code_info["file_list"].append(file_info)
    print(f'文件 {file_info["file_name"]} 处理完成')


def count_lines(start_path, exclude_files=[]):
    """统计指定目录下所有 Python 文件的总行数，代码行数，注释行数，空行数"""
    # 汇总信息
    code_info = {
        "total_lines": 0,  # 总行数
        "file_counts": 0,  # 文件数量
        "root_path": start_path,  # 根目录
        "file_list": [],  # 文件列表
    }

    if not os.path.exists(start_path):
        print(f"文件或文件夹 {start_path} 不存在")
        return None
    elif os.path.isfile(start_path) and start_path.endswith(".py"):
        process_py_file(start_path, code_info)
    elif os.path.isdir(start_path):
        for root, dirs, files in os.walk(start_path):
            for file in files:
                if not file.endswith(".py"):
                    continue
                if file in exclude_files:  # 排除指定文件
                    continue
                file_path = os.path.join(root, file)
                process_py_file(file_path, code_info)
    else:
        print(f"{start_path} 不是一个有效的.py文件或文件夹")
        return None
    return code_info


def save_data(data, file_name="result/code_info.json"):
    """将统计结果保存到 JSON 文件"""
    # 写入 JSON 文件
    with open(file_name, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    print(f"数据已成功保存到文件：{file_name}")


if __name__ == '__main__':
    file_path = r'/初级入门'
    data = count_lines(file_path, exclude_files=['test.py', '__init__.py'])
    save_data(data)
    # print(data)
