import json
import random
import re

import requests
import time
from requests.exceptions import RequestException


class _SpiderParameters:
    def __init__(self):
        # 加结构化的 User-Agent 池
        self.user_agents = {
            'desktop': {  # 桌面设备的 User-Agent 列表
                'chrome': [
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3',
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/98.0.4758.102 Safari/537.36',
                    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0.3 Safari/605.1.15'
                ],
                'firefox': [
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:97.0) Gecko/20100101 Firefox/97.0',
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:90.0) Gecko/20100101 Firefox/90.0'
                ],
                'edge': [
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/64.0.3282.140 Safari/537.36 Edge/18.17763',
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36 Edge/91.0.864.59'
                ]
            },
            'mobile': {  # 移动设备的 User-Agent 列表
                'chrome': [
                    'Mozilla/5.0 (Linux; Android 12; Pixel 6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/98.0.4758.101 Mobile Safari/537.36',
                    'Mozilla/5.0 (Linux; Android 10; Galaxy S10e) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.77 Mobile Safari/537.36'
                ],
                'safari': [
                    'Mozilla/5.0 (iPhone; CPU iPhone OS 15_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) FxiOS/50.0 Mobile/15E148 Safari/605.1.15',
                    'Mozilla/5.0 (iPhone; CPU iPhone OS 14_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Safari/605.1.15'
                ]
            },
            'tablet': {  # 平板设备的 User-Agent 列表
                'chrome': [
                    'Mozilla/5.0 (Linux; Android 11; Pixel C Build/RPB1.200720.009) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Safari/537.36',
                    'Mozilla/5.0 (Linux; Android 8.1.0; Nexus 9 Build/OPM6.171019.030) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.99 Safari/537.36'
                ],
                'safari': [
                    'Mozilla/5.0 (iPad; CPU OS 14_4_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Safari/605.1.15',
                    'Mozilla/5.0 (iPad; CPU OS 12_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/12.0 Safari/605.1.15'
                ]
            },
            'opera': [  # Opera 浏览器的 User-Agent 列表
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/97.0.4692.99 Safari/537.36 OPR/84.0.4316.125',
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36 OPR/77.0.4054.172'
            ]
        }

        # 常见的 HTTP headers
        self.headers = {
            # 请求头，单独选择（默认是Desktop的Chrome的请求头）
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3',
        }


class SpiderHelper:

    @staticmethod
    def _get_user_agent(device_type: str = 'desktop', browser_type: str = None) -> str:
        """
        根据设备类型和浏览器类型选择一个随机的 User-Agent

        :param device_type: 设备类型（'desktop', 'mobile', 'tablet'），默认为'desktop'
        :param browser_type: 浏览器类型（'chrome', 'firefox', 'edge', 'safari', 'opera'）默认根据设备类型随机选择
        :return: 随机选择的 User-Agent 字符串
        """
        try:
            if browser_type is None:
                # 如果没有指定浏览器类型，则随机选择一个
                browser_type = random.choice(list(_SpiderParameters().user_agents[device_type].keys()))

            # 根据设备类型和浏览器类型获取相应的 User-Agent 列表
            ua_list = _SpiderParameters().user_agents[device_type][browser_type]
        except KeyError:
            # 如果输入的类型不存在，返回一个默认的 User-Agent
            raise ValueError(f"Invalid input: Device type '{device_type}' or browser type '{browser_type}' not found.")

        # 从对应的 User-Agent 列表中随机选择一个
        return random.choice(ua_list)

    @staticmethod
    def get_headers(device_type='desktop', browser_type=None, referer=None, host=None, content_type=None):
        """
        生成常见的 HTTP headers。

        :param device_type: 设备类型（'desktop', 'mobile', 'tablet'）
        :param browser_type: 浏览器类型（'chrome', 'firefox', 'edge', 'safari', 'opera'），如果是 None 就根据 device_type 自动选择
        :param referer: 可选，指定请求的 Referer，默认为 没有（可以根据需要指定来源页面）
        :param host: 可选，指定请求的 Host，默认为 没有（可以根据需要指定域名）
        :param content_type: 可选，指定请求的 Content-Type，默认 没有（可以根据需要指定请求体的类型）
        :return: 生成的 headers 字典
        """
        headers = _SpiderParameters().headers

        # 获取随机的 UA
        headers['user-agent'] = SpiderHelper._get_user_agent(device_type, browser_type)
        if referer:
            headers['referer'] = referer
        if host:
            headers['host'] = host
        if content_type:
            headers['content-type'] = content_type

        return headers

    @staticmethod
    def process_copyinfo_to_data(input_str: str) -> dict:
        """
        将输入的键值对格式的字符串转换为字典
        注意，当对应网站的请求头的'content-type'为'application/json'时，要把输出的字典转换成json格式的字符串才能用

        :param input_str: 格式为 `key: value` 的原始字符串
        :return: 生成的字典
        """
        lines = [line.strip() for line in input_str.splitlines() if line.strip()]  # 去除空行和多余空格
        data = {}

        # 按照每两行一组处理
        for i in range(0, len(lines), 3):
            key = lines[i].strip(':').strip()  # 去掉键的冒号和多余的空格
            value = lines[i + 2].strip()  # 去掉值的多余空格

            # 去除值两边的引号（如果有的话）
            if value.startswith('"') and value.endswith('"'):
                value = value[1:-1]

            # 根据值的类型进行转换
            if value.isdigit():
                value = int(value)
            elif value.lower() == 'true':
                value = True
            elif value.lower() == 'false':
                value = False
            elif value.lower() == 'null':
                value = None

            data[key] = value

        return data

    def process_copyinfo_to_headers(input_str: str) -> dict:
        # 先处理换行和空格，去除多余的空格和换行
        lines = [line.strip() for line in input_str.splitlines() if line.strip()]

        headers = {}
        index = 0
        while index < len(lines):
            # 每两行一组，一行是key，一行是value
            key = lines[index].strip(':')  # 去掉开头的冒号
            if lines[index + 1].endswith(':'):
                value = ''
                index += 1
            else:
                value = lines[index + 1].strip()
                index += 2
            headers[key] = value

        return headers

    @staticmethod
    def show_response_info(response):
        """
        输出响应的基本信息
        """
        print("状态码:", response.status_code)
        print("响应内容的类型:", response.headers.get('Content-Type', '未知'))
        print("响应内容的大小:", len(response.content), "字节")
        print("响应文本预览:", response.text[:500])  # 输出响应的前500个字符

    @staticmethod
    def __check_url_validity(url: str, headers=None):
        """检查给定 URL 是否有效并返回状态信息"""
        try:
            if headers is None:
                headers = SpiderHelper.get_headers()

            response = requests.head(url, headers=headers, timeout=5)
            if response.status_code == 200:
                return True, response.status_code
            elif response.status_code == 404:
                return False, "Page Not Found"
            elif response.status_code == 403:
                return False, "Forbidden"
            return False, response.status_code  # URL 无效，返回 False 和状态码

        except RequestException as e:
            # 捕获所有请求相关异常，并返回 False 和异常信息
            return False, str(e)

    @staticmethod
    def fetch_with_retry(url: str, max_retries: int = 3, delay: int = 2, headers=None):
        """带重试机制的请求函数，加入详细日志"""
        if headers is None:
            headers = SpiderHelper.get_headers()

        retries = 0
        while retries < max_retries:
            print(f"尝试请求 URL {url}, 第 {retries + 1} 次重试...")

            is_valid, status_or_error = SpiderHelper.__check_url_validity(url, headers)
            if not is_valid:
                print(f"URL 无效: {status_or_error}")
                return None  # 如果 URL 无效，则直接返回 None，停止重试

            try:
                # 如果 URL 有效，执行 GET 请求
                response = requests.get(url, headers=headers, timeout=10)
                if response.status_code == 200:
                    print("请求成功！")
                    return response
                else:
                    print(f"请求失败，状态码: {response.status_code}")
            except requests.exceptions.Timeout as e:
                print(f"请求超时: {e}")
            except requests.exceptions.ConnectionError as e:
                print(f"连接错误: {e}")
            except requests.exceptions.RequestException as e:
                print(f"请求错误: {e}")

            # 如果请求失败，增加重试次数并等待
            retries += 1
            if retries < max_retries:
                print(f"等待 {delay} 秒后重试...")
                time.sleep(delay)

        print("超过最大重试次数，无法完成请求。")
        return None  # 超过最大重试次数后返回 None


if __name__ == '__main__':
    print(SpiderHelper.get_headers('desktop', 'chrome'))
