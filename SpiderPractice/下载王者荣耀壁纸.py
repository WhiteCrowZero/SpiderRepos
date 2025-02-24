#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 下载王者荣耀壁纸.py
Author      : wzw
Date Created: 2025/2/22
Description : Add your script's purpose here.
"""
import os
import time
import requests
import urllib.parse
from fake_useragent import UserAgent


def get_headers():
    headers = {
        "referer": "https://pvp.qq.com/",
        "user-agent": UserAgent().random
    }
    return headers


def get_pic_url(page):
    url = "https://apps.game.qq.com/cgi-bin/ams/module/ishow/V1.0/query/workList_inc.cgi"
    time_stamp = int(time.time() * 1000)
    params = {
        "activityId": "2735",
        "sVerifyCode": "ABCD",
        "sDataType": "JSON",
        "iListNum": "20",
        "totalpage": "0",
        "page": str(page),
        "iOrder": "0",
        "iSortNumClose": "1",
        "iAMSActivityId": "51991",
        "_everyRead": "true",
        "iTypeId": "2",
        "iFlowId": "267733",
        "iActId": "2735",
        "iModuleId": "2735",
        "_": str(time_stamp)
    }
    headers = get_headers()
    response = requests.get(url, headers=headers, params=params)
    pic_data = response.json()["List"]

    for data in pic_data:
        name = data["sProdName"]
        name = urllib.parse.unquote(name)

        pic_url = data["sProdImgNo_6"]
        decoded_url = urllib.parse.unquote(pic_url)
        last_200_index = decoded_url.rfind('200')
        if last_200_index != -1:
            # 替换最后一个 '200' 为 '0'
            decoded_url = decoded_url[:last_200_index] + '0' + decoded_url[last_200_index + 3:]

        yield name, decoded_url


def download_pic(name, pic_url):
    if not os.path.exists('download'):
        os.mkdir('download')
    headers = get_headers()
    resp = requests.get(pic_url, headers)
    with open(f'download/{name}.jpg', 'wb') as f:
        f.write(resp.content)


def main(page_num=10):
    for page in range(1, page_num):
        pic_url_interator = get_pic_url(page)
        for name, pic_url in pic_url_interator:
            print(f'正在下载{name}: {pic_url}')
            download_pic(name, pic_url)


if __name__ == '__main__':
    main()
