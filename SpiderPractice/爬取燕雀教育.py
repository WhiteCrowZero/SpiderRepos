#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 爬取燕雀教育.py
Author      : wzw
Date Created: 2025/2/2
Description : 按照燕雀教育平台目录结构爬取题目：http://yanquejy.com/category.php
"""

import os
import json
import requests
from fake_useragent import UserAgent
from lxml import etree


def get_problem(problem_url):
    data = {
        "title": "",
        "label": "待定",
        "time_limit": "1",
        "memory_limit": "32",
        "description": "",
        "input": "",
        "output": "",
        "sample_input": "",
        "sample_output": "",
        "test_data": []
    }

    headers = {
        'User-Agent': UserAgent().random,
        'Referer': 'http://yanquejy.com/index.php',
        'Cookie': 'PHPSESSID=5et9iloq72it9agb6lfhodtemo; lastlang=undefined'
    }

    try:
        # 发送请求
        resp = requests.get(url=problem_url, headers=headers)
        html = etree.HTML(resp.text)

        # 获取标题
        title = html.xpath('//h1/text()')
        if title:
            data['title'] = title[0].strip()

        # 获取描述
        desc = html.xpath('//h4[text()="Description"]/string(following-sibling::div)')
        if desc:
            data['description'] = desc[0].strip()

        # 获取输入说明
        input_desc = html.xpath('//h4[text()="Input"]/following-sibling::div//text()')
        if input_desc:
            data['input'] = input_desc[0].strip()

        # 获取输出说明
        output_desc = html.xpath('//h4[text()="Output"]/following-sibling::div//text()')
        if output_desc:
            data['output'] = output_desc[0].strip()

        # 获取示例输入
        sample_input = html.xpath('//h4[contains(text(),"Sample Input")]/following-sibling::div//code/text()')
        if sample_input:
            data['sample_input'] = sample_input[0].strip()

        # 获取示例输出
        sample_output = html.xpath('//h4[contains(text(),"Sample Output")]/following-sibling::div//code/text()')
        if sample_output:
            data['sample_output'] = sample_output[0].strip()

        # 获取测试数据
        test_data = {
            "input": data['sample_input'],
            "output": data['sample_output']
        }
        data['test_data'].append(test_data)

        # # 打印最终结果
        # print("Title:", data['title'])
        # print("Description:", data['description'])
        # print("Input:", data['input'])
        # print("Output:", data['output'])
        # print("Sample Input:", data['sample_input'])
        # print("Sample Output:", data['sample_output'])
        # print("Test Data:", data['test_data'])

        return data
    except Exception as e:
        print("Error:", e)
        return None


def parse_menu(url):
    headers = {
        'User-Agent': UserAgent().random,
        'Referer': 'http://yanquejy.com/index.php',
        'Cookie': 'PHPSESSID=5et9iloq72it9agb6lfhodtemo; lastlang=undefined'
    }

    resp = requests.get(url, headers=headers)
    html = etree.HTML(resp.text)
    html = html.xpath('//div[@id="context1"]/div')
    # with open('test.html', 'wb') as f:
    #     f.write(resp.content)
    #     return
    dirs = html[0].xpath('./a/text()')
    for dir in dirs:
        if os.path.exists(f'temp/{dir}'):
            continue
        os.mkdir(f'temp/{dir}')

    for index, category in enumerate(html[1:]):  # 遍历每个菜单
        category_names = category.xpath('./div/div[1]/div/a/text()')  # 获取菜单名
        sub_categories = category.xpath('./div/div[2]/div')  # 获取子菜单

        for category_name, sub_category in zip(category_names, sub_categories):  # 遍历每个菜单下的子菜单
            category_name = category_name.replace('/', '、')  # 替换特殊字符
            print(category_name)

            # 创建目录
            category_path = f'temp/{dirs[index]}/{category_name}'
            if not os.path.exists(category_path):
                os.mkdir(category_path)

            for sub_item in sub_category:  # 遍历子菜单中的每一项
                problem_details = sub_item.xpath('.//div[@class="content"]')  # 获取问题详情
                sub_menu_items = sub_item.xpath('.//i[@class="dropdown icon"]/..')  # 获取子菜单中的每一项

                for problem_detail, sub_menu_item in zip(problem_details, sub_menu_items):
                    problems = {
                        'problems': []
                    }
                    problem_title = sub_menu_item.xpath('.//text()')[1].strip()  # 获取子菜单的标题
                    problem_title = problem_title.replace('/', '、')  # 替换特殊字符
                    print(problem_title)

                    problem_urls = problem_detail.xpath('.//a/@href')  # 获取问题链接
                    for problem_url in problem_urls:
                        if not problem_url.startswith('problem'):  # 只处理以 'problem' 开头的链接
                            continue

                        full_url = f'http://yanquejy.com/{problem_url}'
                        problem_data = get_problem(full_url)  # 获取问题详情
                        if problem_data:
                            problems['problems'].append(problem_data)

                    # 保存问题数据到对应目录
                    problem_file_path = f'{category_path}/{problem_title}.json'
                    with open(problem_file_path, 'w', encoding='utf-8') as file:
                        json.dump(problems, file, ensure_ascii=False, indent=4)


if __name__ == '__main__':
    url = 'http://yanquejy.com/category.php'
    parse_menu(url)
