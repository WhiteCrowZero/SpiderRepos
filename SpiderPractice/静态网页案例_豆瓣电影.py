#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 静态网页案例_豆瓣电影.py
Author      : wzw
Date Created: 2025/1/15
Description : 以 豆瓣电影TOP250 为例，练习静态网站的数据提取（Xpath语法） 和 requests 库的基本使用
"""

import requests
from lxml import etree

url = 'https://movie.douban.com/top250'

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0',
}

response = requests.get(url, headers=headers)
print(response.status_code)


def extract_first(item_list):
    """提取列表中的第一个元素，如果列表为空则返回 None"""
    return item_list[0] if item_list else None


html = etree.HTML(response.text)
movies = html.xpath("//div[@class='item']")  # 先抓取每个电影块作为父标签，然后在此基础上向下找每个电影的详细信息
for movie in movies:
    img_url = extract_first(movie.xpath(".//img/@src"))
    name = extract_first(movie.xpath(".//div[@class='hd']/a/span[1]/text()"))
    movie_url = extract_first(movie.xpath(".//div[@class='hd']/a/@href"))
    direct = extract_first(movie.xpath(".//div[@class='bd']/p/text()"))
    score = extract_first(movie.xpath(".//span[@class='rating_num']/text()"))
    quote = extract_first(movie.xpath(".//span[@class='inq']/text()"))

    print(img_url, name, movie_url, direct.strip() if direct else None, score, quote)
