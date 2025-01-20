#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : B站爬虫.py
Author      : wzw
Date Created: 2025/1/17
Description : 模仿ACG助手，逐步实现其各个功能，比如字幕、弹幕、视频抓取等等，完成对B站全面分析抓取
"""

"""
待改进问题：
1. cookie动态化
2. 合并视频和音频成为完整的音视频
3. 评论获取
4. 高码率视频下载
"""

import re
import bs4
import json
import requests
from jsonpath import jsonpath


def extract_json_from_js(html_content: str, pattern) -> dict:
    """从网页的 JavaScript 中提取 JSON 信息。"""
    match = re.search(pattern, html_content, re.DOTALL)

    if match:
        json_str = match.group(1)  # 提取 JSON 字符串部分
        try:
            # 转换为 Python 字典
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            print(f"JSON 解码错误: {e}")

    return None


def get_base_info(url):
    """请求视频页，获取最基本的信息"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    }

    response = requests.get(url, headers=headers)

    # # cookie目前无法获取，为空
    # # 无法给下面的字幕请求提供动态的cookie，对于字母请求，cookie是必须的，否则请求到的字幕信息为空
    # print(response.cookies)
    # cookies = requests.utils.dict_from_cookiejar(response.cookies)
    # print(cookies)

    soup = bs4.BeautifulSoup(response.text, 'lxml')
    script_tags = soup.find_all('script')
    pattern = r'window\.__INITIAL_STATE__\s*=\s*({.*?});'
    base_data = extract_json_from_js(script_tags[4].text, pattern=pattern)
    return base_data


def get_video_info(base_data):
    # 视频基本信息
    bvid = base_data.get('bvid')
    aid = base_data.get('aid')
    cid = base_data.get('cid')

    # 视频标题和封面
    video_info = jsonpath(base_data, '$..videoData')[0]
    title = video_info.get('title')
    pic = video_info.get('pic')

    video_info = {
        'bvid': bvid,
        'aid': aid,
        'cid': cid,
        'title': title,
        'pic': pic,
    }
    print(f'视频基本数据：{video_info}')
    return video_info


def get_subtitle(aid, cid, bvid):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Referer': 'https://www.bilibili.com/video/{}'.format(bvid),
        'Cookie': "buvid3=FC3F9C95-5406-8A81-5741-8FFC4AC3BC7743476infoc; b_nut=1729567743; _uuid=85B7ADCB-37AD-FCD3-710D10-CF878D6BA8D444347infoc; buvid4=05EFEE9C-355D-FFE8-2878-154830C61C4244572-024102203-yYZ%2BxhRupPZmcaMcUsZnTA%3D%3D; buvid_fp=831458c9fa4270b79cbab9dc976b58fd; header_theme_version=CLOSE; iflogin_when_web_push=0; DedeUserID=3493079742941623; DedeUserID__ckMd5=b0c2759b6b212f7a; enable_web_push=DISABLE; rpdid=|(u)YRJlYJYk0J'u~kmlY~)lu; hit-dyn-v2=1; CURRENT_BLACKGAP=0; fingerprint=06a65751b02f493a56ab8158ccdc68a7; LIVE_BUVID=AUTO7817344504142297; home_feed_column=5; browser_resolution=1699-907; PVID=2; CURRENT_QUALITY=0; SESSDATA=8f205f58%2C1752505975%2C7e542%2A11CjDt0WDxFYzjv6Qt1cVADpAKfbjS0kiZRqGAYm4aIVSFFUQ5hEiggp1ZL9Wqg5PK0fASVjVzRzdaMnJXT0xvdk9BaVdvUzU2LXp2elllczJ5N01qRGRSQXdvTmdfa1hOMHJzc28xMXJybUZyakdheHNHTS16UU9ZeThieVc3Wk1CSEhYSEwyWEpnIIEC; bili_jct=0ae985231390da652c6bfeaf713951fd; sid=4qb0a8lf; b_lsid=105A36538_1946E24F0C4; CURRENT_FNVAL=4048; bp_t_offset_3493079742941623=1022973897517039616; bili_ticket=eyJhbGciOiJIUzI1NiIsImtpZCI6InMwMyIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3MzcyNzczODUsImlhdCI6MTczNzAxODEyNSwicGx0IjotMX0.0rTGqYm4eAhJXgqZAh0hm9a_x5h00rSIv04BK6MHyxg; bili_ticket_expires=1737277325"
    }

    # 获取视频的字幕信息的临时url
    temp_url = 'https://api.bilibili.com/x/player/wbi/v2?aid={}&&cid={}'
    temp_url = temp_url.format(aid, cid)
    print(f"临时中转url: {temp_url}")

    # 获取字幕url
    responses = requests.get(temp_url, headers=headers)
    subtitle_url = jsonpath(responses.json(), '$..subtitle_url')[0]
    subtitle_url = 'https:' + subtitle_url
    print(f"字幕url: {subtitle_url}")

    # 获取字幕信息
    subtitle_json = requests.get(subtitle_url).json()
    return subtitle_json


def save2json(filename, data):
    with open(f'result/{filename}_subtitle.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    print('字幕信息已保存至json文件')


def save2txt(filename, data):
    with open(f'result/{filename}_subtitle.txt', 'w', encoding='utf-8') as f:
        lines = jsonpath(data, '$..content')
        for line in lines:
            line = line.strip(' ♪')
            f.write(line + '\n')
    print('字幕信息已保存至txt文件')


def parse_video_info(video_urls, headers, filename):
    video_url = video_urls[0]
    print(f"视频url: {video_url}")
    response = requests.get(video_url, headers=headers)
    with open(f'result/{filename}.mp4', 'wb') as f:
        f.write(response.content)
    print('视频下载完成')


def parse_sound_info(video_urls, headers, filename):
    sound_url = video_urls[6]
    print(f"音频url: {sound_url}")
    response = requests.get(sound_url, headers=headers)
    with open(f'result/{filename}.mp3', 'wb') as f:
        f.write(response.content)
    print('音频下载完成')


def get_video_and_sound(url, filename='test'):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Referer': url
    }

    response = requests.get(url, headers=headers)
    soup = bs4.BeautifulSoup(response.text, 'lxml')
    script_tags = soup.find_all('script')
    # print(script_tags[3].text)

    pattern = r'window.__playinfo__=({.*})'
    base_data = extract_json_from_js(script_tags[3].text, pattern=pattern)
    video_urls = jsonpath(base_data, '$..baseUrl')

    parse_video_info(video_urls, headers, filename)
    parse_sound_info(video_urls, headers, filename)


def main(url):
    base_data = get_base_info(url)
    if not base_data:
        print('获取视频数据失败')
        return
    video_info = get_video_info(base_data)

    # 字幕
    subtitle_json = get_subtitle(video_info['aid'], video_info['cid'], video_info['bvid'])
    save2json(video_info['title'], subtitle_json)
    save2txt(video_info['title'], subtitle_json)

    # 视频和音频
    get_video_and_sound(url, video_info['title'])


if __name__ == '__main__':
    start_url = 'https://www.bilibili.com/video/BV1uHqpYmEyq'
    main(start_url)
