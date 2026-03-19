# Define here the models for your spider middleware
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/spider-middleware.html
import random

# useful for handling different item types with a single interface
from scrapy import signals
from fake_useragent import UserAgent
from itemadapter import is_item, ItemAdapter


class BilibiliSpiderMiddleware:
    # Not all methods need to be defined. If a method is not defined,
    # scrapy acts as if the spider middleware does not modify the
    # passed objects.

    @classmethod
    def from_crawler(cls, crawler):
        # This method is used by Scrapy to create your spiders.
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_spider_input(self, response, spider):
        # Called for each response that goes through the spider
        # middleware and into the spider.

        # Should return None or raise an exception.
        return None

    def process_spider_output(self, response, result, spider):
        # Called with the results returned from the Spider, after
        # it has processed the response.

        # Must return an iterable of Request, or item objects.
        for i in result:
            yield i

    def process_spider_exception(self, response, exception, spider):
        # Called when a spider or process_spider_input() method
        # (from other spider middleware) raises an exception.

        # Should return either None or an iterable of Request or item objects.
        pass

    def process_start_requests(self, start_requests, spider):
        # Called with the start requests of the spider, and works
        # similarly to the process_spider_output() method, except
        # that it doesn’t have a response associated.

        # Must return only requests (not items).
        for r in start_requests:
            yield r

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s" % spider.name)


class BilibiliDownloaderMiddleware:
    # Not all methods need to be defined. If a method is not defined,
    # scrapy acts as if the downloader middleware does not modify the
    # passed objects.

    @classmethod
    def from_crawler(cls, crawler):
        # This method is used by Scrapy to create your spiders.
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_request(self, request, spider):
        # Called for each request that goes through the downloader
        # middleware.

        # Must either:
        # - return None: continue processing this request
        # - or return a Response object
        # - or return a Request object
        # - or raise IgnoreRequest: process_exception() methods of
        #   installed downloader middleware will be called
        return None

    def process_response(self, request, response, spider):
        # Called with the response returned from the downloader.

        # Must either;
        # - return a Response object
        # - return a Request object
        # - or raise IgnoreRequest
        return response

    def process_exception(self, request, exception, spider):
        # Called when a download handler or a process_request()
        # (from other downloader middleware) raises an exception.

        # Must either:
        # - return None: continue processing this exception
        # - return a Response object: stops process_exception() chain
        # - return a Request object: stops process_exception() chain
        pass

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s" % spider.name)


class UserAgentDownloaderMiddleware:
    def process_request(self, request, spider):
        """获取随机的请求头。如果 mode 为 'pc' 则确保 User-Agent 属于桌面端。"""
        ua = UserAgent()
        random_ua = ua.random

        mode = request.meta.get("ua_mode", 'any')  # 默认使用 'any'，就是随机，不强制要求桌面端
        if mode == 'pc':
            while not ('Windows' in random_ua or 'Macintosh' in random_ua):
                random_ua = ua.random

        request.headers['User-Agent'] = random_ua
        # spider.logger.info(f"使用 User-Agent: {random_ua}")  # 方便调试


import random
import redis
from scrapy import signals
from scrapy.exceptions import NotConfigured


class CookieDownloaderMiddleware:
    def __init__(self, redis_host, redis_port, redis_db, redis_key):
        """初始化 Redis 连接和配置

        Args:
            redis_host (str): Redis 服务器地址
            redis_port (int): Redis 端口
            redis_db (int): Redis 数据库编号
            redis_key (str): 存储 Cookie 的 Redis 键名
        """
        self.redis_client = redis.Redis(
            host=redis_host,
            port=redis_port,
            db=redis_db,
            decode_responses=True  # 自动解码返回字符串
        )
        self.redis_key = redis_key
        self.cookie_pool = []

        # 初始化时立即加载 Cookie
        self.refresh_cookies()

    @classmethod
    def from_crawler(cls, crawler):
        """从配置创建中间件实例的工厂方法"""
        # 从 settings.py 读取配置
        redis_host = crawler.settings.get('REDIS_HOST', '192.168.136.131')
        redis_port = crawler.settings.getint('REDIS_PORT', 6379)
        redis_db = crawler.settings.getint('REDIS_COOKIE_DB', 0)
        redis_key = crawler.settings.get('REDIS_COOKIE_KEY', 'bilibili:cookies')

        # 创建中间件实例
        middleware = cls(redis_host, redis_port, redis_db, redis_key)

        # 注册信号量用于定时刷新 Cookie
        crawler.signals.connect(
            middleware.spider_opened,
            signal=signals.spider_opened
        )
        return middleware

    def spider_opened(self, spider):
        """爬虫启动时初始化操作"""
        spider.logger.info(f"已成功加载 {len(self.cookie_pool)} 个 Cookie 到池中")

    def refresh_cookies(self):
        """从 Redis 刷新 Cookie 池"""
        try:
            # 使用 LRANGE 获取全部 Cookie
            cookies = self.redis_client.lrange(self.redis_key, 0, -1)

            if not cookies:
                raise ValueError(f"Redis key {self.redis_key} 中未找到 Cookie 数据")

            self.cookie_pool = cookies
        except redis.RedisError as e:
            raise NotConfigured(f"Redis 连接失败: {str(e)}") from e

    def process_request(self, request, spider):
        """处理请求的中间件方法"""
        use_cookie = request.meta.get("use_cookie", False)

        if not use_cookie:
            return

        try:
            if not self.cookie_pool:
                self.refresh_cookies()  # 尝试重新加载

            if self.cookie_pool:
                random_cookie = random.choice(self.cookie_pool)
                request.headers['Cookie'] = random_cookie
                spider.logger.debug(f"为请求 {request.url} 使用 Cookie: {random_cookie[:30]}...")  # 部分显示
            else:
                spider.logger.warning("Cookie 池为空，请求将不使用 Cookie")

        except Exception as e:
            spider.logger.error(f"处理 Cookie 时发生异常: {str(e)}", exc_info=True)