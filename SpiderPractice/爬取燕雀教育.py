#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 爬取燕雀教育.py
Author      : wzw
Date Created: 2025/2/2
Description : Add your script's purpose here.
"""
import json
import os

from fake_useragent import UserAgent
from lxml import etree
import requests

url = 'http://yanquejy.com/category.php'

headers = {
    'User-Agent': UserAgent().random,
    'Cookie': 'PHPSESSID=tjg6f3o3tra58idpbg3p2mcvhr; lastlang=undefined'
}


def get_problem(url):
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

    try:
        # 发送请求
        resp = requests.get(url=url, headers=headers)
        html = etree.HTML(resp.text)

        # 获取标题
        title = html.xpath('//h1/text()')
        if title:
            data['title'] = title[0].strip()

        # 获取描述
        desc = html.xpath('//h4[text()="Description"]/following-sibling::div/text()')
        if desc:
            data['description'] = desc[0].strip()

        # 获取输入说明
        input_desc = html.xpath('//h4[text()="Input"]/following-sibling::div/text()')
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
        return data
    except Exception as e:
        print("Error:", e)
        return None


resp = requests.get(url=url, headers=headers)
html = etree.HTML(resp.text)
html = html.xpath('//div[@id="context1"]/div')
dirs = html[0].xpath('./a/text()')
for dir in dirs:
    if os.path.exists(f'temp/{dir}'):
        continue
    os.mkdir(f'temp/{dir}')

problems = {
    'problems': []
}
for index, menu in enumerate(html[4:]):
    menu_names = menu.xpath('./div/div[1]/div/a/text()')
    sub_menus = menu.xpath('./div/div[2]/div')
    for menu_name, sub_names in zip(menu_names, sub_menus):
        print(menu_name)
        if not os.path.exists(f'temp/{dirs[index]}/{menu_name}'):
            os.mkdir(f'temp/{dirs[index]}/{menu_name}')
        for sub_name in sub_names:
            ssub_names = sub_name.xpath('.//div[@class="content"]')
            sub_name_list = sub_name.xpath('.//i[@class="dropdown icon"]/..')
            for ssub_name, title in zip(ssub_names, sub_name_list):
                title = title.xpath('.//text()')[1].strip()
                title = title.replace('/', '、')
                print(title)

                ssub_urls = ssub_name.xpath('.//a/@href')
                for ssub_url in ssub_urls:
                    if not ssub_url.startswith('problem'):
                        continue
                    # print(ssub_url)
                    url = f'http://yanquejy.com/{ssub_url}'
                    problem = get_problem(url)
                    if problem:
                        problems['problems'].append(problem)

                with open(f'temp/{dirs[index]}/{menu_name}/{title}.json', 'w', encoding='utf-8') as f:
                    json.dump(problems, f, ensure_ascii=False, indent=4)

