#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : Jaabz招聘网站数据入库.py
Author      : wzw
Date Created: 2025/1/17
Description : 改进原本爬虫代码，并加入存入数据库功能
"""

import csv
import re
import time
import json
import random
import pymysql
import requests
from lxml import html
from datetime import datetime, timedelta


class JaabzSpider:
    job_id = 1

    def __init__(self, start_url):
        self.url = start_url
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36',
        }
        self.conn = pymysql.connect(host='localhost', user='root', password='123456', db='spider_test')
        self.cursor = self.conn.cursor()
        self.create_table()

    def __del__(self):
        self.cursor.close()
        self.conn.close()

    @staticmethod
    def show_response_info(response):
        print("状态码:", response.status_code)
        print("响应内容的类型:", response.headers.get('Content-Type', '未知'))
        print("响应内容的大小:", len(response.content), "字节")
        print("响应文本预览:", response.text[:500])  # 输出响应的前500个字符

    def _test(self):
        try:
            resp = requests.get(self.url, headers=self.headers)
            self.show_response_info(resp)
            with open('test.html', 'w', encoding='utf-8') as f:
                f.write(resp.text)
        except Exception as e:
            print(f"Error occurred: {e}")

    @staticmethod
    def __calculate_time(delta_str):
        # 使用正则表达式解析输入的时间增量
        match = re.match(r'(\d+) (.*) ago', delta_str, re.IGNORECASE)
        if match:
            value = int(match.group(1))
            unit = match.group(2).lower()
            # print(value, unit)
            # 获取当前时间
            now = datetime.now()

            # 根据单位进行计算
            if 'month' in unit:  # 处理月份
                month = now.month - 1 - value
                year = now.year + month // 12
                month = month % 12 + 1
                day = min(now.day, [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1])
                new_date = now.replace(year=year, month=month, day=day)
                return new_date.strftime('%Y-%m-%d %H:00')

            elif 'day' in unit:  # 处理天数
                new_date = now - timedelta(days=value)
                return new_date.strftime('%Y-%m-%d %H:00')

            elif 'hour' in unit:  # 处理小时数
                new_time = now - timedelta(hours=value)
                return new_time.strftime('%Y-%m-%d %H:00')

            elif 'week' in unit:  # 处理周数
                new_date = now - timedelta(weeks=value)
                return new_date.strftime('%Y-%m-%d %H:00')

            else:  # 处理分钟数/秒数
                new_time = now
                return new_time.strftime('%Y-%m-%d %H:00')

        return None

    @staticmethod
    def flattened_data(data):
        if data['overview']['release_time'] is None:
            release_time = None
        else:
            release_time = datetime.strptime(data['overview']['release_time'], '%Y-%m-%d %H:%M').date()  # 转换为 DATE 格式

        # 扁平化处理
        flattened_data = {
            'job_id': data['job_id'],
            'title': data['overview']['title'],
            'area': data['overview']['area'],
            'experience': data['overview']['experience'],
            'flexibility': data['overview']['flexibility'],
            'release_time': release_time,
            'job_type': data['overview']['job_type'],
            'job_url': data['overview']['job_url'],
            'skills': ', '.join(data['require']['skills']),
            'industries': ', '.join(data['require']['industries']),
            'company_name': data['company_info']['company_name'],
            'company_url': data['company_info']['company_url'],
            'details': data['details']
        }
        return flattened_data

    @staticmethod
    def save2json(data, page, filename=''):
        if not filename:
            filename = f'result/page{page}_Jaabz数据_{time.strftime("%Y-%m-%d", time.localtime())}.json'
        with open(filename, 'w', encoding='utf-8') as json_file:
            json.dump(data, json_file, indent=4, ensure_ascii=False)
        print(f"JSON数据已保存到 {filename}")

    @staticmethod
    def save2csv(data_list, page, filename=''):
        if not filename:
            filename = f'result/page{page}_Jaabz数据_{time.strftime("%Y-%m-%d", time.localtime())}.csv'
        headers = ['job_id', 'title', 'area', 'experience', 'flexibility', 'release_time', 'job_type', 'job_url',
                   'skills', 'industries', 'company_name', 'company_url', 'details']
        with open(filename, 'w', newline='', encoding='utf-8') as csv_file:
            csv_writer = csv.DictWriter(csv_file, fieldnames=headers, delimiter='|')
            csv_writer.writeheader()
            for data in data_list:
                data = JaabzSpider.flattened_data(data)
                data['details'] = data['details'].replace('\n', ' ')
                csv_writer.writerow(data)
        print(f"CSV数据已保存到 {filename}")

    def create_table(self):
        create_sql = '''
                CREATE TABLE IF NOT EXISTS Jaabz (
                    job_id INT PRIMARY KEY AUTO_INCREMENT, 
                    title VARCHAR(255) NOT NULL, 
                    area VARCHAR(255), 
                    experience VARCHAR(255), 
                    flexibility VARCHAR(255), 
                    release_time DATE, 
                    job_type VARCHAR(255), 
                    job_url VARCHAR(255) UNIQUE NOT NULL, 
                    skills VARCHAR(255), 
                    industries VARCHAR(255), 
                    company_name VARCHAR(255), 
                    company_url VARCHAR(255), 
                    details TEXT
                    );
                '''
        try:
            self.cursor.execute(create_sql)
            print("创建表成功/表已存在")
            self.conn.commit()
        except Exception as e:
            print(f"创建表失败: {e}")
            self.conn.rollback()

    def insert_data(self, data):
        insert_sql = '''INSERT INTO Jaabz value(0, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);'''
        try:
            self.cursor.execute(insert_sql, data[1:])
            self.conn.commit()
        except Exception as e:
            print(f"插入数据失败: {e}")
            self.conn.rollback()

    def save2mysql(self, data):
        flattened_data = JaabzSpider.flattened_data(data)
        flattened_data['job_id'] = 0
        data = tuple(flattened_data.values())
        self.insert_data(data)

    def get_job_url(self, page=1):
        # 处理页面网址页数
        self.url = re.sub(r'page=(\d+)', f'page={page}', self.url)
        print(f"正在获取第 {page} 页的岗位网址 {self.url}")
        jobs = None

        try:
            resp = requests.get(self.url, self.headers)
            # 解析网页
            web_content = resp.content
            tree = html.fromstring(web_content)
            # 获取工作列表
            jobs = tree.xpath("//div[@class='col-xl-3 col-lg-3 col-md-6 col-sm-12 col-12']")
        except Exception as e:
            print(f"获取第 {page} 页的岗位网址失败: {e}")

        if jobs is not None:
            joint_url_list = []
            for job in jobs:
                job_url = job.xpath('.//h6/a/@href')  # 使用@href来提取href属性
                job_url = job_url[0] if job_url else None
                if job_url:
                    joint_url_list.append(job_url)
            return joint_url_list
        return []

    def parse_job_info(self, job_url):
        """获取具体信息"""
        data = {}
        data['job_id'] = self.job_id

        # 构建详情页结构树
        resp = requests.get(job_url, self.headers)
        web_content = resp.content
        tree = html.fromstring(web_content)
        body = tree.xpath("//div[@class='box-border-single']")[0]
        other = tree.xpath("//div[@class='col-lg-4 col-md-12 col-sm-12 col-12 pl-40 pl-lg-15 mt-lg-30']")[0]

        # 获取工作标题和地区
        title = body.xpath('.//h1/text()')[0].strip()
        area = body.xpath('.//h1/small/text()')[0].strip()

        # 获取工作灵活性和发布时间
        flexibility = body.xpath(".//div[@class='mt-0 mb-15']/strong/text()")[0].split('&')
        flexibility = [i.strip() for i in flexibility]
        flexibility = ' & '.join(flexibility)
        release_time = body.xpath(".//span[@class='card-time']/text()")[0].strip()
        release_time = self.__calculate_time(release_time)

        # 获取工作经验和职位类型
        experience = body.xpath(".//strong[@class='small-heading']/text()")[0].strip()
        job_type = body.xpath(".//strong[@class='small-heading']/text()")[1].strip()

        # 获取公司网址和名称
        company = other.xpath(".//div[@class='sidebar-heading']")[0]
        company_url = company.xpath('.//a/@href')[0]
        company_name = company.xpath('.//a/text()')[0].strip()

        # 获取技能和行业
        skills = other.xpath(".//div[2]//a/text()")
        industries = other.xpath(".//div[3]//a/text()")

        # 构建数据字典
        overview = {}
        overview['title'] = title
        overview['area'] = area
        overview['experience'] = experience
        overview['flexibility'] = flexibility
        overview['release_time'] = release_time
        overview['job_type'] = job_type
        overview['job_url'] = job_url

        company_info = {}
        company_info['company_name'] = company_name
        company_info['company_url'] = company_url

        require = {}
        require['skills'] = skills
        require['industries'] = industries

        data['overview'] = overview
        data['require'] = require
        data['company_info'] = company_info

        details = '\n'.join(body.xpath('.//section/div')[0].itertext()).strip()
        details = details.replace('"', "'")
        data['details'] = details

        return data

    def get_jobs(self, page):
        # 获取当前页面的所有岗位详情页网址
        jobs_info_list = []
        job_url_list = self.get_job_url(page)
        self.headers['Referer'] = self.url

        # 获取每个岗位详情页的信息
        for job_url in job_url_list:
            if job_url is None:
                print("没有更多数据了")
                break
            job_info = self.parse_job_info(job_url)
            jobs_info_list.append(job_info)
            self.job_id += 1
            self.save2mysql(job_info)
            print(f"第 {page} 页第 {job_url_list.index(job_url) + 1} 个岗位{job_url}抓取完成")

        # # 保存数据
        # self.save2csv(jobs_info_list, page)
        # self.save2json(jobs_info_list, page)

        del self.headers['Referer']
        print(f'第{page}页抓取完成')

    def main(self, start_page, end_page):
        for page in range(start_page, end_page + 1):
            try:
                self.get_jobs(page)
                time.sleep(random.randint(1, 3))
            except Exception as e:
                print(f"第{page}页抓取失败，错误信息为{e}")


if __name__ == '__main__':
    # url = f'https://jaabz.com/jobs/category/networking?page=1'    # 网络工程师（1，82）
    url = 'https://jaabz.com/jobs/category/programming?page=1'  # 程序员（1,463）
    jaabz_spider = JaabzSpider(url)
    jaabz_spider.main(50, 100)
