#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : utils.py
Author      : wzw
Date Created: 2025/3/2
Description : Add your script's purpose here.
"""

"""请求头"""
from fake_useragent import UserAgent

headers = {
    'User-Agent': UserAgent().random,
}

"""js调用"""
import execjs

with open('test.js', 'r', encoding='utf-8') as f:
    js_code = f.read()
js_context = execjs.compile(js_code)
params = ''
js_context.call('function_name', params)
