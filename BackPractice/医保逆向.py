#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 医保逆向.py
Author      : wzw
Date Created: 2025/3/5
Description : 阶段性结课练习
                网址：https://fuwu.nhsa.gov.cn/nationalHallSt/#/search/medical?code=90000&flag=false&gbFlag=true
                接口：https://fuwu.nhsa.gov.cn/ebus/fuwu/api/nthl/api/CommQuery/queryFixedHospital
                逆向部分：
                    1. 请求头加密
                        x-tif-signature
                        x-tif-nonce
                        X-Tingyun
                    2. 请求参数加密
                        signData
                        encData
                    3. 响应参数加密
                        encData
                主要加密方法：SM2, SM4（使用全扣代码破解，未使用现有库）
"""

import requests
import json
from fake_useragent import UserAgent
import execjs

headers = {
    'User-Agent': UserAgent().random,
    "x-tif-paasid": "undefined",
    "Content-Type": "application/json",
}

with open('医保逆向.js', 'r', encoding='utf-8') as f:
    js_code = f.read()
js_context = execjs.compile(js_code)
headers_params = js_context.call('get_headers')
print(headers_params)

timestamp = headers_params["x-tif-timestamp"]

headers["x-tif-signature"] = headers_params["x-tif-signature"]
headers["x-tif-timestamp"] = str(timestamp)
headers["x-tif-nonce"] = headers_params["x-tif-nonce"]
headers["X-Tingyun"] = headers_params["X-Tingyun"]

print(headers)

url = "https://fuwu.nhsa.gov.cn/ebus/fuwu/api/nthl/api/CommQuery/queryFixedHospital"
data = {
    "data": {
        "data": {
            "encData": ""
        },
        "appCode": "T98HPCGN5ZVVQBS8LZQNOAEXVI9GYHKQ",
        "version": "1.0.0",
        "encType": "SM4",
        "signType": "SM2",
        "timestamp": int(timestamp),
        "signData": ""
    }
}

page = 15
params_data = js_context.call('get_params', int(timestamp), page)
print(params_data)

data['data']['signData'] = params_data['signData']
data['data']['data']['encData'] = params_data['encData']
print(data)

data = json.dumps(data, separators=(',', ':'))
response = requests.post(url, headers=headers, data=data)

print(response.text)
print(response)

data = js_context.call('dec_data', response.json())
print(data)
