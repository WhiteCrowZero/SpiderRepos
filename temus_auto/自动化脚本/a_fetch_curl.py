import json
import os
import random
import asyncio
import logging
from a_config_params import COUNTRY_CONFIG
from playwright.async_api import async_playwright, Browser, Page, Route, Request


class HeaderManager:
    def __init__(self, page):
        self.page = page
        self.base_headers = {
            "accept": "application/json, text/plain, */*",
            "accept-Language": "en-US,en;q=0.9",
            "origin": "https://www.temu.com/",
            "sec-fetch-dest": "document",
            "sec-fetch-mode": "navigate",
            "sec-fetch-site": "same-origin",
            "upgrade-insecure-requests": "1",
        }

    async def rotate_headers(self):
        # 随机生成浏览器指纹字段
        self.base_headers.update({
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        })
        await self.page.set_extra_http_headers(self.base_headers)


class CaptchaMonitor:
    def __init__(self, page):
        self.page = page
        self.captcha_event = asyncio.Event()
        self.captcha_solved = asyncio.Event()
        self.captcha_selector = "div.captcha-container:visible"
        self.logger = logging.getLogger(self.__class__.__name__)

    async def start_monitoring(self):
        asyncio.create_task(self._monitor())

    async def _monitor(self):
        while True:
            await asyncio.sleep(random.uniform(2, 5))
            try:
                if await self.page.is_visible(self.captcha_selector):
                    if not self.captcha_event.is_set():
                        self.logger.warning("检测到验证码，等待解决...")
                        self.captcha_event.set()
                    await self.page.wait_for_selector(self.captcha_selector, state='hidden', timeout=300000)
                    self.logger.info("验证码已解决")
                    self.captcha_event.clear()
                    self.captcha_solved.set()
            except Exception as e:
                self.logger.error(f"验证码监控异常: {e}")

    async def wait_if_captcha(self):
        if self.captcha_event.is_set():
            self.logger.info("等待人工处理验证码...")
            await self.captcha_solved.wait()
            self.captcha_solved.clear()


class DeviceMaker:
    """
    协调浏览器自动化操作：导航到目标URL，拦截特定网络请求，处理验证码，提取请求数据。
    """

    # ---- 配置区域 ----
    # 页面元素 CSS 选择器
    SELECTORS = {
        'BEST_SELLING': 'div[role="navigation"] a[href*="channel/best-sellers.html"] > span',
        'LAST_14_DAYS': '#splide01-slide02 div > div > div',
        'POP_REJECT': '#pop div:nth-child(2) > div:nth-child(2) > button:nth-child(2)',
    }

    # 附加到请求头的额外参数
    EXTRA_HEADERS = {
        'priority': 'u=1, i',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'cache-control': 'no-cache',
        'accept-language': 'en-US,en;q=0.9',
        "pragma": "no-cache",
    }

    # Chrome 可执行文件路径及启动参数
    CHROME_EXECUTABLE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    CHROME_ARGS = [
        '--remote-debugging-port=9222',  # 远程调试端口
        '--disable-extensions',  # 禁用扩展
        '--incognito',  # 隐身模式
        '--disable-blink-features=AutomationControlled',  # 屏蔽自动化检测
        '--disable-infobars',  # 隐藏提示栏
        '--disable-gpu',  # 禁用 GPU
    ]

    def __init__(self, country_code: int):
        self.country_code = country_code
        # 文件标记（使用国家缩写）
        self.file_id =COUNTRY_CONFIG[country_code]['country_en'].lower()
        # 根据国家代码选择目标URL
        self.target_url = COUNTRY_CONFIG[country_code]['url']
        # 使用类名创建 logger，输出时会带上类名作为日志源
        self.logger = logging.getLogger(self.__class__.__name__)

    async def create_stealth_context(self, browser: Browser) -> Browser:
        """
        创建隐身浏览器上下文并注入反检测脚本。
        """
        context = await browser.new_context(
            viewport={'width': 1366, 'height': 768},  # 设置窗口大小
            locale='en',  # 语言环境
            timezone_id='Europe/Rome'  # 时区
        )
        # 注入脚本模拟真实浏览器环境
        await context.add_init_script(
            """
            Object.defineProperty(navigator, 'webdriver', { get: () => undefined, configurable: true });
            Object.defineProperty(navigator, 'plugins', { get: () => [1,2,3], configurable: true });
            Object.defineProperty(navigator, 'languages', { get: () => ['it-IT','it'], configurable: true });
            window.chrome = { app: { isInstalled: false } };
            """
        )
        return context

    async def enhanced_click(
            self,
            page: Page,
            selector: str,
            desc: str,
            timeout: int = 30000
    ) -> bool:
        """
        稳定点击：等待可见，滚动到可视区域，悬停，再点击。记录日志。
        返回 True 表示成功，False 表示失败。
        """
        try:
            element = page.locator(selector)
            await element.wait_for(state='visible', timeout=timeout)  # 等待元素可见
            await element.scroll_into_view_if_needed()  # 滚动到视野
            await element.hover()  # 悬停元素
            await asyncio.sleep(0.2)  # 轻微等待
            await element.click()  # 执行点击
            self.logger.info(f"点击成功：{desc}")
            return True
        except Exception as e:
            self.logger.error(f"点击失败：{desc}，原因: {e}")
            return False

    def save_request_data(self, headers: dict, cookies: dict, body: str) -> None:
        """
        将拦截到的请求头、Cookie、请求体保存到 JSON 文件。
        """
        if "upgrade-insecure-requests" in headers:
            headers.pop("upgrade-insecure-requests")

        dir_path = "request_data"
        os.makedirs(dir_path, exist_ok=True)
        filename = f"request_data_{self.file_id}.json"
        file_path = os.path.join(dir_path, filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump({
                'headers': headers,
                'cookies': cookies,
                'body': body
            }, f, indent=4, ensure_ascii=False)

    async def intercept_and_save(self, page: Page) -> None:
        """
        拦截所有网络请求，并针对特定 URL 保存请求数据。
        """

        async def handler(route: Route, request: Request) -> None:
            if 'title_bar_recommend?scene=home_title_bar_recommend' in request.url:
                raw_headers = request.headers
                body = request.post_data or ''

                # 标准化 header 键为小写
                headers = {k.lower(): v for k, v in raw_headers.items()}
                # 合并额外 header，覆盖同名字段
                headers.update(self.EXTRA_HEADERS)

                # 提取并清理 Cookie
                cookies = {}
                if 'cookie' in headers:
                    for pair in headers['cookie'].split('; '):
                        if '=' in pair:
                            k, v = pair.split('=', 1)
                            cookies[k] = v
                    headers.pop('cookie', None)

                # 保存请求数据到文件
                self.save_request_data(headers, cookies, body)

            await route.continue_()  # 放行请求

        # 设置路由拦截
        await page.route('**/*', handler)

    async def main_flow(self, page: Page, monitor: 'CaptchaMonitor') -> None:
        """
        执行主要业务流程：关闭弹窗，处理验证码，点击 Best Selling，再次处理验证码，点击 Last 14 Days。
        """
        # 1. 关闭弹窗
        if await self.enhanced_click(page, self.SELECTORS['POP_REJECT'], '关闭弹窗'):
            self.logger.info('弹窗已关闭')
        else:
            self.logger.warning('未检测到弹窗或关闭失败，继续流程')
        # 处理开头验证码（1）
        await monitor.wait_if_captcha()  # 遇到验证码时等待

        # 2. 点击 Best Selling
        await asyncio.sleep(random.uniform(1, 3))  # 随机等待，模拟人行为
        if await self.enhanced_click(page, self.SELECTORS['BEST_SELLING'], '点击 Best Selling'):
            self.logger.info('点击 Best Selling 完成')
        else:
            self.logger.error('点击 Best Selling 失败')

        # 处理中间验证码（2）
        await monitor.wait_if_captcha()
        await asyncio.sleep(random.uniform(1, 3))

        # 3. 点击 Last 14 Days
        if await self.enhanced_click(page, self.SELECTORS['LAST_14_DAYS'], '点击 Last 14 Days'):
            self.logger.info('点击 Last 14 Days 完成')
        else:
            self.logger.error('点击 Last 14 Days 失败')

    async def launch_browser(self, playwright: async_playwright) -> Browser:
        """
        启动 Chrome 浏览器，通过 CDP 接口并应用隐身参数。
        """
        return await playwright.chromium.launch(
            headless=False,
            executable_path=self.CHROME_EXECUTABLE,
            args=self.CHROME_ARGS
        )

    async def safe_execution(self) -> None:
        """
        安全执行入口：设置浏览器、上下文、拦截器、验证码监控，
        并运行主流程，最后清理资源。
        """
        try:
            async with async_playwright() as p:
                self.logger.info('开始生成可执行设备')

                browser = await self.launch_browser(p)
                context = await self.create_stealth_context(browser)
                page = await context.new_page()

                # 设置请求头
                header_mgr = HeaderManager(page)
                await header_mgr.rotate_headers()
                # 拦截并保存请求
                await self.intercept_and_save(page)

                # 启动验证码监控
                monitor = CaptchaMonitor(page)
                await monitor.start_monitoring()

                # 导航并执行主流程
                await page.goto(self.target_url, wait_until='networkidle')
                await self.main_flow(page, monitor)

                # 等待拦截器写入文件
                await asyncio.sleep(2)

                # 关闭上下文和浏览器
                await context.close()
                await browser.close()
                self.logger.info('执行完成，浏览器已关闭\n')
        except Exception as e:
            self.logger.exception(f'最终执行失败: {e}')

    async def get_cookies_headers(self) -> None:
        """
        对外接口：触发完整执行流程，获取请求头和 Cookie 数据。
        """
        await self.safe_execution()


if __name__ == '__main__':
    from a_log_utils import setup_logger

    # 初始化日志配置
    setup_logger(level=logging.INFO, log_dir="./a_logs", log_filename="fetch_curl.log")

    # 创建 DeviceMaker 实例并获取 Cookies 和 Headers
    country_code = 5
    device_maker = DeviceMaker(country_code)
    asyncio.run(device_maker.get_cookies_headers())
