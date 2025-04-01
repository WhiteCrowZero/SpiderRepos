#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 同花顺逆向.py
Author      : wzw
Date Created: 2025/3/19
Description : Add your script's purpose here.
"""
import execjs
import requests
from fake_useragent import UserAgent

with open('同花顺逆向.js', 'r', encoding='utf-8') as f:
    js_code = f.read()
js_context = execjs.compile(js_code)
v = js_context.call('get_cookie_v')
print(v)

headers = {
    "User-Agent": UserAgent().random,
}
cookies = {
    "log": "",
    "v": v
}
url = "https://q.10jqka.com.cn/index/index/board/all/field/zdf/order/desc/page/255/ajax/1/"
response = requests.get(url, headers=headers, cookies=cookies)

print(response.text)
print(response)
