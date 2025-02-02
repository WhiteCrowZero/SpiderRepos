#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 使用代理抓取当当网数据.py
Author      : wzw
Date Created: 2025/1/31
Description : Add your script's purpose here.
"""

import pymongo
import logging
import requests
import threading
from lxml import etree
from queue import Queue
from fake_useragent import UserAgent

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


class DangDangShop:
    def __init__(self, keyword='python'):
        self.keyword = keyword
        self.url = f'https://search.dangdang.com/?key={keyword}&act=input'
        self.headers = {'User-Agent': UserAgent().random}
        self.ip_url = 'https://dps.kdlapi.com/api/getdps/...'

        # 初始化队列
        self.proxy_queue = Queue()  # 代理 IP 队列
        self.url_queue = Queue()  # URL 队列

        # MongoDB 连接
        self.mongo_client = pymongo.MongoClient()
        self.collection = self.mongo_client['spider_test']['dangdang_shop']

    def get_ip(self):
        """获取代理 IP 并放入队列"""
        try:
            proxy_ip = requests.get(self.ip_url).text.strip()
            if proxy_ip:
                self.proxy_queue.put(proxy_ip)
                logging.info(f'成功获取代理 IP: {proxy_ip}')
            else:
                logging.warning('获取代理 IP 失败: 返回为空')
        except Exception as e:
            logging.error(f'获取代理 IP 失败: {e}')

    def get_available_proxy(self):
        """从队列中获取一个可用的代理 IP"""
        if self.proxy_queue.empty():
            self.get_ip()  # 如果队列为空，获取一个新的代理 IP
        return self.proxy_queue.get()

    def mark_proxy_unavailable(self, proxy_ip):
        """标记代理 IP 为不可用，并移除"""
        logging.info(f'移除失效代理 IP: {proxy_ip}')
        # 不需要显式移除，因为队列的 get() 已经移除了该 IP

    def reuse_proxy(self, proxy_ip):
        """将可用的代理 IP 重新放回队列"""
        self.proxy_queue.put(proxy_ip)
        logging.info(f'代理 IP 复用: {proxy_ip}')

    def get_goods_list(self):
        """从 URL 队列中获取 URL 并请求数据"""
        while True:
            proxy_ip = self.get_available_proxy()
            url = self.url_queue.get()

            try:
                proxies = {
                    "http": f"http://{proxy_ip}",
                    "https": f"http://{proxy_ip}"
                }
                self.headers['User-Agent'] = UserAgent().random
                response = requests.get(url, headers=self.headers, proxies=proxies, timeout=5)
                if response.status_code == 200:
                    # 解析并保存数据
                    for item in self.parse_iterator(response):
                        self.save_info(item)
                    # 请求成功，复用代理 IP
                    self.reuse_proxy(proxy_ip)
                    logging.info(f'请求成功: {url}, 使用代理 IP: {proxy_ip}')
                else:
                    # 请求失败，将 URL 重新放回队列
                    self.url_queue.put(url)
                    self.mark_proxy_unavailable(proxy_ip)
                    logging.warning(
                        f'状态码异常: {response.status_code}, 移除代理 IP: {proxy_ip}, URL 重新放回队列: {url}')
            except Exception as e:
                # 请求失败，将 URL 重新放回队列
                self.url_queue.put(url)
                self.mark_proxy_unavailable(proxy_ip)
                logging.error(f'请求失败: {url}, 错误: {e}, 移除代理 IP: {proxy_ip}, URL 重新放回队列: {url}')
            finally:
                self.url_queue.task_done()

    def parse_iterator(self, response):
        """解析响应并保存数据"""
        tree = etree.HTML(response.text)
        li_list = tree.xpath("//ul[@class='bigimg']/li")
        for li in li_list:
            item = {
                'goods_name': li.xpath("./a/@title")[0] if li.xpath("./a/@title") else '空',
                'goods_price': li.xpath("p[@class='price']/span[1]/text()")[0] if li.xpath(
                    "p[@class='price']/span[1]/text()") else '空'
            }
            yield item

    def save_info(self, item):
        """保存数据到 MongoDB """
        self.collection.insert_one(item)
        logging.info(f'保存数据: {item}')

    def get_page_url(self, response):
        """从首页中获取商品的最大页数，并生成每页的URL"""
        tree = etree.HTML(response.text)
        max_page = tree.xpath("//ul[@name='Fy']/li[last()-2]/a/text()")[0]
        if max_page:
            for page in range(1, int(max_page) + 1):
                url = f'https://search.dangdang.com/?key={self.keyword}&act=input&page_index={page}'
                self.url_queue.put(url)
        else:
            self.url_queue.put(self.url)

    def main(self):
        """主函数，启动爬虫"""
        response = requests.get(self.url, headers=self.headers)  # 获取首页信息
        self.get_page_url(response)  # 根据首页的最大页数，生成所有页的url

        # 启动多个线程进行请求
        threads = []
        for _ in range(5):  # 启动 5 个线程
            t = threading.Thread(target=self.get_goods_list)
            t.daemon = True
            t.start()
            threads.append(t)

        # 等待所有任务完成
        self.url_queue.join()
        logging.info('所有任务完成')


if __name__ == '__main__':
    dd_shop = DangDangShop()
    dd_shop.main()
