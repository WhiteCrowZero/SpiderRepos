#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : Tencent招聘数据抓取.py
Author      : wzw
Date Created: 2025/1/18
Description : 抓取'https://careers.tencent.com/search.html'数据
"""

import time
import json
import pymysql
import requests


class TencentJob:
    url = "https://careers.tencent.com/tencentcareer/api/post/Query"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36'
    }

    def __init__(self, keyword, start_page=1, end_page=1):
        # 初始化数据库连接
        self.db = pymysql.connect(host='localhost', user='root', password='123456', db='spider_test')
        self.cursor = self.db.cursor()
        # 初始化参数
        self.keyword = keyword
        self.start_page = start_page
        self.end_page = end_page

    def __del__(self):
        self.cursor.close()
        self.db.close()

    def init_params(self, page):
        """初始化请求参数，包括时间戳，关键字，页数"""
        params = {
            "timestamp": str(int(time.time() * 1000)),
            "countryId": "",
            "cityId": "",
            "bgIds": "",
            "productId": "",
            "categoryId": "",
            "parentCategoryId": "",
            "attrId": "",
            "keyword": self.keyword,
            "pageIndex": str(page),
            "pageSize": "10",
            "language": "zh-cn",
            "area": "cn"
        }
        return params

    def get_work_info(self):
        for page in range(self.start_page, self.end_page + 1):
            params = self.init_params(page)
            response = requests.get(self.url, headers=self.headers, params=params).json()
            print(f'正在抓取第{page}页')
            job_list = response['Data']['Posts']
            yield job_list

    def create_table(self):
        sql = """
            CREATE TABLE IF NOT EXISTS tencent_job (
                id INT PRIMARY KEY AUTO_INCREMENT,
                job_name VARCHAR(100) NOT NULL,
                country_name VARCHAR(50),
                city_name VARCHAR(50),
                job_desc TEXT
            )
        """
        try:
            self.cursor.execute(sql)
            print('数据表创建成功...')
        except Exception as e:
            print(f'数据表创建失败: {e}')

    def insert_work_info(self, *args):
        sql = """insert into tencent_job value(%s, %s, %s, %s, %s);"""
        try:
            self.cursor.execute(sql, args)
            self.db.commit()
        except Exception as e:
            print('数据插入失败: ', e)
            self.db.rollback()

    def main(self):
        self.create_table()
        jobs_generator = self.get_work_info()
        for page, job_list in enumerate(jobs_generator):
            for job_info in job_list:
                job_name = job_info['RecruitPostName']
                country_name = job_info['CountryName']
                city_name = job_info['LocationName']
                job_desc = job_info['Responsibility']
                self.insert_work_info(0, job_name, country_name, city_name, job_desc)
            print(f'第{self.start_page + page}页数据插入完成...')
        print('数据抓取完成...')


if __name__ == '__main__':
    tc_job = TencentJob(keyword='python', start_page=1, end_page=10)
    tc_job.main()
