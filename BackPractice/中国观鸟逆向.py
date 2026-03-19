#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 中国观鸟逆向.py
Author      : wzw
Date Created: 2025/2/27
Description : Add your script's purpose here.
"""
import json

import execjs
import requests
from fake_useragent import UserAgent
from urllib.parse import quote

provinces = [
    "", "北京", "天津", "河北", "山西", "内蒙古", "辽宁", "吉林", "黑龙江",
    "上海", "江苏", "浙江", "安徽", "福建", "江西", "山东", "河南",
    "湖北", "湖南", "广东", "广西", "海南", "重庆", "四川", "贵州",
    "云南", "西藏", "陕西", "甘肃", "青海", "宁夏", "新疆", "台湾",
    "香港", "澳门"
]
headers = {
    "Referer": "https://www.birdreport.cn/",
    "User-Agent": UserAgent().random,
    "requestId": None,
    "sign": None,
    "timestamp": None
}
url = "https://api.birdreport.cn/front/cnbirds/record/search"

with open('中国观鸟逆向.js', 'r', encoding='utf-8') as f:
    js_code = f.read()
js_context = execjs.compile(js_code)
page = 1
province = quote(provinces[0])
# 这个获取省份数据，省份要经过 url 编码，省份为空获取全国数据
# province_data = f'page={page}&limit=15&start_Time=2008-02-27&start_to_Time=2025-02-27&province={province}'
# 这个获取全部数据
all_data = f'page={page}&orderBy=&sortBy=datestart&limit=15&start_Time=2008-02-27&start_to_Time=2025-02-27'
res = js_context.call('get_headers_params', all_data)

headers['requestId'] = res['requestId']
headers['sign'] = res['sign']
headers['timestamp'] = str(res['timestamp'])
data = res['data']

response = requests.post(url, headers=headers, params=data)
print(response.text)
print(response)

bird_data = response.json()['data']
print(bird_data)

bird_data = js_context.call('parseData', bird_data)
with open('中国观鸟.json', 'w', encoding='utf-8') as f:
    json.dump(bird_data, f, indent=4, ensure_ascii=False)
print(bird_data)

