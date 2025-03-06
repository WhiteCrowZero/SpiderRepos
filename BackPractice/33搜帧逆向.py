#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 33搜帧逆向.py
Author      : wzw
Date Created: 2025/3/3
Description : 练习 webpack 打包技术
"""

import execjs
import requests
from fake_useragent import UserAgent

# 基本参数
headers = {
    'User-Agent': UserAgent().random,
    'X-Signature': ""
}
url = "https://fse-api.agilestudio.cn/api/search"
params = {
    "keyword": "火车呼啸而过",
    "page": "1",
    "limit": "12",
    "_platform": "web",
    "_versioin": "0.2.5",
}

# js 逆向函数
with open('33搜帧.js', 'r', encoding='utf-8') as f:
    js_code = f.read()
js_context = execjs.compile(js_code)
res = js_context.call('get_params', params)

# 逆向相关参数
headers['X-Signature'] = res['x_signature']
params['_ts'] = res['_ts']

# 发送请求
response = requests.get(url, headers=headers, params=params)
print(response.text)
print(response)
