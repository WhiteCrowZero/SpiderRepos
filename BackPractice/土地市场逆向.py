#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 土地市场逆向.py
Author      : wzw
Date Created: 2025/3/5
Description : 主要练习破解禁用开发者工具
                实际加密为标准 SHA256 没必要全扣代码，加密挺简单的
"""

import json
import execjs
import requests
from fake_useragent import UserAgent

with open('土地市场逆向.js', 'r', encoding='utf-8') as f:
    js_code = f.read()
js_context = execjs.compile(js_code)

ua = UserAgent().random
hash_data = js_context.call('get_hash', ua)

headers = {
    "Content-Type": "application/json",
    "Hash": hash_data,
    "Referer": "https://www.landchina.com/",
    'User-Agent': ua,
}

url = "https://api.landchina.com/tGyjh/plan/list"
data = {
    "pageNum": 1,
    "pageSize": 10,
    "startDate": "",
    "endDate": ""
}
data = json.dumps(data, separators=(',', ':'))
response = requests.post(url, headers=headers, data=data)

print(response.text)
print(response)
