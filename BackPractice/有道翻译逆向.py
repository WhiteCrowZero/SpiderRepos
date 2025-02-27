#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 有道翻译逆向.py
Author      : wzw
Date Created: 2025/2/25
Description : MD5哈希摘要，AES对称加密
"""
import execjs
import requests
from fake_useragent import UserAgent

# cookie = ""
cookie = "OUTFOX_SEARCH_USER_ID=-1480273987@2409:8a02:542a:99e0:61fa:7e78:d74e:8096; OUTFOX_SEARCH_USER_ID_NCOO=1995006221.4057572; DICT_DOCTRANS_SESSION_ID=ZTRlOWRhYTMtODdkOC00YWIwLTgwZmMtODc5OTRmZTdiZTcw"
headers = {
    "Referer": "https://fanyi.youdao.com/",
    "User-Agent": UserAgent().random,
    "cookie": cookie,
}

url = "https://dict.youdao.com/webtranslate"
key_word = "你是谁"
_from = "auto"  # 中文："zh-CHS"，英文："en"
_to = ""
data = {
    "i": key_word,
    "from": _from,
    "to": _to,
    "useTerm": "false",
    "dictResult": "true",
    "keyid": "webfanyi",
    "client": "fanyideskweb",
    "product": "webfanyi",
    "appVersion": "1.0.0",
    "vendor": "web",
    "pointParam": "client,mysticTime,product",
    "keyfrom": "fanyi.web",
    "mid": "1",
    "screen": "1",
    "model": "1",
    "network": "wifi",
    "abtest": "0",
    "yduuid": "abcdefg"
}

with open('有道翻译逆向.js', encoding='utf-8') as f:
    js_code = f.read()
js_context = execjs.compile(js_code)
res = js_context.call('get_sign')
print(res)
data['mysticTime'] = res['mysticTime']
data['sign'] = res['sign']

response = requests.post(url, headers=headers, data=data)
print(response)
tran_data = js_context.call('get_decrypted_response', response.text)
print(tran_data)
