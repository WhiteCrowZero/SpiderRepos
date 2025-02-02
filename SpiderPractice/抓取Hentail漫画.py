#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 抓取Hentail漫画.py
Author      : wzw
Date Created: 2025/2/1
Description : 抓取漫画并保存，参考网址：https://zh.hentaipaw.com/articles/3212515
                https://zh.hentaipaw.com/viewer?articleId=2654117&page=3
"""

"""

从你提供的 HTML 内容来看，目标网站使用了 Cloudflare 的反爬虫机制（具体是 Cloudflare Challenge Page）。这种机制会检测请求是否来自真实的浏览器，如果不是，会返回一个包含 JavaScript 挑战的页面，要求客户端执行 JavaScript 代码以验证身份。

为什么 requests 无法绕过这个机制？
JavaScript 挑战：

Cloudflare 的挑战页面会动态生成一段 JavaScript 代码（如你提供的 <script> 部分），要求客户端执行这段代码以生成验证参数。

requests 是一个纯 HTTP 请求库，无法执行 JavaScript，因此无法通过验证。

Cookies 和 Headers：

Cloudflare 会检查请求的 Cookies 和 Headers（如 User-Agent、Referer 等），如果不符合要求，会触发挑战。

动态参数：

挑战页面会生成动态参数（如 __cf_chl_tk），这些参数需要通过 JavaScript 计算，无法通过简单的 HTTP 请求模拟。

"""


import aiohttp
import asyncio
from fake_useragent import UserAgent
#
#
# async def test():
#     url = 'https://zh.hentaipaw.com/articles/3212515'
#     save_path = 'download'
#
#     headers = {
#         'User-Agent': UserAgent().random,
#
#     }
#
#     async with aiohttp.ClientSession() as session:
#         async with session.get(url, headers=headers) as response:
#             print(response.status)

def test():


    save_path = 'download'

    headers = {
        'User-Agent': UserAgent().random,
        'Referer': 'https://zh.hentaipaw.com/articles/3212515',
        'Cookie':'UGVyc2lzdFN0b3JhZ2U=%7B%22CAIFRQ%22%3A%22ADFCcgAAAAAAAAAB%22%2C%22CAIFRT%22%3A%22ADFCcgAAAABndMvQ%22%7D; cf_clearance=N03FBk0jOx70UfUjnVa7fTQ8756qXD1dqsN0GxxG30k-1738395539-1.2.1.1-VqJOANlf0ik5mliBw3X7a0zyGKaL0tgGCVWe2Bw2KKPZLZHX1ylndAgLCNJz.JZDhSIJqtfRmkd96K.Y11KlD3AvTmdC.62kKtZOqYCcUmubjjqaoQTrbSbCqjNDGXEZuVuoxS0m6Slx91gaNznU677agCrj5asn_lHlxrZQ2EcYrL5Nb7S3Unyflmo10I5SuXnUAKWUPLDNpReCeVYiJ3uZpPF.QTqeAILdBhCEPx.c4exaCb_00BoqUH_7FbQj2A.Gswk2bOfNKFDg_SeC3dMkmVaCaqULO287b6XoIF40',
    }

    proxies = {
        'http':'http://127.0.0.1:7890',
        'https':'http://127.0.0.1:7890',
    }

    import requests
    url = "https://zh.hentaipaw.com/viewer"
    params = {
        "articleId": "3212515",
        "page": "2"
    }

    resp = requests.get(url, headers=headers, proxies=proxies, params=params)
    print(resp.text)
if __name__ == '__main__':
    # asyncio.run(test())
    test()