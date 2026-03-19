#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 爬取A站视频异步版本.py
Author      : wzw
Date Created: 2025/2/13
Description : 爬取 AcFun 网站的视频，并对 m3u8 视频进行合并，该版本为异步
"""

import re
import json
import aiohttp
import asyncio
import os.path
import aiofiles
from lxml import etree
from jsonpath import jsonpath
from urllib.parse import urljoin
from fake_useragent import UserAgent


def get_headers(mode='pc'):
    """主要是为了请求时获取PC版本的请求头，移动端不适用；如果是下载，请求头随意"""
    ua = UserAgent()
    random_ua = ua.random
    if mode == 'pc':
        # 检查 User-Agent 是否属于桌面设备（Windows 或 Macintosh）
        while not ('Windows' in random_ua or 'Macintosh' in random_ua):
            random_ua = ua.random  # 如果不是桌面端，再获取一个随机的 User-Agent

    headers = {
        'User-Agent': random_ua,
    }
    return headers


async def get_index(url, session):
    headers = get_headers()
    async with session.get(url, headers=headers) as response:
        if response.status != 200:
            print(f'请求 {url} 首页失败')
            return None
        return await response.text()


def get_m3u8_json(html):
    # 利用正则表达式，匹配静态网页中的 m3u8 的json，并把需要的信息提取出来
    pattern = r'window.pageInfo = window.videoInfo = (.*?);\s*window.videoResource'
    match_item = re.search(pattern, html, re.DOTALL)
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


async def parse_m3u8(m3u8_json, session):
    video_info = jsonpath(m3u8_json, '$..representation')[0]
    # 默认选取第一个分辨率最高（1080p）的视频进行下载
    m3u8_index_url = video_info[0]['url']

    headers = get_headers()
    async with session.get(m3u8_index_url, headers=headers) as m3u8_response:
        text = await m3u8_response.text()
        urls_list = [line.strip() for line in text.splitlines() if line.strip() and not line.startswith('#')]
        return urls_list


async def download_video(title, author, urls, session):
    if not os.path.exists('result'):
        os.mkdir('result')

    base_url = 'https://tx-safety-video.acfun.cn/mediacloud/acfun/acfun_video/'
    async with aiofiles.open(f'result/{title}_{author}.mp4', 'wb') as f:
        headers = get_headers('any')
        for url in urls:
            url = urljoin(base_url, url)
            async with session.get(url, headers=headers) as response:
                if response.status == 200:
                    content = await response.read()  # 异步读取响应内容
                    await f.write(content)  # 异步写入文件
                else:
                    print(f'请求失败: {url} 状态码: {response.status}')
                    return None
        print(f'************* {title}_{author}.mp4 下载完成！*************')


async def get_signal_video(url, session):
    index_html = await get_index(url, session)
    if not index_html:
        return None

    title, author, m3u8_json = get_m3u8_json(index_html)
    if not m3u8_json:
        return None

    print(f'开始下载标题为 {title} ，作者为 {author} 的视频。')
    urls = await parse_m3u8(m3u8_json, session)
    await download_video(title, author, urls, session)


async def get_videos(start_url, page_num, session):
    tasks = []
    for page in range(page_num):
        url = start_url.format(page + 1)
        headers = get_headers()
        headers['Referer'] = start_url.split('?')[0]

        async with session.get(url, headers=headers) as response:
            html = await response.text()
            html = etree.HTML(html)
            video_urls = html.xpath("//div[@class='list-content-item']/a/@href")
            base_url = 'https://www.acfun.cn'
            for video_url in video_urls:
                video_url = urljoin(base_url, video_url)
                tasks.append(get_signal_video(video_url, session))

    await asyncio.gather(*tasks)


async def main(page_num):
    start_url = 'https://www.acfun.cn/v/list135/index.htm?page={}'
    print('正在启动 A站 视频爬虫...')

    async with aiohttp.ClientSession() as session:
        await get_videos(start_url, page_num, session)
    print('所有视频抓取完毕！')


if __name__ == '__main__':
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main(1))
