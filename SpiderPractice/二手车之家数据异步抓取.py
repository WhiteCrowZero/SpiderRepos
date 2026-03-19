#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 二手车之家数据异步抓取.py
Author      : wzw
Date Created: 2025/1/28
Description : 使用异步的方式抓取 二手车之家数据
            分析思路:
                1.在首页中获取汽车id
                2.将获取到的汽车id拼接到api数据接口中
                3.保存数据
            问题：
                1. 没有使用连接池
                2. 没有使用代理，会被反爬
                3. 异步事件循环关闭时有问题，会报错
"""

import chardet
import asyncio
import aiohttp
import aioredis
from lxml import etree
from jsonpath import jsonpath
from fake_useragent import UserAgent
from motor.motor_asyncio import AsyncIOMotorClient


class Che168Spider:
    url = 'https://www.che168.com/china/a0_0msdgscncgpi1ltocsp{}exf4x0/'
    api_url = 'https://cacheapigo.che168.com/CarProduct/GetParam.ashx?specid={}'
    headers = {
        'User-Agent': UserAgent().random,
    }

    def __init__(self):
        self.redis_key = 'che168:specid'

    async def init_resources(self):
        self.session = aiohttp.ClientSession()
        self.redis = await aioredis.from_url('redis://localhost', decode_responses=True)
        self.mongo_client = AsyncIOMotorClient('mongodb://localhost:27017')
        self.db = self.mongo_client['spider_test']  # 数据库名
        self.collection = self.db['che168_info']  # 集合名

    async def close_resources(self):
        await self.session.close()
        await self.redis.close()
        self.mongo_client.close()

    @staticmethod
    async def parse_encode(response):
        content = await response.read()
        # 汽车之家会检测是否频繁请求, 如果频繁请求则将页面替换成UTF8编码格式并无法获取汽车id
        encoding = chardet.detect(content)['encoding']

        if encoding == 'GB2312' or encoding == 'ISO-8859-1':
            result = content.decode('gbk')
        else:
            result = content.decode(encoding)
            print('被反爬了...')
        return result

    async def get_specid(self, page):
        async with self.session.get(self.url.format(page), headers=self.headers) as resp:
            try:
                result = await self.parse_encode(resp)
                tree = etree.HTML(result)
                id_list = tree.xpath('//ul[@class="viewlist_ul"]/li/@specid')
                for specid in id_list:
                    # 使用异步 Redis 操作
                    # 这里 specid 本身具有唯一性，不需要再打包成 md5 了
                    is_member = await self.redis.sismember(self.redis_key, specid)
                    if not is_member:
                        await self.redis.sadd(self.redis_key, specid)
                        yield specid
                    else:
                        print('>>>重复数据:', specid)
            except Exception as e:
                print(f"第 {page} 分析 specid 时出现错误：{e}")

    async def get_car_info(self, specid):
        async with self.session.get(self.api_url.format(specid), headers=self.headers) as resp:
            result = await resp.json()
            param_data = jsonpath(result, '$..paramtypeitems')[0]
            # 数据不存在就返回 None
            if not param_data:
                print(f'{self.api_url.format(specid)}数据不存在...')
                return None

            # 提取基本参数
            base_param = {}
            temp_data = param_data[0]['paramitems']
            name_ls = jsonpath(temp_data, '$..name')
            value_ls = jsonpath(temp_data, '$..value')
            for name, value in zip(name_ls, value_ls):
                base_param[name] = value
            base_param['_id'] = specid  # 将 specid 作为 MongoDB 的主键
            return base_param

    async def save_car_info(self, item):
        try:
            # 使用 MongoDB 的 `update_one` 方法实现插入或更新
            result = await self.collection.update_one(
                {'_id': item['_id']},  # 以 `_id` 为唯一标识符
                {'$set': item},  # 更新文档内容
                upsert=True  # 如果文档不存在，则插入
            )
            if result.upserted_id:
                print(f"保存数据: {item['_id']}")
            else:
                print(f"---更新数据: {item['_id']}")
        except Exception as e:
            print(f"保存数据时出错: {e}")


# 主逻辑入口
async def main(page=1):
    spider = Che168Spider()
    # 初始化资源
    await spider.init_resources()

    # 执行爬虫逻辑
    for page in range(1, page + 1):
        async for specid in spider.get_specid(page):
            item = await spider.get_car_info(specid)
            # print(item)
            if not item:
                continue
            await spider.save_car_info(item)

    # 关闭资源
    await spider.close_resources()


if __name__ == '__main__':
    # 启动事件循环
    asyncio.run(main(10))
