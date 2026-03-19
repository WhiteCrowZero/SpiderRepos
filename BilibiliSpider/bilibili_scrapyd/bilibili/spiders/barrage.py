# from twisted.internet import asyncioreactor
# asyncioreactor.install()

import re
import json
from datetime import datetime
from scrapy.http import Request, Response
from scrapy_redis.spiders import RedisSpider

# 建议在项目中使用相对路径的导包方式
from ..utils import DmSegMobileReply_pb2


# 不要使用这种项目根目录的导包方式
# from bilibili.bilibili.utils import DmSegMobileReply_pb2

# scrapy crawl barrage
class BarrageSpider(RedisSpider):
    name = "barrage"
    BARRAGE_PATTERN = r"window.__INITIAL_STATE__\s*=\s*({.*?});"  # 用于从页面中提取 JSON 数据的正则表达式
    redis_key = 'barrage:start_urls'
    start_urls = []  # 默认空列表

    def __init__(self, start_url=None, *args, **kwargs):
        super(BarrageSpider, self).__init__(*args, **kwargs)
        if start_url:
            # 如果传入了 start_url 参数，则使用该 URL 作为起始 URL
            self.start_urls = [start_url]
        else:
            # 否则，使用默认的 B 站视频链接
            self.start_urls = ["https://www.bilibili.com/video/BV1iY4y1L74b/"]

    def start_requests(self):
        # 根据 start_urls 发送请求，传递 ua_mode 参数
        for url in self.start_urls:
            yield Request(url, dont_filter=False, meta={'ua_mode': 'pc', 'url': url}, callback=self.parse)

    def get_video_info(self, html_text, video_url):
        """从网页的 JavaScript 中提取 JSON 信息，并从中提取视频相关信息"""
        try:
            match = re.search(self.BARRAGE_PATTERN, html_text, re.S)
            if not match:
                print("未匹配到任何视频信息")
                return None

            json_str = match.group(1)  # 提取 JSON 字符串部分
            barrage_info = json.loads(json_str)
            cid = barrage_info.get("cid")
            if not cid:
                print("未匹配到视频ID")
                return None

            # 提取视频信息
            video_data = barrage_info.get("videoData", {})
            # 获取视频标题并清理非法字符
            title = re.sub(r'[\\/*?:"<>|! ]', '', video_data.get("title"))
            # 获取其他视频相关信息
            tag = video_data.get("tname")
            cover_url = video_data.get("pic")
            publish_time = video_data.get("pubdate")
            desc = video_data.get("desc")
            author = video_data.get("owner", {}).get("name")
            honors = video_data.get("honor_reply", {}).get("honor", [])
            honor_str = "/".join(honor.get('desc', '') for honor in honors)

            return {
                "video_id": cid,  # 视频ID
                "video_url": video_url,  # 视频URL
                "title": title,  # 标题
                "author": author,  # 作者
                "desc": desc,  # 描述
                "tag": tag,  # 标签
                "honors": honor_str,  # 荣誉
                "cover_url": cover_url,  # 封面图
                "publish_time": publish_time,  # 发布时间
            }
        except Exception as e:
            print(f"解析视频信息时发生错误: {e}")

    @staticmethod
    def generate_date_list(start_timestamp):
        # 获取当前日期的时间戳
        current_date_obj = datetime.now()
        current_timestamp = int(current_date_obj.timestamp())

        # 计算日期差值
        date_diff = current_timestamp - start_timestamp
        one_day = 24 * 60 * 60  # 一天的秒数

        # 结果列表
        date_list = set()

        # 如果差值大于30天，开始选择30天，最近选取30天
        if date_diff > 30 * one_day:
            # 生成最早的 30 天
            for i in range(30):
                early_date = datetime.fromtimestamp(start_timestamp + i * one_day).strftime("%Y-%m-%d")
                date_list.add(early_date)
            # 生成最近的 30 天
            for i in range(30):
                recent_date = datetime.fromtimestamp(current_timestamp - i * one_day).strftime("%Y-%m-%d")
                date_list.add(recent_date)

        # 如果差值小于等于30天，生成连续30天的日期
        else:
            # 生成从 start_timestamp 到当前时间的连续日期
            for i in range(date_diff // one_day + 1):
                new_date = datetime.fromtimestamp(start_timestamp + i * one_day).strftime("%Y-%m-%d")
                date_list.add(new_date)

        return list(date_list)

    def parse(self, response: Response, **kwargs):
        html_text = response.text
        video_url = response.meta["url"]
        video_info = self.get_video_info(html_text, video_url)
        if not video_info:
            yield None

        yield video_info
        video_id = video_info["video_id"]
        publish_time = video_info["publish_time"]

        date_list = self.generate_date_list(publish_time)  # 生成从视频发布到现在的日期
        for date in date_list:
            barrage_url = f'https://api.bilibili.com/x/v2/dm/web/history/seg.so?type=1&oid={video_id}&date={date}'
            yield Request(
                url=barrage_url,
                callback=self.parse_barrage,
                meta={"video_id": video_id, "date": date, "ua_mode": "pc", "use_cookie": True}
            )

    def parse_barrage(self, response):
        """解析弹幕 API 响应"""
        video_id = response.meta["video_id"]
        date = response.meta["date"]
        barrage_bytes = response.body

        if not barrage_bytes:
            self.logger.warning(f"{date} 的弹幕数据为空")
            return
        elif len(barrage_bytes) <= 100:
            self.logger.warning(f"{date} 的弹幕数据量过小，可能被封禁反爬/cookie错误")
            return

        # 解析 Protobuf 数据
        barrage_data = self.parse_barrage_data(video_id, barrage_bytes)
        print(barrage_data)
        if barrage_data:
            for item in barrage_data:
                yield item  # Scrapy 机制会自动存入数据库或 JSON 文件

            self.logger.info(f"成功解析 {len(barrage_data)} 条弹幕，视频 ID：{video_id}，日期 Date：{date}")
        else:
            self.logger.warning(f"视频ID：{video_id} 的弹幕解析失败")

    @staticmethod
    def parse_barrage_data(video_id, data):
        """解析 B 站的弹幕数据，并返回解析后的完整信息"""
        try:
            # 解析 Protobuf
            danmaku_response = DmSegMobileReply_pb2.BilibiliDanmakuResponse()
            danmaku_response.ParseFromString(data)

            # 存储解析后的弹幕
            danmaku_list = []
            for elem in danmaku_response.elems:
                formatted_danmaku = {
                    "id": elem.id,
                    "video_id": video_id,
                    "timestamp": elem.progress / 1000,
                    "mode": elem.mode,
                    "font_size": elem.fontsize,
                    "color": f"#{elem.color:06X}",
                    "user_hash": elem.midHash,
                    "content": elem.content,
                    "send_time": datetime.fromtimestamp(elem.ctime),
                }
                danmaku_list.append(formatted_danmaku)
            return danmaku_list

        except Exception as e:
            print(f"弹幕解析失败: {e}")
            return None
