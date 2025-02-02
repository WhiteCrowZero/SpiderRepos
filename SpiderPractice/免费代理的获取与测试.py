#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 免费代理的获取与测试.py
Author      : wzw
Date Created: 2025/1/30
Description : Add your script's purpose here.
"""


import re
import json
import requests
from jsonpath import jsonpath
from fake_useragent import UserAgent

class FreeAgent:
    def __init__(self):
        self.headers = {
            'User-Agent': UserAgent().random,
        }

    def get_ip(self, page):
        url = f'https://www.kuaidaili.com/free/inha/{page}/'
        response = requests.get(url, headers=self.headers).text
        # 正则提取JavaScript中的fpsList变量内容
        pattern = r'const fpsList = (\[.*?\]);'
        match = re.search(pattern, response, re.DOTALL)
        if not match:
            print("未找到数据")
            yield None
        data = json.loads(match.group(1))
        ip_list = jsonpath(data, '$..ip')
        port_list = jsonpath(data, '$..port')

        for ip, port in zip(ip_list, port_list):
            yield {
                'ip': ip,
                'port': port
            }

    def test_ip(self, max_page_num):
        for page_num in range(1, max_page_num + 1):
            for result in self.get_ip(page_num):
                proxies = {
                    'http': 'http://' + result['ip'] + ':' + result['port'],
                    'https': 'http://' + result['ip'] + ':' + result['port']
                }

                try:
                    test_url = 'http://httpbin.org/ip'
                    response = requests.get(test_url, headers=self.headers, proxies=proxies, timeout=3)
                    if response.status_code == 200:
                        print(response.text)
                        print(f'通过{test_url}测试')

                        test_url = 'https://www.baidu.com/'
                        response = requests.get(test_url, headers=self.headers, proxies=proxies,verify=False, timeout=5)
                        if response.status_code == 200:
                            print(f'通过{test_url}测试，写入文件')
                            with open('result/success_ip.txt', 'a', encoding='utf-8') as f:
                                f.write(json.dumps(proxies, ensure_ascii=False, indent=4) + '\n')
                        else:
                            print(f'未通过{test_url}测试')

                except Exception as e:
                    print('请求超时:', e)


if __name__ == '__main__':
    free_agent = FreeAgent()
    free_agent.test_ip(10)

    """
    # 测试获取到的IP，基本都不能用
    import requests
    from fake_useragent import UserAgent
    proxies={
        "http": "",
        "https": "",
    }
    url = 'https://www.baidu.com/'
    response = requests.get(url, UserAgent().random, proxies=proxies, timeout=5)
    print(response.request.headers)
    """
