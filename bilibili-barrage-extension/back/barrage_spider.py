import time
import redis
import requests  # 替换 curl，更规范的 HTTP 调用
import logging
from urllib.parse import urlparse
from requests.exceptions import RequestException

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('BilibiliSpiderLauncher')


class Bilibili:
    def __init__(self, cookie, target_url):
        self._validate_cookie(cookie)
        self.cookie = cookie.strip()
        self._validate_url(target_url)
        self.target_url = target_url

        # Redis 连接配置
        self.redis_client = redis.Redis(
            host='192.168.136.131',
            port=6379,
            db=0,
            decode_responses=True,
            socket_connect_timeout=3  # 连接超时 3 秒
        )
        self.redis_key = 'bilibili:cookies'

    def _validate_cookie(self, cookie):
        """基础 Cookie 格式校验"""
        if not isinstance(cookie, str) or 'buvid3=' not in cookie:
            raise ValueError("无效的 Cookie 格式，必须包含 'buvid3' 字段")

    def _validate_url(self, url):
        """URL 格式校验"""
        result = urlparse(url)
        if not all([result.scheme, result.netloc]) or 'bilibili.com' not in result.netloc:
            raise ValueError(f"无效的 Bilibili URL: {url}")

    def _add_cookie_to_redis(self):
        """将 Cookie 插入 Redis 列表"""
        try:
            # 检查是否已存在相同 Cookie
            existing_cookies = self.redis_client.lrange(self.redis_key, 0, -1)
            if self.cookie not in existing_cookies:
                self.redis_client.lpush(self.redis_key, self.cookie)
                logger.info(f"成功插入 Cookie 到 Redis (Key: {self.redis_key})")
            else:
                logger.warning("Cookie 已存在，跳过重复插入")
        except redis.RedisError as e:
            logger.error(f"Redis 操作失败: {str(e)}")
            raise

    def execute_scrapy(self):
        """执行完整流程"""
        try:
            self._add_cookie_to_redis()
            self._trigger_scrapyd()
        except Exception as e:
            logger.critical(f"任务执行失败: {str(e)}", exc_info=True)
            return False
        return True

    def _trigger_scrapyd(self):
        """触发爬虫任务并保存 job_id"""
        try:
            response = requests.post(
                'http://192.168.136.131:6800/schedule.json',
                data={
                    'project': 'bilibili',
                    'spider': 'barrage',
                    'start_url': self.target_url,
                    'cookie': self.cookie
                },
                timeout=10
            )
            response.raise_for_status()
            result = response.json()

            if result.get('status') == 'ok':
                self.job_id = result.get('jobid')  # 保存任务 ID
                logger.info(f"任务已启动，ID: {self.job_id}")
                return True
            else:
                logger.error(f"Scrapyd 错误: {result.get('message')}")
                return False
        except RequestException as e:
            logger.error(f"请求失败: {str(e)}")
            return False

    def execute_cancel(self):
        """取消正在运行的 Scrapyd 任务"""
        if not self.job_id:
            logger.error("无法取消任务: 未找到有效的 job_id")
            return False

        try:
            response = requests.post(
                'http://192.168.136.131:6800/cancel.json',
                data={
                    'project': 'bilibili',
                    'job': self.job_id
                },
                timeout=5
            )
            response.raise_for_status()
            result = response.json()

            if result.get('status') == 'ok':
                logger.info(f"任务 {self.job_id} 已成功取消")
                return True
            else:
                logger.error(f"取消失败: {result.get('message')}")
                return False
        except RequestException as e:
            logger.error(f"取消请求失败: {str(e)}")
            return False


if __name__ == '__main__':
    # 示例用法
    cookie_str = "<YOUR_BILIBILI_COOKIE>"
    target_url = "https://www.bilibili.com/video/BV1rSPTe4Efg"

    launcher = Bilibili(cookie=cookie_str, target_url=target_url)

    # 启动任务
    success = launcher.execute_scrapy()
    if success:
        print("任务已启动，15 秒后尝试取消...")
        time.sleep(15)

        # 取消任务
        cancel_success = launcher.execute_cancel()
        if cancel_success:
            print("任务已成功取消")
        else:
            print("取消失败，请检查日志")
    else:
        print("任务启动失败")
