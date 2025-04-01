#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 产业政策逆向.py
Author      : wzw
Date Created: 2025/3/12
Description : Add your script's purpose here.
"""

import requests
import execjs

with open('产业政策逆向.js', 'r', encoding='utf-8') as f:
    js_code = f.read()
js_context = execjs.compile(js_code)

headers = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Content-Type": "application/octet-stream",
    "CustomToken;": "",
    "Origin": "http://zhengce.2b.cn",
    "Pragma": "no-cache",
    "Referer": "http://zhengce.2b.cn/",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0"
}
url = "http://zhengce.2b.cn/info_api/policyType/showPolicyType"
params = {
    "policyType": "4",
    "province": "",
    "city": "",
    "downtown": "",
    "garden": "",
    "centralId": "",
    "sort": 0,
    "homePageFlag": 1,
    "pageNum": 1,
    "pageSize": 7,
}

data = js_context.call('get_encode_params', params)
print(data)

# 传递的数据是二进制加密后的数据
response = requests.post(url, headers=headers, data=bytes(data['data']))
print(response.text)
print(response)
