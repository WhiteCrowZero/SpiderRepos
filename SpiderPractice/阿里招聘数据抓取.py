#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : ali_recruitment_scraper.py
Author      : wzw
Date Created: 2025/1/18
Description : 目标网站：https://talent.taotian.com/off-campus/position-list?lang=zh，爬取阿里相关招聘信息

"""
import time
import pymysql
import requests

"""
待改进问题：
1. self.api_url = 'https://talent.taotian.com/position/search?_csrf=8692f065-0120-4e52-b469-632bc67c9fed'
_csrf=8692f065-0120-4e52-b469-632bc67c9fed 这个参数需要动态获取
2. Cookie参数需要动态获取

"""


class ALiJob:
    def __init__(self):
        self.db = pymysql.connect(host='localhost', user='root', password='123456', db='spider_test', charset='utf8mb4')
        self.cursor = self.db.cursor()
        self.api_url = 'https://talent.taotian.com/position/search?_csrf=8692f065-0120-4e52-b469-632bc67c9fed'
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
            'Referer': 'https://talent.taotian.com/off-campus/position-list?lang=zh',
            "Cookie": "prefered-lang=zh; XSRF-TOKEN=8692f065-0120-4e52-b469-632bc67c9fed; SESSION=OTAzMTg4MkE0MzEzMUFBMzY4QkMxNUQwMjY3QkI4QUQ=; isg=BHNzJtcjEJEMtNzFCBNLJKAPAnedqAdq3mG9zCUR7BL5JJLGrXx6uDr33tTKn19i; tfstk=gQrqDabn1iIVyL2UNkmwYK9R6SoxXc5BmlGsIR2ihjcm1ZBwb7ynSh_xcAja17ggcmwba5PUOqqfk-wMjRc-1jGblAjaZ7gmfrGjIKEzThtfMZeMbciGO6sCA-ejXcfQVTXGyKHsCFDD1nDkZcMN6Wk05-exXLpWswauHCScUBnij5morAkKjAcDoT8odbxmInDMZTl-IcxmSADkqxMpsAD0s8XrBbYms50cU0cvqSF9Ov0cIcJGtota9ql3nb-eeukchXsKZhVT2x02koGruqrr3qlny6TPVoV7IoZxywLIX8aU_PVl4nPanyViGufHbfaKQRDExMpEZoya4qUWiEDE0ju3m4v208ugzuobm1LLF8lm80a5ysgs0SzK9qbRw5yrG5qqrI5S1yw7m4PhN3Pt7rVqEDjPVCHl-yqTuCYZoYHrOTWyITO7aoXMEmT9W40nUX6xSFLtoYHrOTWyWF3vxYlCHVf.."
        }

    def __del__(self):
        # Close database connection
        self.cursor.close()
        self.db.close()

    def get_job_info(self, start_page, end_page):
        """Fetch job information from the API."""
        for page in range(start_page, end_page + 1):
            json_data = {
                "channel": "group_official_site",
                "language": "zh",
                "batchId": "",
                "categories": "",
                "deptCodes": [],
                "key": "",
                "pageIndex": page,
                "pageSize": 10,
                "regions": "",
                "subCategories": "",
                "shareType": "",
                "shareId": "",
                "myReferralShareCode": ""
            }

            response = requests.post(self.api_url, headers=self.headers, json=json_data)
            if response.status_code == 200:
                yield page, response.json().get('content', {}).get('datas', [])
            else:
                print(f"Failed to fetch data for page {page}: {response.status_code}")

    def parse_job_info(self, job_info_generator):
        """Parse and insert job information into the database."""
        for page, job_info_list in job_info_generator:
            for job_info in job_info_list:
                data = {
                    'title': job_info['name'],
                    'degree': job_info['degree'],
                    'experience': int(job_info['experience']['from']),
                    'publish_time': time.strftime("%Y-%m-%d", time.localtime(job_info['publishTime'] / 1000)),
                    'area': "/".join(job_info['workLocations']),
                    'job_url': 'https://talent.taotian.com' + job_info['positionUrl'],
                    'description': job_info['description'],
                    'requirement': job_info['requirement']
                }
                self.insert_job_info(tuple(data.values()))
            print(f"Page {page}: Inserted jobs successfully...")

    def create_table(self):
        """Create the job table if it does not exist."""
        sql = """
            CREATE TABLE IF NOT EXISTS ali_job (
                job_id INT PRIMARY KEY AUTO_INCREMENT,
                title VARCHAR(255) NOT NULL,
                degree VARCHAR(255),
                experience INT,
                publish_time DATE,
                area VARCHAR(255),
                job_url VARCHAR(255) UNIQUE NOT NULL,
                description TEXT,
                requirement TEXT
            );
        """
        try:
            self.cursor.execute(sql)
            print('Table created successfully...')
        except Exception as e:
            print('Failed to create table:', e)

    def insert_job_info(self, *args):
        """Insert job information into the database."""
        sql = """INSERT INTO ali_job VALUE (0, %s, %s, %s, %s, %s, %s, %s, %s);"""
        try:
            # 执行插入语句
            self.cursor.execute(sql, *args)
            self.db.commit()
        except Exception as e:
            print('Failed to insert data:', e)
            self.db.rollback()

    def main(self, start_page=1, end_page=1):
        """Main function to control the flow."""
        self.create_table()
        job_info_generator = self.get_job_info(start_page, end_page)
        self.parse_job_info(job_info_generator)


if __name__ == '__main__':
    ali_job = ALiJob()
    ali_job.main(1, 10)
