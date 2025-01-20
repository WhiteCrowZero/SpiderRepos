import time
import random
import requests
from requests.exceptions import RequestException


class SpiderParameters:
    def __init__(self):
        # 结构化的 User-Agent 池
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
    def get_user_agent(device_type: str = 'desktop', browser_type: str = 'chrome') -> str:
        """
        根据设备类型和浏览器类型选择一个随机的 User-Agent

        :param device_type: 设备类型（'desktop', 'mobile', 'tablet'），默认为'desktop'
        :param browser_type: 浏览器类型（'chrome', 'firefox', 'edge', 'safari', 'opera'）默认根据设备类型随机选择
        :return: 随机选择的 User-Agent 字符串
        """
        try:
            if browser_type is None:
                # 如果没有指定浏览器类型，则随机选择一个
                browser_type_list = list(SpiderParameters().user_agents[device_type].keys())
                browser_type = random.choice(browser_type_list)

            # 根据设备类型和浏览器类型获取相应的 User-Agent 列表
            ua_list = SpiderParameters().user_agents[device_type][browser_type]
        except KeyError:
            # 如果输入的类型不存在，返回一个默认的 User-Agent
            raise ValueError(f"Invalid input: Device type '{device_type}' or browser type '{browser_type}' not found.")

        # 从对应的 User-Agent 列表中随机选择一个
        return random.choice(ua_list)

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
    def __check_url_validity(url: str, headers: dict) -> tuple[bool, int, str]:
        """检查给定 URL 是否有效并返回状态信息"""
        try:
            if headers is None:
                headers = SpiderParameters().headers

            response = requests.head(url, headers=headers, timeout=5)
            if response.status_code == 200:
                return True, 200, "OK"
            elif response.status_code == 404:
                return False, 404, "Page Not Found"
            elif response.status_code == 403:
                return False, 403, "Forbidden"
            return False, response.status_code, ""  # URL 无效，返回 False 和状态码，和对应解释文字

        except RequestException as e:
            # 捕获所有请求相关异常，并返回 False 和异常信息
            return False, -1, str(e)

    @staticmethod
    def fetch_with_retry(url: str, headers, max_retries: int = 3, delay: int = 2, ):
        """带重试机制的请求函数，加入详细日志"""
        if headers is None:
            headers = SpiderParameters().headers

        retries = 0
        while retries < max_retries:
            print(f"尝试请求 URL {url}, 第 {retries + 1} 次重试...")

            is_valid, status_code, status_info = SpiderHelper.__check_url_validity(url, headers)
            if not is_valid:
                print(f"URL 无效: {status_code}, {status_info}")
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
    print(SpiderHelper.get_user_agent('desktop', 'chrome'))
