#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 爬取A站视频同步版本.py
Author      : wzw
Date Created: 2025/2/13
Description : 爬取 AcFun 网站的视频，并对 m3u8 视频进行合并
"""

import re
import json
import os.path
import requests
from tqdm import tqdm
from jsonpath import jsonpath
from urllib.parse import urljoin
from fake_useragent import UserAgent


def get_headers():
    ua = UserAgent()
    random_ua = ua.random
    # 检查 User-Agent 是否属于桌面设备（Windows 或 Macintosh）
    while not ('Windows' in random_ua or 'Macintosh' in random_ua):
        random_ua = ua.random  # 如果不是桌面端，再获取一个随机的 User-Agent

    headers = {
        'User-Agent': random_ua,
    }
    return headers


def get_index(url):
    headers = get_headers()
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print(f'请求 {url} 首页失败')
        return None
    return response.text


def get_m3u8_json(html):
    # 利用正则表达式，匹配静态网页中的 m3u8 的json，并把需要的信息提取出来
    pattern = r'window.pageInfo = window.videoInfo = (.*?);\s*window.videoResource'
    match_item = re.search(pattern, html, re.S)
    if not match_item:
        print('未匹配到相应 m3u8 数据')
        return None, None, None
    else:
        match_item = match_item.group(1)
    info_json = json.loads(match_item)

    # 提取需要的特定信息
    title = info_json['title']
    title = re.sub(r'[\\/*?:"<>|]', '', title)
    author = info_json['user']['name']
    author = re.sub(r'[\\/*?:"<>|]', '', author)
    m3u8_str = jsonpath(info_json, '$..ksPlayJson')[0]
    m3u8_json = json.loads(m3u8_str)

    return title, author, m3u8_json


def parse_m3u8(m3u8_json):
    video_info = jsonpath(m3u8_json, '$..representation')[0]
    m3u8_index_url = video_info[0]['url']

    headers = get_headers()
    m3u8_response = requests.get(m3u8_index_url, headers=headers)
    urls = re.sub('#.*', '', m3u8_response.text)
    urls_list = urls.split()
    return urls_list


def download_video(title, author, urls):
    if not os.path.exists('result'):
        os.mkdir('result')

    base_url = 'https://tx-safety-video.acfun.cn/mediacloud/acfun/acfun_video/'
    with open(f'result/{title}_{author}.mp4', 'wb') as f:
        headers = get_headers()
        for url in tqdm(urls):
            url = urljoin(base_url, url)
            video_ts = requests.get(url, headers=headers).content
            f.write(video_ts)

    print(f'{title}_{author}.mp4 下载完成！')


def main(url):
    index_html = get_index(url)
    title, author, m3u8_json = get_m3u8_json(index_html)
    if not m3u8_json:
        return None

    urls = parse_m3u8(m3u8_json)
    download_video(title, author, urls)


if __name__ == '__main__':
    url = 'https://www.acfun.cn/v/ac46870191'
    main(url)
