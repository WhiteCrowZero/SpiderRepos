#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : blibli_barrage_spider.py
Author      : wzw
Date Created: 2025/2/19
Description : 抓取 bilibili 弹幕，并基于 Redis 去重后保存到 MySQL 数据库
"""

import re
import json
import random
import asyncio
import aiohttp
import aiomysql
import aioredis
from lxml import etree
from typing import Optional
from fake_useragent import UserAgent
from datetime import datetime, timedelta


class BlibliSpider:
    # 用于从页面中提取 JSON 数据的正则表达式
    BARRAGE_PATTERN = r"window.__INITIAL_STATE__\s*=\s*({.*?});"

    def __init__(self, url: str):
        self.url = url
        self.title = 'unknown'
        self.mysql_pool = None
        self.redis = None

    async def init_mysql(self):
        # 创建数据库链接池
        self.mysql_pool = await aiomysql.create_pool(
            host="localhost",
            port=3306,
            user="root",
            password="123456",
            db="bilibili",
            minsize=1,  # 最小连接数
            maxsize=10,  # 最大连接数
            autocommit=True
        )
        print("MySQL 数据库连接池已创建！")

        # 创建数据表
        async with self.mysql_pool.acquire() as conn:  # 获取连接
            async with conn.cursor() as cursor:
                create_table_sql = """
                    CREATE TABLE IF NOT EXISTS barrage (
                        id BIGINT PRIMARY KEY,            -- 数据唯一标识符
                        video_id BIGINT,                  -- 数据视频编号
                        timestamp FLOAT,                  -- 时间戳（使用浮点数存储）
                        mode INT,                         -- 模式（整数）
                        font_size INT,                    -- 字体大小
                        color VARCHAR(15),                -- 字体颜色（HEX值，最多15个字符）
                        user_hash VARCHAR(32),            -- 用户哈希（长度32）
                        content TEXT,                     -- 内容文本
                        send_time DATETIME               -- 发送时间（日期时间格式）
                    );
                """

                await cursor.execute(create_table_sql)
                print("数据表 `barrage` 已检查/创建！")

    async def init_redis(self):
        self.redis = await aioredis.from_url(
            "redis://localhost",
            encoding="utf-8",
            decode_responses=True
        )
        print("Redis 数据库连接池已创建！")

    async def redis_deduplication(self, id, expire=86400):
        """检查数据是否已存在，并标记已处理"""
        redis_key = f"barrage:{id}"  # 生成 Redis key
        exists = await self.redis.exists(redis_key)  # 检查 Redis 是否已存在

        if exists:
            print(f"跳过重复数据：{id}")
            return False  # 数据已存在，跳过

        # 记录这个数据，并设置过期时间（默认 1 天）
        await self.redis.set(redis_key, 1, ex=expire)
        return True  # 允许存入数据库

    async def save_barrage_mysql(self, data_list):
        """插入数据"""
        async with self.mysql_pool.acquire() as conn:
            async with conn.cursor() as cursor:
                sql = """
                        INSERT INTO barrage (
                            id, video_id, timestamp, mode, font_size, color, user_hash, content, send_time
                        ) VALUES (%s, %s,%s, %s, %s, %s, %s, %s, %s)
                    """
                # 单条插入
                for item in data_list:
                    # 数据去重
                    if not await self.redis_deduplication(item["id"]):
                        continue

                    try:
                        await cursor.execute(sql, (
                            item["id"], item["video_id"], item["timestamp"], item["mode"], item["font_size"],
                            item["color"], item["user_hash"], item["content"], item["send_time"]
                        ))
                        await conn.commit()
                    except Exception as e:
                        await conn.rollback()
                        print(f"插入数据失败：{item['id']}，错误：{e}")

    @staticmethod
    def get_headers(mode: str = 'pc') -> dict:
        """获取随机的请求头。如果 mode 为 'pc' 则确保 User-Agent 属于桌面端。"""
        ua = UserAgent()
        random_ua = ua.random
        if mode == 'pc':
            while not ('Windows' in random_ua or 'Macintosh' in random_ua):
                random_ua = ua.random
        return {'User-Agent': random_ua}

    @staticmethod
    def extract_json_from_js(html_content: str, pattern: str) -> Optional[dict]:
        """从网页的 JavaScript 中提取 JSON 信息。"""
        match = re.search(pattern, html_content, re.S)
        if match:
            json_str = match.group(1)  # 提取 JSON 字符串部分
            try:
                return json.loads(json_str)
            except json.JSONDecodeError as e:
                print(f"JSON 解码错误: {e}")
        return None

    async def update_title_and_path(self, session: aiohttp.ClientSession):
        """
        单独获取页面标题，并更新 self.title 和 self.save_path，
        确保后续操作使用正确的保存路径。
        """
        async with session.get(self.url, headers=self.get_headers()) as response:
            html_text = await response.text()
            html_tree = etree.HTML(html_text)
            title_list = html_tree.xpath('//h1/text()')

            if title_list:
                title = title_list[0].strip()
                # 清理非法字符
                self.title = re.sub(r'[\\/*?:"<>|! ]', '', title)

            return html_text

    async def get_video_id(self, session):
        html = await self.update_title_and_path(session)
        barrage_info = self.extract_json_from_js(html, self.BARRAGE_PATTERN)
        if not barrage_info:
            print(f'未提取到 {self.title} 视频信息')
            return None
        cid = barrage_info.get('cid')
        return cid

    async def get_barrage_url(self, cid, date):
        barrage_url = f'https://api.bilibili.com/x/v2/dm/web/history/seg.so?type=1&oid={cid}&date={date}'
        return barrage_url

    async def get_barrage(self, barrage_url, session, cookie):
        headers = self.get_headers()
        headers['Cookie'] = cookie
        async with session.get(barrage_url, headers=headers) as response:
            try:
                barrage_bytes = await response.read()
                if barrage_bytes:
                    return barrage_bytes
                else:
                    date = barrage_url.split('=')[-1]
                    print(f'{date} 日期的弹幕为空')
                    return None
            except Exception as e:
                print(f"获取弹幕失败: {e}")
                return None

    @staticmethod
    def parse_barrage_data(video_id, data):
        """
            解析 B 站的弹幕数据，并返回解析后的完整信息。

            先编辑 DmSegMobileReply.proto 里面的内容，然后运行下面的命令，生成相应的 DmSegMobileReply_pb2.py 文件：
            protoc --python_out=. DmSegMobileReply.proto
            然后把这个 DmSegMobileReply_pb2.py 导入进来，用来解析 blibli 弹幕

            :param data: 二进制弹幕数据
            :return: 包含完整弹幕信息的列表
        """
        from 日常练习 import DmSegMobileReply_pb2
        try:
            # 检查数据是否为 bytes
            if not isinstance(data, bytes):
                raise ValueError("ata 不是 protobuf 序列化的二进制数据！")
            # 检查数据长度
            if len(data) < 10:
                raise ValueError("data 数据过短，可能不完整！")

            # 创建解析对象
            danmaku_response = DmSegMobileReply_pb2.BilibiliDanmakuResponse()
            danmaku_response.ParseFromString(data)

            # 存储弹幕完整信息
            danmaku_list = []
            for elem in danmaku_response.elems:
                formatted_danmaku = {
                    "id": elem.id,
                    "video_id": video_id,  # 视频id
                    "timestamp": elem.progress / 1000,  # 直接存 float，去掉 "s"
                    "mode": elem.mode,
                    "font_size": elem.fontsize,
                    "color": f"#{elem.color:06X}",  # 弹幕颜色，使用 16 进制表示
                    "user_hash": elem.midHash,
                    "content": elem.content,  # 弹幕文本内容
                    "send_time": datetime.fromtimestamp(elem.ctime),  # 直接存 datetime 对象
                }
                danmaku_list.append(formatted_danmaku)
            return danmaku_list  # 返回完整数据

        except Exception as e:
            print(f"解析失败: {e}")
            return None

    @staticmethod
    def generate_date_list(start_date='', num_days=1, date_format="%Y-%m-%d"):
        """生成一个日期字符串列表。"""
        if not start_date:
            # 获取当前日期
            print('时间不符合格式，请输入正确的日期格式，如：2025-02-17。\n程序日期参数已替换成当前日期。')
            start_date = datetime.now().strftime("%Y-%m-%d")

        date_list = []
        current_date = datetime.strptime(start_date, "%Y-%m-%d")

        for _ in range(num_days):
            date_list.append(current_date.strftime(date_format))
            current_date += timedelta(days=1)

        return date_list

    async def download_single_barrage(self, session, cookie, video_id, date):
        barrage_url = await self.get_barrage_url(video_id, date)
        barrage_bytes = await self.get_barrage(barrage_url, session, cookie)
        if not barrage_bytes:
            print(f'没有成功获取弹幕字节数据')
            return

        try:
            barrage_data = self.parse_barrage_data(video_id, barrage_bytes)
            await self.save_barrage_mysql(barrage_data)
            await asyncio.sleep(random.randint(5, 10))
        except Exception as e:
            print(f'解析存入时发生错误：{e}')

    async def download_barrage(self, session, cookie, start_date, num_days, max_concurrent=5):
        # 获取弹幕（需要有效的 Cookie）
        date_list = self.generate_date_list(start_date, num_days)
        video_id = await self.get_video_id(session)
        semaphore = asyncio.Semaphore(max_concurrent)  # 限制并发数

        async def wrapped_download(date):
            async with semaphore:  # 控制并发数
                return await self.download_single_barrage(session, cookie, video_id, date)

        tasks = [wrapped_download(date) for date in date_list]
        await asyncio.gather(*tasks)


async def main(url: str, cookie: str, start_date: str = '', num_days: int = 1, max_concurrent=5):
    spider = BlibliSpider(url)
    init_tasks = [
        asyncio.create_task(spider.init_mysql()),
        asyncio.create_task(spider.init_redis()),
    ]
    await asyncio.gather(*init_tasks)

    async with aiohttp.ClientSession() as session:
        if start_date and num_days > 0:
            await spider.download_barrage(session, cookie, start_date, num_days, max_concurrent)


if __name__ == '__main__':
    url = 'https://www.bilibili.com/video/BV1iY4y1L74b/'
    # url = 'https://www.bilibili.com/video/BV1KXNHe1ECZ'

    # 请将以下 cookie 替换为有效的 Cookie 信息，否则可能无法获取 字幕/弹幕/多页评论 数据
    # cookie = ""
    cookie = ""
    date = '2022-06-17'
    num_days = 1
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main(url, cookie, date, num_days))
