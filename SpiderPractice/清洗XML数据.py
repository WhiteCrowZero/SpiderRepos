#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 清洗XML数据.py
Author      : wzw
Date Created: 2025/1/24
Description : 把原来XML数据先进行脱敏，去掉来源和作者，
                然后清洗成“延拓code”网站使用的json格式
"""

import os
import json
from lxml import etree


# 提取数据
def parse_xml(content):
    try:
        title = content.xpath('//title/text()')[0]
        time_limit = content.xpath('//time_limit/text()')[0]
        memory_limit = content.xpath('//memory_limit/text()')[0]
        description = content.xpath('//description/text()')[0]
        input_data = content.xpath('//input/text()')
        if not input_data:
            input_data = ""
        else:
            input_data = input_data[0]
        output_data = content.xpath('//output/text()')
        if not output_data:
            output_data = ""
        else:
            output_data = output_data[0]
        sample_input = content.xpath('//sample_input/text()')
        if not sample_input:
            sample_input = ""
        else:
            sample_input = sample_input[0]
        sample_output = content.xpath('//sample_output/text()')
        if not sample_output:
            sample_output = ""
        else:
            sample_output = sample_output[0]
        test_input = content.xpath('//test_input/text()')[:5]
        test_output = content.xpath('//test_output/text()')[:5]
        hint = content.xpath('//hint/text()')
        if not hint:
            hint = ""
        else:
            hint = hint[0]
        source = content.xpath('//source/text()')
        if not source:
            source = "公开题库"
        else:
            source = source[0]
        solution = content.xpath('//solution[@language="C++"]/text()')
        if not solution:
            solution = ""
        else:
            solution = solution[0]

        # print(title)
        # print(time_limit)
        # print(memory_limit)
        # print(description)
        # print(input_data)
        # print(output_data)
        # print(sample_input)
        # print(sample_output)
        # print(test_input)
        # print(test_output)
        # print(hint)
        # print(source)
        # print(solution)

        test_data = []
        for _in, _out in zip(test_input, test_output):
            test_data.append({
                "input": _in,
                "output": _out
            })

            # 构造JSON结构
        json_data = {
            "title": title,
            "time_limit": time_limit,
            "memory_limit": memory_limit,
            "description": description,
            "input": input_data,
            "output": output_data,
            "sample_input": sample_input,
            "sample_output": sample_output,
            "test_data": test_data,
            "hint": hint,
            "source": source,
            "solution": solution
        }

        return json_data
    except Exception as e:
        print(f'Error: {e}')
        return None


# 主函数，转换格式
def xml2json(dir_path, save_path):
    problems = {
        "problems": []
    }
    files = os.listdir(dir_path)

    for index, file in enumerate(files):
        if not file.endswith('.xml'):
            continue

        try:
            file_path = os.path.join(dir_path, file)
            with open(file_path, 'rb') as f:
                content = f.read()

            content = etree.fromstring(content)

            json_data = parse_xml(content)
            if json_data is not None:
                problems['problems'].append(json_data)

            # 保存为JSON文件
            if index % 100 == 0 and index != 0:
                name = f'problem_{index}.json'
                json_file_path = os.path.join(save_path, name)
                with open(json_file_path, 'w', encoding='utf-8') as json_file:
                    json.dump(problems, json_file, ensure_ascii=False, indent=4)

                print(f'{index} 已成功转换为 {json_file_path}')
                problems['problems'].clear()

        except Exception as e:
            print(f'Error: {e}')


def get_list(save_path, list_path):
    files = os.listdir(save_path)
    files.sort(key=lambda file: int(file.split('_')[1].split('.')[0] if file.endswith('.json') else -1))

    with open(list_path, 'a', encoding='utf-8') as f_w:
        for file in files:
            if not file.endswith('.json'):
                continue
            try:
                f_w.write('*' * 20 + file + '*' * 20 + '\n')
                file_path = os.path.join(save_path, file)
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = json.load(f)
                content = content['problems']
                for index, item in enumerate(content):
                    title = item['title']
                    nums = len(item['test_data'])
                    if nums > 1:
                        f_w.write(str(index) + '\t' + title + '-' * 50 + str(nums) + '个样例\n')
                    else:
                        f_w.write(str(index) + '\t' + title + '\n')

                f_w.write('\n\n')
            except Exception as e:
                print(f'Error: {e}')
def delete_blank_test_data(dir_path):
    files = os.listdir(dir_path)
    for file in files:
        if not file.endswith('.json'):
            continue
        try:
            file_path = os.path.join(dir_path, file)
            with open(file_path, 'r', encoding='utf-8') as f:
                data = f.read()
            data = json.loads(data)
            problems = data['problems']
            for problem in problems:
                if len(problem['test_data']) == 0:
                    print(f'删除 {file} 的 {problem["title"]}')
                    del problems[problems.index(problem)]
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f'Error: {e}')


if __name__ == '__main__':
    # 基本参数
    dir_path = r'D:\somefun\杂图\虚拟产品\OJ题库\5000_problem_fps'
    save_path = r'D:\somefun\杂图\虚拟产品\OJ题库\清洗后的OJ网站用'
    list_path = r'D:\somefun\杂图\虚拟产品\OJ题库\AAA延拓code题库清单.txt'  # 清单路径

    # xml2json(dir_path, save_path)
    # delete_blank_test_data(save_path)
    get_list(save_path, list_path)
