#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 网易云逆向.py
Author      : wzw
Date Created: 2025/2/26
Description : 尝试对网易云的评论借口进行逆向
                问题：
                1. 开始采用部分扣代码，遇到this也尽量改一下，结果之后遇到了大面积的类内的变量定义和函数调用
                这时候我就意识到方向错了，还是要全扣
                2. 全扣代码不是整个文件拿下来，而是把其中需要的类中初始化的函数，整个类相关的拿下来。源文件 3w 行，但是全扣完也只是不到 1k 行而已
                目的：
                1. 练习魔改算法
                2. 练习全扣代码
"""
import execjs
import requests
from fake_useragent import UserAgent

with open('网易云逆向.js', 'r', encoding='utf-8') as f:
    js_code = f.read()
js_context = execjs.compile(js_code)


def get_comment(song_id, page):
    params_data = {
        # id 后面的数据就是歌曲的 id，比如下面：
        # https://music.163.com/#/song?id=27591736
        "rid": f"R_SO_4_{song_id}",
        "threadId": f"R_SO_4_{song_id}",
        "pageNo": str(page),
        "pageSize": "20",
        "cursor": "1736633948148",
        "offset": "20",
        "orderType": "1",
        "csrf_token": ""
    }
    data = js_context.call('get_data', params_data)

    url = "https://music.163.com/weapi/comment/resource/comments/get"
    headers = {"user-agent": UserAgent().random}
    params = {"csrf_token": ""}
    response = requests.post(url, headers=headers, params=params, data=data)

    print(response.text)
    print(response.json())
    print(response)


def get_song_id(keyword):
    csrf_token = 'e576845cea782ad41f4762824801e2e5'
    search_data = {
        "s": keyword,
        "limit": "8",
        "csrf_token": csrf_token
    }
    data = js_context.call('get_data', search_data)

    url = "https://music.163.com/weapi/search/suggest/web"
    headers = {"user-agent": UserAgent().random}
    params = {"csrf_token": csrf_token}
    response = requests.post(url, headers=headers, params=params, data=data)

    print(response.text)
    print(response.json())
    print(response)

