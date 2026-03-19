#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 爬取东方博宜题目.py
Author      : wzw
Date Created: 2025/2/6
Description : 帮王老师爬取东方博宜的题目
                问题：
                1. 测试数据可能爬取到为空，但实际需要测试数据，只不过网页中不展示，这是硬伤，解决不了
                2. cookie动态化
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
        "source": "东方博宜",
        "time_limit": "1",
        "memory_limit": "128",
        "description": "",
        "input": "",
        "output": "",
        "sample_input": "",
        "sample_output": "",
        "test_data": []
    }

    try:
        title = html.xpath('//h3[1]/text()')[0]
        problem_data['title'] = title.replace('提交：', '')
        desc = html.xpath('//div[@class="content-header" and '
                          'contains(./span/text(), "题目描述")]/following-sibling::div[1]')[0]
        problem_data['description'] = html2md(desc)
        input = html.xpath('//div[@class="content-header" and '
                           'contains(./span/text(), "输入")]/following-sibling::div[1]')[0]
        problem_data['input'] = html2md(input)
        output = html.xpath('//div[@class="content-header" and '
                            'contains(./span/text(), "输出")]/following-sibling::div[1]')[0]
        problem_data['output'] = html2md(output)

        sample_input = html.xpath('//div[@class="input"]//pre/text()')
        if len(sample_input) == 0:
            problem_data['sample_input'] = ''
        else:
            problem_data['sample_input'] = sample_input[0]

        sample_output = html.xpath('//div[@class="output"]//pre/text()')
        if len(sample_output) == 0:
            problem_data['sample_output'] = ''
        else:
            problem_data['sample_output'] = sample_output[0]

        test_data = []
        blank_test_data = {
            "input": '',
            "output": ''
        }
        if len(sample_input) != len(sample_output):
            print('样例输入输出数量不一致')
            problem_data['test_data'].append(blank_test_data)
            return problem_data
        elif len(sample_input) == 0 or len(sample_output) == 0:
            print('样例输入输出为空')
            problem_data['test_data'].append(blank_test_data)
            return problem_data
        else:
            for a, b in zip(sample_input, sample_output):
                test_data.append({
                    "input": a,
                    "output": b
                })
            problem_data['test_data'] = test_data
            return problem_data
    except Exception as e:
        print('解析时发生错误：', e)
        return None


def get_problem(targets):
    fail = []
    url = 'https://oj.czos.cn/p/{}'
    headers = {
        'User-Agent': fake_useragent.UserAgent().random,
        'Referer': 'https://oj.czos.cn/',
        'Cookie': 'PHPSESSID=c1c2iu3bfe3fcueejpbhmtqm0m; _csrf=3688f10694a2d44aa904ae4a63b2d3051e5d510e876ada043fe7271dbbb0d970a%3A2%3A%7Bi%3A0%3Bs%3A5%3A%22_csrf%22%3Bi%3A1%3Bs%3A32%3A%22e5PVUx1wbdncRQ23id0VNDIF6RCu78G9%22%3B%7D',
    }
    data = {"problems": []}

    for target in targets:
        resp = requests.get(url.format(target), headers=headers)
        if resp.status_code == 200:
            html = etree.HTML(resp.text)
        else:
            print(target, '网络请求失败')
            continue

        problem_data = parse_problem(html)
        if problem_data is None:
            print(f'---{target} 解析失败 ---')
            fail.append(target)
            continue

        data['problems'].append(problem_data)
        time.sleep(random.randint(1, 3))
        print(target, '爬取成功')
        with open('../东方博宜.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    return data, fail


if __name__ == '__main__':
    # targets = ['1045', '1659', '1718', '1667', '1310', '1049', '1700', '1058', '1395', '1492', '1006', '1019', '1519',
    #            '1062', '1261', '1750', '1846', '1351', '1025', '1342', '1354', '1426', '2029', '1118', '1165', '1400',
    #            '1965', '1272', '1384', '1512', '1862', '1514', '1223', '1148', '1335', '1253', '1971', '1478', '1116',
    #            '1134', '1130', '1114', '1012', '1113', '1953']

    targets = ['1700', '1058', '1062', '1261', '1351', '1025', '1512', '1253']
    _, fail = get_problem(targets)
    print(fail)

