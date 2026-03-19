#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 艺恩响应参数逆向.py
Author      : wzw
Date Created: 2025/2/24
Description : Add your script's purpose here.
"""

import json
import execjs
import requests
from fake_useragent import UserAgent
from datetime import datetime, timedelta


def load_js_context():
    """加载JS加密环境"""
    with open('艺恩响应参数逆向.js', 'r', encoding='utf-8') as f:
        js_code = f.read()
    return execjs.compile(js_code)


def get_day_data(sdate):
    """获取某一天的数据"""
    dt_object = datetime.strptime(sdate, "%Y-%m-%d")
    edate = dt_object - timedelta(days=1)
    edate = edate.strftime("%Y-%m-%d")

    headers = {
        "User-Agent": UserAgent().random
    }
    url = "https://www.endata.com.cn/API/GetData.ashx"
    data = {
        "sdate": sdate,
        "edate": edate,
        "MethodName": "BoxOffice_GetDayBoxOffice"
    }
    # print(data)

    response = requests.post(url, headers=headers, data=data)
    js_context = load_js_context()
    res = js_context.call('decrypt_response', response.text)
    return json.loads(res)


def get_days_data_iterator(start_date, days_num=1):
    """获取从 start_date 到 days_num 之前的数据"""
    dt_object = datetime.strptime(start_date, "%Y-%m-%d")
    date_list = [(dt_object - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(days_num)]

    for date in date_list:
        yield date, get_day_data(date)


if __name__ == '__main__':
    start_date = '2025-02-24'
    days_num = 1
    data_iterator = get_days_data_iterator(start_date, days_num)
    for date, info in data_iterator:
        print(date, info)
        with open(f'艺恩_{date}.json', 'w', encoding='utf-8') as f:
            f.write(json.dumps(info, ensure_ascii=False) + '\n')
