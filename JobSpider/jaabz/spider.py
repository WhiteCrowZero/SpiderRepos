import re
import requests
import json
from lxml import html
from openpyxl import Workbook
from openpyxl.reader.excel import load_workbook
from tools.WebHelper import WebHelper
from datetime import datetime, timedelta
from tools.SpiderHelper import SpiderHelper
from tools.TimeHelper import TimeHelper

"""
01:PYTHON_CORE
02:OBJECT_ORIENTED
03:PYTHON_ADVANCE
04:PROJECTO1
05:LINUX
06:DATA_MANAGE
07:CONCURRENT_NETWORK
08:PROJECT02
09:WEB_PRODUCTION
10:JAVASCRIPT
11:PROJECT03
12:DJANGO
13:REDIS
14:AJAX
15:PROJECT04
16:SOFTWARE_TESTING
17:MACHINE_LEARN
18:DEEP_LEARNING
19:COMPUTER_VISION
20:CV_PROJECT
21:NATURAL_LANGUAGE
22:NLP_PROJECT
23:PYTORCH

"""

class JaabzSpider:
    job_id = 0
    # job_id = 750

    def __init__(self, start_url, headers):
        self.start_url = start_url
        self.headers = headers
        self._has_fetched = False  # 标志是否已经获取过网页内容
        self.jobs = None

    # @WebHelper.web_proxy
    def _get_resp(self, url, headers):
        resp = requests.get(url, headers=headers)
        return resp

    def test(self):
        try:
            resp = self._get_resp(self.start_url, self.headers)
            SpiderHelper.show_response_info(resp)
            with open('test.html', 'w', encoding='utf-8') as f:
                f.write(resp.text)
        except Exception as e:
            print(f"Error occurred: {e}")

    @staticmethod
    def __calculate_time(delta_str):
        # 使用正则表达式解析输入的时间增量
        match = re.match(r'(\d+) (months?|days?|hours?) ago', delta_str, re.IGNORECASE)
        if match:
            value = int(match.group(1))
            unit = match.group(2).lower()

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

            else:
                return "Invalid time unit."
        else:
            return "Invalid input format."

    @staticmethod
    def save_json(data, filename='data.json'):
        with open(filename, 'w', encoding='utf-8') as json_file:
            json.dump(data, json_file, ensure_ascii=False, indent=4)

    @staticmethod
    def save_csv(data_list, filename='data.csv'):
        with open(filename, 'a', encoding='utf-8') as csv_file:
            for data in data_list:
                job_id = data.get('job_id')
                details = data['details']
                csv_file.write('|'.join([str(job_id), details]) + '\n')

    @staticmethod
    def save_excel(data_list, filename='data.xlsx'):
        try:
            # 尝试加载现有的 Excel 文件
            wb = load_workbook(filename)
            ws = wb.active
        except FileNotFoundError:
            # 如果文件不存在，创建一个新的工作簿
            wb = Workbook()
            ws = wb.active
            ws.title = "Job Data"
            # 写入列标题
            headers = ['job_id', 'title', 'area', 'experience', 'flexibility', 'release_time', 'job_type', 'job_url',
                       'compare_name', 'compare_url', 'skills', 'industries', 'details']
            ws.append(headers)

        # 写入数据行
        for data in data_list:
            # 工作编号
            job_id = data.get('job_id')

            # 提取 overview 信息
            overview = data['overview']
            headers = ['title', 'area', 'experience', 'flexibility', 'release_time', 'job_type', 'job_url']
            overview_data = [overview.get(header) for header in headers]

            # 提取 compare_data 信息
            compare_data = data['compare']
            compare_headers = ['compare_name', 'compare_url']
            compare_data_row = [compare_data.get(header) for header in compare_headers]

            # 提取 require 信息
            require = data['require']
            require_headers = ['skills', 'industries']
            # 将列表转换为逗号分隔的字符串
            require_data_row = [
                ', '.join(require.get(header, [])) if isinstance(require.get(header), list) else require.get(header)
                for header in require_headers
            ]

            # 提取 details 信息
            details = data['details']

            # 写入数据行
            ws.append([job_id] + overview_data + compare_data_row + require_data_row + [details])

        # 每次写入后保存文件
        wb.save(filename)

    def get_job_url(self, page=1):
        if not self._has_fetched:
            # 处理页面网址页数
            self.start_url = re.sub(r'page=(\d+)', f'page={page}', self.start_url)
            print(f"正在获取第 {page} 页的网址 {self.start_url}")

            try:
                resp = self._get_resp(self.start_url, self.headers)
            except Exception as e:
                resp = None
                self.jobs = None
                print(f"获取第 {page} 页的网址失败: {e}")

            if resp is not None:
                web_content = resp.content
                # 解析网页
                tree = html.fromstring(web_content)
                # 获取工作列表
                jobs = tree.xpath('/html/body/main/section[3]/div/div[1]/div/div[1]/div[2]/div')
                self.jobs = jobs
                self._has_fetched = True

        if self.jobs is not None:
            for job in self.jobs:
                job_url = job.xpath('./div/div/h6/a/@href')  # 使用@href来提取href属性
                job_url = job_url[0] if job_url else None
                yield job_url
        else:
            yield None

    @TimeHelper.random_sleep
    def get_job_info(self, job_url):
        """
        获取具体信息
        :param job_url:
        :return:
        """
        data = {}
        JaabzSpider.job_id += 1
        data['job_id'] = JaabzSpider.job_id

        resp = self._get_resp(job_url, self.headers)
        web_content = resp.content
        tree = html.fromstring(web_content)

        other = tree.xpath('/html/body/main/section[2]/div/div/div[3]')[0]
        body = tree.xpath('/html/body/main/section[2]/div/div/div[2]/div')[0]
        summarize_1 = body.xpath('./div[1]')[0]
        summarize_2 = body.xpath('./div[3]')[0]

        # 获取工作标题和地区
        head = summarize_1.xpath('./div[1]/h1')[0]
        title = head.xpath('./text()')[0].strip()
        area = head.xpath('./small/text()')[0].strip()

        # 获取工作灵活性和发布时间
        flexibility = summarize_1.xpath('./div[1]/div/strong/text()')[0].strip().split('&')
        flexibility = [i.strip() for i in flexibility]
        flexibility = ' & '.join(flexibility)
        release_time = summarize_1.xpath('./div[1]/div/span/text()')[0].strip()
        release_time = self.__calculate_time(release_time)

        # 获取工作经验和职位类型
        experience = summarize_2.xpath('./div/div[1]/div[2]/strong/text()')[0].strip()
        job_type = summarize_2.xpath('./div/div[2]/div[2]/strong/text()')[0].strip()

        # 获取公司网址和名称
        company = other.xpath('./div[1]/div/div/div/span/a')[0]
        company_url = company.xpath('./@href')[0]
        company_name = company.xpath('./text()')[0].strip()

        # 获取技能和行业
        skills = other.xpath('./div[2]/div/a/text()')
        industries = other.xpath('./div[3]/div/a/text()')

        overview = {}
        overview['title'] = title
        overview['area'] = area
        overview['experience'] = experience
        overview['flexibility'] = flexibility
        overview['release_time'] = release_time
        overview['job_type'] = job_type
        overview['job_url'] = job_url

        compare_data = {}
        compare_data['compare_name'] = company_name
        compare_data['compare_url'] = company_url

        require = {}
        require['skills'] = skills
        require['industries'] = industries

        data['overview'] = overview
        data['require'] = require
        data['compare'] = compare_data

        details = body.xpath('./div[4]/div/section/div')[0].text_content().strip()
        details = details.replace('"', "'")
        data['details'] = details

        print(f"编号\t{JaabzSpider.job_id}\t抓取成功")

        return data

    @TimeHelper.func_runtime
    @TimeHelper.random_sleep
    def get_jobs(self, page=1):
        jobs_info_list = []
        self._has_fetched = False
        for job_url in self.get_job_url(page):
            if job_url is None:
                break
            job_info = self.get_job_info(job_url)
            jobs_info_list.append(job_info)
            # print(job_info)

        json_save_path = f'jobs_json/jobs_{page}.json'
        self.save_excel(jobs_info_list)
        self.save_csv(jobs_info_list)
        self.save_json(jobs_info_list, json_save_path)
        print(f'第{page}页抓取完成')


if __name__ == '__main__':
    # url = f'https://jaabz.com/jobs/category/programming?page=1'
    url = f'https://jaabz.com/jobs/category/networking?page=1'
    headers = SpiderHelper.get_headers()
    jaabz_spider = JaabzSpider(url, headers)
    # for page in range(31, 404):
    #     # jaabz_spider.test()
    #     jaabz_spider.get_jobs(page)
    for page in range(1, 31):
        # jaabz_spider.test()
        jaabz_spider.get_jobs(page)