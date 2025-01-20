#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : python_code_counter.py
Author      : wzw
Date Created: 2025/1/16
Description : 统计一个文件/文件夹中所有.py文件的代码行数，并进行分类，包括注释、代码、空行
"""

import os
import json
import argparse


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
    # 检查文件路径是否存在，如果不存在则创建
    file_dir = os.path.dirname(file_name)
    if not os.path.exists(file_dir):
        os.makedirs(file_dir)

    # 写入 JSON 文件
    with open(file_name, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)
    print(f"数据已成功保存到文件：{file_name}")


def main():
    """
    通过命令行参数控制

    查看帮助：
    python count_python_lines.py --help
    使用命令：
    python count_python_lines.py --path . --exclude test.py --output result/code_info.json --show True
    表示 统计当前文件 排除test.py文件 结果输出到result/code_info.json文件 并在控制台中输出详细信息
    """
    parser = argparse.ArgumentParser(description="统计 Python 文件的代码行数、注释行数和空行数")
    parser.add_argument(
        '--path',
        type=str,
        default='.',
        help='要统计的目录或文件路径 (默认: 当前目录)'
    )
    parser.add_argument(
        '--exclude',
        nargs='*',
        default=[],
        help='要排除的文件列表 (默认: 空)'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='result/code_info.json',
        help='保存统计结果的文件路径，保存文件格式必须为json (默认: result/code_info.json)'
    )
    parser.add_argument(
        '--show',
        type=bool,
        default=False,
        help='是否在控制台显示统计结果 (默认: False)'
    )

    args = parser.parse_args()

    # 使用命令行参数
    data = count_lines(args.path, exclude_files=args.exclude)

    # 保存数据
    if data:
        save_data(data, file_name=args.output)

    # 显示数据
    if args.show:
        print("\n下面是详细的统计数据：")
        print(json.dumps(data, ensure_ascii=False, indent=4))


if __name__ == '__main__':
    main()
