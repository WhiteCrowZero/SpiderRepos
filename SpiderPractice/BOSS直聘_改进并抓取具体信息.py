#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : BOSS直聘_改进并抓取具体信息.py
Author      : wzw
Date Created: 2025/1/23
Description : 改进：
                1. 设置浏览器不被检测
                2. 添加随机延时（在每个输入和点击前）和重试机制
                3. 设置随机headers
                4. 抓取具体信息
            问题：
                1. 抓取时链接来回变动的问题仍没有解决
                2. 没有抓取具体的 requirement 和 description 信息
"""

import time
import redis
import random
import hashlib
from selenium import webdriver
from pymongo import MongoClient
from fake_useragent import UserAgent
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class BOSS:
    url = 'https://www.zhipin.com/'
    headers = {
        'User-Agent': UserAgent.random,  # 这里通过fake-useragent库随机生成
        'Referer': 'https://www.zhipin.com/',
    }

    def __init__(self, job_name: str = '爬虫', city: str = ''):
        # 设置基本信息
        self.job_name = job_name
        self.city = city

        # 配置浏览器
        self._set_options()

        # 设置数据库连接
        self.mongo_client = MongoClient('localhost', 27017)
        self.collection = self.mongo_client['spider_test']['boss_job']
        print('MongoDB 连接成功')
        self.redis_client = redis.Redis()
        print('Redis 连接成功')

    def _close(self):
        self.driver.close()
        self.driver.quit()
        self.mongo_client.close()
        print("程序结束")

    def _set_options(self):
        """设置浏览器相关参数"""
        # 设置跳过浏览器检测
        options = webdriver.ChromeOptions()
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option('excludeSwitches', ['enable-automation'])

        # 设置chrome内核路径
        chrome_service = Service(executable_path="D:\software\chromedriver-win64\chromedriver.exe")

        self.driver = webdriver.Chrome(service=chrome_service, options=options)

    @staticmethod
    def _get_md5(url: str) -> str:
        """获取url的md5值"""
        md5 = hashlib.md5()
        md5.update(url.encode('utf-8'))
        return md5.hexdigest()

    def _ensure_url(self, start_url):
        for i in range(5):
            time.sleep(random.randint(1, 2))
            start_url_copy = self.driver.current_url
            if start_url != start_url_copy:
                print("链接变动，重新获取链接")
                start_url = start_url_copy if len(start_url_copy) < len(start_url) else start_url
                return start_url
        return start_url

    def run(self, page_num: int = 1):
        if page_num > 10:
            page_num = 10
            print("最多只能抓取10页数据")
        elif page_num < 1:
            page_num = 1
            print("最少只能抓取1页数据")

        # 获取起始链接
        # 注意，网络不稳定时，这个链接来回变，特别讨厌
        start_url = self.search_job()
        start_url = self._ensure_url(start_url)
        # # 直接测试链接
        # start_url = 'https://www.zhipin.com/web/geek/job?query=%E7%88%AC%E8%99%AB&city=100010000'

        for page in range(1, page_num + 1):
            page_url = start_url + f'&page={page}'
            print('*' * 20 + f'开始抓取第 {page} 页数据' + '*' * 20)
            print("当前页网址：", page_url)

            job_list = self._get_job_url_list(page_url)
            for job_info in self._parse_job_detail(job_list):
                self._save_job_info(job_info)

            print('*' * 20 + f'第 {page} 页数据抓取完成' + '*' * 20)
            time.sleep(random.randint(3, 5))

        self._close()

    def search_job(self):
        """访问首页，进行查询"""
        self.driver.get(self.url)
        self.driver.maximize_window()  # 最大化窗口，方便定位元素，这行代码不能少

        # 切换城市和输入岗位名称
        self._switch_city()
        self._input_job_name()
        time.sleep(random.randint(3, 5))

        print("查询岗位：", self.job_name)
        print("查询城市：", self.city)
        time.sleep(random.randint(3, 5))
        return self.driver.current_url

    def _input_job_name(self):
        # 等待查询框出现
        query = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//input[@class='ipt-search']"))
        )

        time.sleep(random.randint(1, 3))
        query.send_keys(self.job_name)
        query.send_keys('\n')  # 进行查询，实际点击按钮也可以

    def _switch_city(self):
        # 如果城市为空或者自动定位，默认是网站自动定位的位置
        if not self.city or self.city == '自动定位':
            self.city = '自动定位'
            return

        city = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//p[@class='nav-city-box']"))
        )

        time.sleep(random.randint(1, 3))
        city.click()

        # 如果城市为全国，则选择全国，否则就查询其他城市
        if self.city == '全国':
            self._switch2nation()
        else:
            self._switch2city()

    def _switch2nation(self):
        # 选择全国，与选择城市逻辑不同，搜索全国搜索不出来，只能点击特定元素切换
        nation = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//ul[@class='hot-city-section__list']/li[1]"))
        )
        time.sleep(random.randint(1, 3))
        nation.click()

    def _switch2city(self):
        city_input = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//div[@class='city-query-input']/input"))
        )
        time.sleep(random.randint(1, 3))
        city_input.send_keys(self.city)

        try:
            # 获取下拉列表中的待选择城市（这个实际等待时间会长一些，也不清楚原因，明明浏览器很快就显示出来了）
            city_choices = WebDriverWait(self.driver, 10).until(
                EC.presence_of_all_elements_located((By.XPATH, "//div[@class='city-query-input']/ul/li/a"))
            )

            if not city_choices:
                print('未找到该城市')
                return

            print('找到以下城市（默认选择第一个）：', [choice.text for choice in city_choices])
            # 选择第一个城市
            city = city_choices[0]
            time.sleep(random.randint(1, 3))
            city.click()

        except Exception as e:
            print('切换城市时发生错误：', e)

    def _get_job_url_list(self, url):
        """获取查询结果页面的所有岗位链接"""
        self.driver.get(url)
        time.sleep(random.randint(3, 5))

        # 获取所有岗位链接
        job_list = WebDriverWait(self.driver, 10).until(
            EC.presence_of_all_elements_located((By.XPATH, "//ul[@class='job-list-box']/li"))
        )
        print('找到岗位数量：', len(job_list))
        time.sleep(random.randint(3, 5))
        return job_list

    def _parse_job_detail(self, job_list):
        for job in job_list:
            try:
                # 整体两个标签
                body = job.find_element(By.XPATH, './div[@class="job-card-body clearfix"]')
                footer = job.find_element(By.XPATH, './div[@class="job-card-footer clearfix"]')

                # 基本信息
                job_url = body.find_element(By.XPATH, './a').get_attribute('href')
                job_name = body.find_element(By.XPATH, './/span[@class="job-name"]').text
                area = body.find_element(By.XPATH, './/span[@class="job-area"]').text
                salary = body.find_element(By.XPATH, './/span[@class="salary"]').text
                company_name = body.find_element(By.XPATH, './/h3[@class="company-name"]/a').text
                company_type_list = body.find_elements(By.XPATH, './/ul[@class="company-tag-list"]/li')

                # 列表类型信息
                company_type = company_type_list[0].text
                company_scale = company_type_list[1].text
                skill_list = footer.find_elements(By.XPATH, './/ul[@class="tag-list"]/li')
                skills = ','.join([skill.text for skill in skill_list])
                benefits = footer.find_element(By.XPATH, './/div[@class="info-desc"]').text

                # # 打印岗位信息
                # print('岗位名称：', job_name)
                # print('岗位链接：', job_url)
                # print('岗位区域：', area)
                # print('岗位薪资：', salary)
                # print('公司名称：', company_name)
                # print('公司类型：', company_type)
                # print('岗位技能：', skill)
                # print('岗位福利：', benefits)
                # print('--------------------------------------------\n')

                # 保存岗位信息
                job_info = {
                    'job_name': job_name,
                    'area': area,
                    'salary': salary,
                    'job_url': job_url,
                    'company_name': company_name,
                    'company_type': company_type,
                    'company_scale': company_scale,
                    'skills': skills,
                    'benefits': benefits
                }
                yield job_info

            except Exception as e:
                print('获取岗位信息时发生错误：', e)
                continue

    def _save_job_info(self, job_info):
        """根据 Redis 先进行去重，然后保存岗位信息到 MongoDB 数据库"""
        # 先把数据存到Redis中，防止重复抓取
        # 注意，这里之所以不直接使用job_url因为这个网站的job_url会动态变化，所以只能使用这种内部信息拼接硬编码的方式来判断是否重复
        repeat_judge = job_info['job_name'] + job_info['area'] + job_info['salary'] + job_info['company_name']
        md5_value = self._get_md5(repeat_judge)  # 将处理好的md5的值保存到redis中
        result = self.redis_client.sadd('boss_job:filter', md5_value)

        try:
            if result:
                # 如果数据不存在，则插入到MongoDB中
                self.collection.insert_one(job_info)
            else:
                print('数据重复...')
        except Exception as e:
            print(f"保存岗位信息时发生错误: {e}")

    def close_login_frame(self):
        """未登录状态下浏览，会时不时蹦出登录弹窗，检测到登录弹窗就自动关闭"""
        # 关闭登录弹窗
        # //div[@class='boss-login-dialog-content']//i[@class='icon-close']
        pass


if __name__ == '__main__':
    boss = BOSS('爬虫', '全国')
    boss.run(page_num=10)
