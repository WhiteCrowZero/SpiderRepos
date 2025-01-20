#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : BOSS直聘_查询部分.py
Author      : wzw
Date Created: 2025/1/19
Description : 使用 selenium 模拟在 BOSS直聘 查询指定岗位
"""

"""
待解决问题
1. 查询结果页面，如何获取到所有岗位的信息，并保存到文件中
2. 使用selenium极易被反爬，如何应对反爬的验证码
3. 查询访问链接时出现极大的问题，不知道为什么，链接在几秒之间不断转换，之后才变成正常的链接

"""

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class BOSS:
    url = 'https://www.zhipin.com/'
    headers = {
        'User-Agent': "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/98.0.4758.102 Safari/537.36",
        'Referer': 'https://www.zhipin.com/',
    }

    def __init__(self, job_name: str = '爬虫', city: str = ''):
        self.job_name = job_name
        self.city = city
        self.driver = webdriver.Chrome()

    def search_job(self):
        self.driver.get(self.url)
        self.driver.maximize_window()  # 最大化窗口，方便定位元素，这行代码不能少

        # 切换城市和输入岗位名称
        self.switch_city()
        self.input_job_name()
        print("查询岗位：", self.job_name)

    def __del__(self):
        self.driver.quit()

    def input_job_name(self):
        # 等待查询框出现
        query = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//input[@class='ipt-search']"))
        )
        query.send_keys(self.job_name)
        query.send_keys('\n')  # 进行查询，实际点击按钮也可以

    def switch_city(self):
        # 如果城市为空，默认是网站自动定位的位置
        if not self.city:
            print('选择城市： 自动定位')
            return

        city = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//p[@class='nav-city-box']"))
        )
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
        nation.click()
        print('选择城市： 全国')

    def _switch2city(self):
        city_input = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//div[@class='city-query-input']/input"))
        )
        city_input.send_keys(self.city)

        try:
            # 获取下拉列表中的待选择城市（这个实际等待时间会长一些，也不清楚原因，明明浏览器很快就显示出来了）
            city_choices = WebDriverWait(self.driver, 10).until(
                EC.presence_of_all_elements_located((By.XPATH, "//div[@class='city-query-input']/ul/li/a"))
            )
            print('找到以下城市：', [choice.text for choice in city_choices])

            if not city_choices:
                print('未找到该城市')
                return

            # 选择第一个城市
            city = city_choices[0]
            print("选择城市（默认第一个）：", city.text)
            city.click()

        except Exception as e:
            print('切换城市时发生错误：', e)


if __name__ == '__main__':
    boss = BOSS('python', '全国')
    boss.search_job()
    time.sleep(10)
    boss.driver.get_log('browser')

    boss.driver.back()
    boss.city = '北京'
    boss.search_job()
    time.sleep(10)
    boss.driver.get_log('browser')
