#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 微软招聘数据基于Redis存入MongoDB.py
Author      : wzw
Date Created: 2025/1/20
Description : Add your script's purpose here.
"""
import hashlib
import time
import redis
import random
import pymongo
import requests
import html2text
from jsonpath import jsonpath


class MicrosoftJob:
    url = "https://gcsservices.careers.microsoft.com/search/api/v1/search"
    params = {
        'q': '',  # 关键词
        "l": "en_us",  # 语言
        "pg": "1",  # 页码
        "pgSz": "20",  # 每页显示数量
        "o": "Relevance",  # 排序方式（包括Relevance, Recent）
        "flt": "true",  # 是否启用过滤器（默认启用）
    }
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Referer': 'https://jobs.careers.microsoft.com/'
    }

    def __init__(self, keyword, sort_mode='Relevance'):
        if not keyword:
            del self.params['q']
        self.params['o'] = sort_mode
        self.mongo_client = pymongo.MongoClient(host='localhost', port=27017)
        self.db = self.mongo_client['spider_test']['microsoft_job']
        self.job_url = 'https://gcsservices.careers.microsoft.com/search/api/v1/job/{}?lang=en_us'
        self.redis_client = redis.Redis()

    @staticmethod
    def html2md(html_text):
        # 数据为空就返回 None
        if not html_text:
            return None

        # 使用 html2text 转换 HTML 为 Markdown 格式
        html_converter = html2text.HTML2Text()
        html_converter.ignore_links = False  # 如果希望保留链接
        markdown_text = html_converter.handle(html_text)
        return markdown_text

    # 将获取的数据打包成md5
    @staticmethod
    def trans2md5(value):
        md5_hash = hashlib.md5(str(value).encode('utf-8')).hexdigest()
        return md5_hash

    def __get_base_info(self, page):
        try:
            self.params['pg'] = str(page)
            responses = requests.get(self.url, headers=self.headers, params=self.params)
            base_data = responses.json()
        except Exception as e:
            print("获取基本信息时发生错误：", e)
            return None

        # 进行第一次请求，获取岗位基本信息
        base_data = jsonpath(base_data, '$..jobs[*]')
        for base in base_data:
            try:
                job_info = {}
                job_info['job_id'] = base['jobId']
                job_info['title'] = base['title']
                job_info['post_time'] = base['postingDate']
                job_info['job_url'] = self.job_url.format(base['jobId'])

                job_info['flexibility'] = base['properties']['workSiteFlexibility']
                job_info['profession'] = base['properties']['profession']
                job_info['employment_type'] = base['properties']['employmentType']
                job_info['education_level'] = base['properties']['educationLevel']

                # print(job_info)
                yield job_info
            except Exception as e:
                print("获取基本信息时发生错误：", e)
                continue

    def __get_detail_info(self, job_url):
        print(f"开始抓取：{job_url}")
        # 定义统一字段名称的结构
        detail_info = {
            'city': None,
            'state': None,
            'country': None,
            'description': None,
            'qualifications': None,
            'responsibilities': None
        }

        try:
            # 进行第二次请求，获取岗位详细信息
            responses = requests.get(job_url, headers=self.headers)
            detail_data = responses.json()
        except Exception as e:
            print("获取详细信息时发生错误：", e)
            return detail_info

        # 获取岗位详细信息
        try:
            detail = detail_data['operationResult']['result']
            detail_info['city'] = detail['primaryWorkLocation']['city']
            detail_info['state'] = detail['primaryWorkLocation']['state']
            detail_info['country'] = detail['primaryWorkLocation']['country']

            # 在调用 html2md 时，检查字段是否为 None
            detail_info['description'] = self.html2md(detail.get('description', ''))
            detail_info['qualifications'] = self.html2md(detail.get('qualifications', ''))
            detail_info['responsibilities'] = self.html2md(detail.get('responsibilities', ''))

            print(f"{job_url}抓取完成")
            return detail_info
        except Exception as e:
            print("获取详细信息时发生错误：", e)
            return detail_info

    def get_job_info(self, start=1, end=10):
        # 实际页数 1 - 126
        for page in range(start, end + 1):
            for base in self.__get_base_info(page):
                detail = self.__get_detail_info(base['job_url'])
                job_info = {**base, **detail}
                self.save2database(job_info)
                time.sleep(random.randint(1, 3))
            print(f"*" * 20 + " 第 {page} 页抓取完成 " + "*" * 20)

    def save2database(self, item):
        # 先把数据存到Redis中，防止重复抓取
        md5_value = self.trans2md5(item)  # 将处理好的md5的值保存到redis中
        # 如果一个数据结构对应的key包含冒号, 则redis会创建一个类似文件夹的数据结构
        result = self.redis_client.sadd('microsoft_job:filter', md5_value)

        if result:
            # 如果数据不存在，则插入到MongoDB中
            self.db.insert_one(item)
            print(f'保存成功: {item["job_url"]}')
        else:
            print('数据重复...')


if __name__ == '__main__':
    job = MicrosoftJob('')
    job.get_job_info(start=31, end=60)
