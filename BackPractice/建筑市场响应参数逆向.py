#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 建筑市场响应参数逆向.py
Author      : wzw
Date Created: 2025/2/25
Description : Add your script's purpose here.
"""
import execjs
import requests
from fake_useragent import UserAgent

"""代码挺简单的，没有单独写文件的必要"""
js_code = """
var CryptoJS = require('crypto-js');

var f = CryptoJS.enc.Utf8.parse("Dt8j9wGw%6HbxfFn")
    , h = void 0
    , m = CryptoJS.enc.Utf8.parse("0123456789ABCDEF");

function b(t) {
    var e = CryptoJS.enc.Hex.parse(t)
        , n = CryptoJS.enc.Base64.stringify(e)
        , a = CryptoJS.AES.decrypt(n, f, {
        iv: m,
        mode: CryptoJS.mode.CBC,
        padding: CryptoJS.pad.Pkcs7
    })
        , r = a.toString(CryptoJS.enc.Utf8);
    return r.toString()
}
"""

"""网络请求部分"""
headers = {
    "User-Agent": UserAgent().random,
    "v": "231012"
}
url = "https://jzsc.mohurd.gov.cn/APi/webApi/dataservice/query/comp/list"
params = {
    "pg": "2",
    "pgsz": "15",
    "total": "450"
}
response = requests.get(url, headers=headers, params=params)
res = response.text

"""对响应数据进行解密"""
js_context = execjs.compile(js_code)
encrypted_data = js_context.call('b', res)
print(encrypted_data)
