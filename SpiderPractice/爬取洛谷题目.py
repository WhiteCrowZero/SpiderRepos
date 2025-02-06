#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 爬取洛谷题目.py
Author      : wzw
Date Created: 2025/2/6
Description : 帮王老师爬取特定的洛谷题目
                问题：
                1. cookie加密未破解
"""

import time
import json
import random
import requests
import html2text
import fake_useragent
from lxml import etree


def html2md(html):
    html_content = etree.tostring(html, encoding='unicode', method='html')
    h = html2text.HTML2Text()
    res = h.handle(html_content)
    return res


def parse_problem(html):
    problem_data = {
        "title": "",
        "source": "洛谷",
        "time_limit": "1",
        "memory_limit": "128",
        "description": "",
        "input": "",
        "output": "",
        "sample_input": "",
        "sample_output": "",
        "test_data": []
    }

    title = html.xpath('//h1/text()')[0]
    problem_data['title'] = title
    desc = html.xpath('//h2[text()="题目描述"]/following-sibling::div[1]')[0]
    problem_data['description'] = html2md(desc)
    input = html.xpath('//h3[text()="输入格式"]/following-sibling::div[1]')[0]
    problem_data['input'] = html2md(input)
    output = html.xpath('//h3[text()="输出格式"]/following-sibling::div[1]')[0]
    problem_data['output'] = html2md(output)
    sample_input = html.xpath('(//h3|//strong)[contains(text(),"输入")]/following-sibling::pre[1]//text()')
    problem_data['sample_input'] = sample_input[0]
    sample_output = html.xpath('(//h3|//strong)[contains(text(),"输出")]/following-sibling::pre[1]//text()')
    problem_data['sample_output'] = sample_output[0]
    test_data = []
    for a, b in zip(sample_input, sample_output):
        test_data.append({
            "input": a,
            "output": b
        })
    problem_data['test_data'] = test_data
    return problem_data


def get_problem(targets):
    url = 'https://www.luogu.com.cn/problem/{}'
    headers = {
        'User-Agent': fake_useragent.UserAgent().random,
        'Referer': 'https://www.luogu.com.cn/problem/list',
        'Cookie': '__client_id=3952fcf6be60dd89ca3f1097bdd3b2f5ff28871d; _uid=0; C3VK=e3bce2',
    }
    data = {"problems": []}

    for target in targets:
        resp = requests.get(url.format(target), headers=headers)
        if resp.status_code == 200:
            html = etree.HTML(resp.text)
            problem_data = parse_problem(html)
            data['problems'].append(problem_data)
            time.sleep(random.randint(1, 3))
            print(target, '爬取成功')
            with open('../洛谷.json', 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
    return data


if __name__ == '__main__':
    # targets = ['P1909', 'P1046', 'P5716', 'P5719', 'P5724', 'P1420', 'P1075', 'P5723', 'P5725', 'P5726', 'P2669',
    #            'P1423', 'P1307', 'P1980', 'P1089', 'P1428', 'P1427', 'P5727', 'P1047', 'P1554', 'P2141', 'P2550',
    #            'P5731', 'P5732', 'P5728', 'P2615', 'P5729', 'P5737', 'P5739', 'P5743', 'P5735', 'P5736', 'P5738',
    #            'P5733', 'P1914', 'P1125', 'P5015', 'P1308', 'P1957', 'P5744', 'P5740']

    targets = ['P5715', 'P1422', 'P1424']
    get_problem(targets)
