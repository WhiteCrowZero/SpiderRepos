#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : B站爬虫面向对象异步版本.py
Author      : wzw
Date Created: 2025/2/16
Description : 改进：
                    1. 修改为面向对象
                    2. 使用异步编程
                    3. 合并视频和音频
                    4. 获取视频弹幕
                    5. 获取视频评论
                    6. 下载高清视频
                    7. 改写 ffmpeg 命令，不使用 acc 重新编码，速度大幅提高
"""

"""
待改进问题：
1. cookie动态化
2. 合并视频和音频成为完整的音视频（2/16使用ffmpeg解决）
3. 评论获取（2/18js逆向md5解决）
4. 高码率视频下载（2/18字符串替换解决）
"""

"""
视频清晰度解析：
参考网址：https://www.52pojie.cn/thread-1579770-1-1.html

我们再看回之前的base_url：https://upos-sz-mirrorhw.bilivideo.com/upgcxcode/54/43/330304354/330304354_nb2-1-30112.m4s……，不难发现，在其中出现了一个和quality相关的部分330303894_nb2-1-30112，这是否表示着视频的清晰度呢？
我们回到网页，打开network，调整视频的清晰度。可以发现，当清晰度从“1080p 高码率”切换到“1080p 高清”时，330303894_nb2-1-30112这一部分部分的确变为了330303894_nb2-1-30080！这无疑说明，在url中这一部分确实表示了视频的清晰度。
回到data那组json数据，我们可以发现其中的url主要有两类：backupUrl与base_url。联系backup的词义（备份），可以猜测，backupUrl可能是在base_url指向的文件出错时使用的url。我们将330303894_nb2-1-30XXX部分相同的backupUrl与base_url视为相同的url。这时，video中的大量url就根据清晰度不同分了类。
通过比较发现，虽然b站网上上视频清晰度只有5种选择，video数据中却有10种url。
30112（高码率 1080p）
30102
30080（高清 1080p）
30077
30066
30064（高清 720P）
30033
30032（清晰 480p）
30016（流畅 360p）
30011
除此在这组数据之外，B站还有30116（1080p 60帧）的清晰度。
同理，audio中也可以发现三类音频：30280，30232，30216。不过在b站看视频时，都是用的30280的音频。
"""

"""
评论接口解析：

接口参数
'oid':#视频唯一标识，就是 aid
'type': '1',#不用改
'seek_rpid':'',#不用改
'mode': '3',#不用改
'pagination_str': '{"offset":%s}'%next_page,#翻页参数，根据 session_id 翻页
'plat':'1',#不用改
'web_location': '1315875',#不用改
'w_rid': w_rid,#加密参数，后面会讲到如何获取
'wts':date,#时间戳，十位的

        评论接口js加密部分代码
        处理参数 w_rid 和 wts

        if (o && i) {
            for (var a = (t = o + i,
            r = [],
            [46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35, 27, 43, 5, 49, 33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13, 37, 48, 7, 16, 24, 55, 40, 61, 26, 17, 0, 1, 60, 51, 30, 4, 22, 25, 54, 21, 56, 59, 6, 63, 57, 62, 11, 36, 20, 34, 44, 52].forEach((function(e) {
                t.charAt(e) && r.push(t.charAt(e))
            }
            )),
            r.join("").slice(0, 32)), u = Math.round(Date.now() / 1e3), s = Object.assign({}, e, {
                wts: u
            }), c = Object.keys(s).sort(), l = [], f = /[!'()*]/g, d = 0; d < c.length; d++) {
                var p = c[d]
                  , h = s[p];
                h && "string" == typeof h && (h = h.replace(f, "")),
                null != h && l.push("".concat(encodeURIComponent(p), "=").concat(encodeURIComponent(h)))
            }
            var y = l.join("&");
            return {
                w_rid: at(y + a),
                wts: u.toString()
            }
        }

        通过分析上面的代码可以看出，wts 就是时间戳 / 1000 ，然后取整，注意位数一致就可以了，Python和JS还是有些差别的
        w_rid 来自 y 和 a 的 md5 加密，就是 crypto-js 库标准的 md5 加密

        其中 h 为 'mode=3&oid=113956337292470&pagination_str=%7B%22offset%22%3A%22%22%7D&plat=1&seek_rpid=&type=1&web_location=1315875&wts=1739867406'，
        h 为来自其他参数的拼接，注意这里的 oid 实际是 aid，可以从前面的json文件中获取，所以 h 也确定了
        o 来自 n 和 i，这是两个密钥，通过哈希后得到 o，n 和 i 实际是确定的所以 o 也是写死的
"""

import os
import re
import time
import json
import execjs
import asyncio
import aiohttp
import aiofiles
import urllib.parse
from lxml import etree
from pathlib import Path
from typing import Optional
from jsonpath import jsonpath
from fake_useragent import UserAgent
from datetime import datetime, timedelta


class BlibliSpider:
    # 用于从页面中提取 JSON 数据的正则表达式
    PATTERN = {
        "video": r"window.__playinfo__\s*=\s*(.*?)\s*</script>",
        "subtitle": r"window.__INITIAL_STATE__\s*=\s*({.*?});",
        "barrage": r"window.__INITIAL_STATE__\s*=\s*({.*?});",
        "comment": r"window.__INITIAL_STATE__\s*=\s*({.*?});",
    }

    # 视频清晰度和音频质量选择
    QUALITY = {
        "video": {
            "1080p_60fps": 30116,
            "1080p_high_bitrate": 30112,
            "1080p_alt": 30102,
            "1080p": 30080,
            "720p": 30064,
            "480p": 30032,  # B站默认的大致水平，清晰度不高，480p 左右
            "360p": 30016,
            "other": [30077, 30066, 30033, 30011]
        },
        "audio": {
            "high_quality": 30280,  # B站默认就是这个
            "medium_quality": 30232,
            "low_quality": 30216
        }
    }

    def __init__(self, url: str, ffmpeg_path: str = 'ffmpeg'):
        self.url = url
        self.ffmpeg_path = ffmpeg_path
        self.title = 'unknown'
        self.save_path = f'download/{self.title}'

    @staticmethod
    def get_headers(mode: str = 'pc') -> dict:
        """获取随机的请求头。如果 mode 为 'pc' 则确保 User-Agent 属于桌面端。"""
        ua = UserAgent()
        random_ua = ua.random
        if mode == 'pc':
            while not ('Windows' in random_ua or 'Macintosh' in random_ua):
                random_ua = ua.random
        return {'User-Agent': random_ua}

    @staticmethod
    def extract_json_from_js(html_content: str, pattern: str) -> Optional[dict]:
        """从网页的 JavaScript 中提取 JSON 信息。"""
        match = re.search(pattern, html_content, re.S)
        if match:
            json_str = match.group(1)  # 提取 JSON 字符串部分
            try:
                return json.loads(json_str)
            except json.JSONDecodeError as e:
                print(f"JSON 解码错误: {e}")
        return None

    async def update_title_and_path(self, session: aiohttp.ClientSession):
        """
        单独获取页面标题，并更新 self.title 和 self.save_path，
        确保后续操作使用正确的保存路径。
        """
        async with session.get(self.url, headers=self.get_headers()) as response:
            html_text = await response.text()
            html_tree = etree.HTML(html_text)
            title_list = html_tree.xpath('//h1/text()')
            if title_list:
                title = title_list[0].strip()
                # 清理非法字符
                self.title = re.sub(r'[\\/*?:"<>|! ]', '', title)
            else:
                self.title = 'unknown'
            self.save_path = f"download/{self.title}"
            # 确保目录存在
            os.makedirs(self.save_path, exist_ok=True)
            return html_text

    async def download_file(self, url: str, file_path: str, session: aiohttp.ClientSession,
                            chunk_size: int = 1024 * 64):
        """
        分块下载文件，每次下载 chunk_size 字节写入到 file_path 中
        """
        headers = self.get_headers('any')
        headers['Referer'] = self.url
        async with session.get(url, headers=headers) as response:
            async with aiofiles.open(file_path, 'wb') as f:
                async for chunk in response.content.iter_chunked(chunk_size):
                    await f.write(chunk)
        print(f"文件已下载: {file_path}")

    async def get_subtitle_url(self, session: aiohttp.ClientSession, cookie: str) -> Optional[str]:
        """请求字幕的链接，获取字幕链接"""
        html = await self.update_title_and_path(session)
        subtitle_info = self.extract_json_from_js(html, self.PATTERN['subtitle'])
        if not subtitle_info:
            print(f'未提取到 {self.title} 视频信息')
            return None

        bvid = subtitle_info.get('bvid')
        aid = subtitle_info.get('aid')
        cid = subtitle_info.get('cid')

        headers = self.get_headers()
        headers['Cookie'] = cookie
        headers['Referer'] = 'https://www.bilibili.com/video/{}'.format(bvid)
        temp_url = f'https://api.bilibili.com/x/player/wbi/v2?aid={aid}&&cid={cid}'

        async with session.get(temp_url, headers=headers) as tmp_response:
            temp_json = await tmp_response.json()
            subtitle_url = jsonpath(temp_json, '$..subtitle_url')[0]
            subtitle_url = 'https:' + subtitle_url
            print(f"字幕url: {subtitle_url}")
            return subtitle_url

    async def get_subtitle(self, subtitle_url: str, session: aiohttp.ClientSession) -> Optional[dict]:
        """下载字幕数据（JSON格式）"""
        async with session.get(subtitle_url, headers=self.get_headers('any')) as response:
            try:
                subtitle_json = await response.json()
                return subtitle_json
            except Exception as e:
                print(f"获取字幕失败: {e}")
                return None

    async def save_subtitle_json(self, data: dict):
        """异步保存字幕数据为 JSON 文件"""
        if not os.path.exists(self.save_path):
            os.makedirs(self.save_path, exist_ok=True)
        path = os.path.join(self.save_path, f"{self.title}_subtitle.json")
        async with aiofiles.open(path, 'w', encoding='utf-8') as f:
            await f.write(json.dumps(data, ensure_ascii=False, indent=4))
        print(f'{self.title} 完整字幕数据已保存至 JSON 文件')

    async def save_subtitle_txt(self, data: dict):
        """异步保存字幕文本为 TXT 文件"""
        if not os.path.exists(self.save_path):
            os.makedirs(self.save_path, exist_ok=True)
        path = os.path.join(self.save_path, f"{self.title}_subtitle.txt")
        async with aiofiles.open(path, 'w', encoding='utf-8') as f:
            lines = jsonpath(data, '$..content')
            if lines:
                for line in lines:
                    await f.write(line + '\n')
        print(f'{self.title} 字幕文本信息已保存至 TXT 文件')

    async def get_video_url(self, session: aiohttp.ClientSession) -> Optional[tuple]:
        """请求视频页，获取视频链接的信息"""
        html = await self.update_title_and_path(session)
        video_info = self.extract_json_from_js(html, self.PATTERN['video'])
        if not video_info:
            print(f'未提取到 {self.title} 视频信息')
            return None

        video = jsonpath(video_info, "$..dash")[0]
        video_url = video['video'][0]['base_url']
        audio_url = video['audio'][0]['base_url']

        # 替换成 1080p60帧 的视频链接
        pattern = r'-1-(.*?).m4s'
        quality = self.QUALITY['video']['1080p_60fps']
        video_url = re.sub(pattern, lambda match: f"-1-{quality}.m4s", video_url)

        print(f'视频url: {video_url}')
        print(f'音频url: {audio_url}')
        return video_url, audio_url

    async def download_video_and_audio(self, video_url: str, audio_url: str, session: aiohttp.ClientSession):
        """分块下载视频和音频，并异步合并"""
        video_path = os.path.join(self.save_path, f'{self.title}_tmp.mp4')
        audio_path = os.path.join(self.save_path, f'{self.title}_tmp.mp3')

        # tasks = [
        #     asyncio.create_task(self.download_file(video_url, video_path, session)),
        #     asyncio.create_task(self.download_file(audio_url, audio_path, session))
        # ]
        # await asyncio.gather(*tasks)

        # 等待片刻确保文件系统写入完成
        await asyncio.sleep(0.5)
        await self.merge_video_audio(video_path, audio_path)

    async def merge_video_audio(self, video_path, audio_path):
        """使用 FFmpeg 异步快速合并视频和音频"""
        merge_path = Path(self.save_path) / f"{self.title}.mp4"

        # 确保文件路径正确
        video_path = Path(video_path)
        audio_path = Path(audio_path)

        # 检查文件是否存在
        if not video_path.exists():
            print(f"视频文件不存在: {video_path}")
            return
        if not audio_path.exists():
            print(f"音频文件不存在: {audio_path}")
            return

        cmd = [
            self.ffmpeg_path,
            "-y",  # 强制覆盖输出文件
            "-i", str(video_path),
            "-i", str(audio_path),
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "copy",  # 避免重新编码
            "-movflags", "faststart",
            "-loglevel", "error",  # 显示详细日志信息
            str(merge_path)
        ]

        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            if process.returncode == 0:
                print(f"{self.title} 视频合并完成")
                # 删除临时文件
                for path in [video_path, audio_path]:
                    try:
                        if os.path.exists(path):
                            os.remove(path)
                    except Exception as e:
                        print(f"删除 {path} 失败: {e}")
            else:
                print(f"FFmpeg 运行失败: {stderr.decode()}")
        except Exception as e:
            print(f"FFmpeg 异步运行失败: {e}")

    async def get_barrage_url(self, session, date):
        html = await self.update_title_and_path(session)
        barrage_info = self.extract_json_from_js(html, self.PATTERN['barrage'])
        if not barrage_info:
            print(f'未提取到 {self.title} 视频信息')
            return None

        cid = barrage_info.get('cid')

        barrage_url = f'https://api.bilibili.com/x/v2/dm/web/history/seg.so?type=1&oid={cid}&date={date}'
        return barrage_url

    async def get_barrage(self, barrage_url, session, cookie):
        headers = self.get_headers()
        headers['Cookie'] = cookie
        async with session.get(barrage_url, headers=headers) as response:
            try:
                barrage_bytes = await response.read()
                if barrage_bytes:
                    return barrage_bytes
                else:
                    date = barrage_url.split('=')[-1]
                    print(f'{date} 日期的弹幕为空')
                    return None
            except Exception as e:
                print(f"获取弹幕失败: {e}")
                return None

    async def save_barrage_txt(self, danmaku_list, date):
        """
        异步保存弹幕文本数据到 TXT 文件，仅包含弹幕内容。
        :param danmaku_list: 包含弹幕完整信息的列表
        """
        if not os.path.exists(self.save_path):
            os.makedirs(self.save_path, exist_ok=True)

        path = os.path.join(self.save_path, f"{self.title}_{date}_barrage.txt")
        async with aiofiles.open(path, 'w', encoding='utf-8') as f:
            for danmaku in danmaku_list:
                await f.write(danmaku.get("content", "") + '\n')

        print(f"{self.title} 弹幕文本信息已保存至 TXT 文件")

    async def save_barrage_json(self, danmaku_list, date):
        """
        异步保存完整弹幕数据到 JSON 文件，包含所有弹幕信息。
        :param danmaku_list: 包含弹幕完整信息的列表
        """
        if not os.path.exists(self.save_path):
            os.makedirs(self.save_path, exist_ok=True)

        path = os.path.join(self.save_path, f"{self.title}_{date}_barrage.json")
        async with aiofiles.open(path, 'w', encoding='utf-8') as f:
            await f.write(json.dumps(danmaku_list, ensure_ascii=False, indent=4))

        print(f"{self.title} 完整弹幕数据已保存至 JSON 文件")

    @staticmethod
    def parse_barrage_data(data):
        """
            解析 B 站的弹幕数据，并返回解析后的完整信息。

            先编辑 DmSegMobileReply.proto 里面的内容，然后运行下面的命令，生成相应的 DmSegMobileReply_pb2.py 文件：
            protoc --python_out=. DmSegMobileReply.proto
            然后把这个 DmSegMobileReply_pb2.py 导入进来，用来解析 blibli 弹幕

            :param data: 二进制弹幕数据
            :return: 包含完整弹幕信息的列表
        """
        from 日常练习 import DmSegMobileReply_pb2
        try:
            # 创建解析对象
            danmaku_response = DmSegMobileReply_pb2.BilibiliDanmakuResponse()
            danmaku_response.ParseFromString(data)

            # 存储弹幕完整信息
            danmaku_list = []
            for elem in danmaku_response.elems:
                formatted_danmaku = {
                    "id": elem.id,
                    "timestamp": f"{elem.progress / 1000:.2f} s",  # 出现时间，单位 ms
                    "mode": elem.mode,
                    "font_size": elem.fontsize,
                    "color": f"#{elem.color:06X}",  # 弹幕颜色，使用 16 进制表示
                    "user_hash": elem.midHash,
                    "content": elem.content,  # 弹幕文本内容
                    "send_time": datetime.fromtimestamp(elem.ctime).strftime("%Y-%m-%d %H:%M:%S"),
                    # 创建时间
                    "weight": elem.weight,
                    "action": elem.action if elem.action else "None",
                    "pool": elem.pool,
                    "id_str": elem.idStr
                }
                danmaku_list.append(formatted_danmaku)
                # print(f"弹幕内容: {elem.content}  |  颜色: {elem.color:#06X}  |  出现时间: {elem.progress / 1000:.2f} 秒")
            return danmaku_list  # 返回完整数据

        except Exception as e:
            print(f"解析失败: {e}")
            return None

    @staticmethod
    def generate_date_list(start_date='', num_days=1, date_format="%Y-%m-%d"):
        """生成一个日期字符串列表。"""
        if not start_date:
            # 获取当前日期
            print('时间不符合格式，请输入正确的日期格式，如：2025-02-17。\n程序日期参数已替换成当前日期。')
            start_date = datetime.now().strftime("%Y-%m-%d")

        date_list = []
        current_date = datetime.strptime(start_date, "%Y-%m-%d")

        for _ in range(num_days):
            date_list.append(current_date.strftime(date_format))
            current_date += timedelta(days=1)

        return date_list

    @staticmethod
    def get_w_rid(h):
        with open('哔哩哔哩评论逆向.js', 'r', encoding='utf-8') as f:
            js_code = f.read()
        context = execjs.compile(js_code)

        o = 'ea1db124af3c7062474693fa704f4ff8'
        w_rid = context.call('md5Encrypt', h + o)
        return w_rid

    async def get_comment_url_params(self, session, session_id=''):
        html = await self.update_title_and_path(session)
        comment_info = self.extract_json_from_js(html, self.PATTERN['comment'])
        if not comment_info:
            print(f'未提取到 {self.title} 视频信息')
            return None

        cid = comment_info.get('aid')
        wts = round(time.time())
        if session_id == '':
            pagination_str = '{"offset":""}'
        else:
            pagination_str = f'{{"offset":"{{\\"type\\":1,\\"direction\\":1,\\"session_id\\":\\"sessionid{session_id}\\",\\"data\\":{{}}}}"}}'
        tmp_pagination_str = urllib.parse.quote(pagination_str)

        params = {
            'mode': 3,
            'oid': cid,
            'pagination_str': tmp_pagination_str,
            'plat': 1,
            'seek_rpid': '',
            'type': 1,
            'web_location': 1315875,
            'wts': wts
        }
        h = '&'.join([f"{key}={value}" for key, value in params.items()])
        w_rid = self.get_w_rid(h)
        params['w_rid'] = w_rid
        pagination_str = urllib.parse.quote(pagination_str, safe=':,')
        params['pagination_str'] = pagination_str
        return params

    async def get_comment(self, session, params, cookie):
        oid = params['oid']
        pagination_str = params['pagination_str']
        w_rid = params['w_rid']
        wts = params['wts']
        url = f'https://api.bilibili.com/x/v2/reply/wbi/main?oid={oid}&type=1&mode=3&pagination_str={pagination_str}&plat=1&seek_rpid=&web_location=1315875&w_rid={w_rid}&wts={wts}'
        print(f'评论url: {url}')

        headers = self.get_headers()
        headers['Cookie'] = cookie

        try:
            async with session.get(url, headers=headers) as response:
                comment_json = await response.json()
                if comment_json['code'] != 0:
                    print(f'获取评论失败，code: {comment_json["code"]}，message: {comment_json["message"]}')
                    return None
                return comment_json
        except Exception as e:
            print(f"获取评论失败: {e}")
            return None

    async def save_comment_json(self, data, session_id):
        if not os.path.exists(self.save_path):
            os.makedirs(self.save_path, exist_ok=True)

        path = os.path.join(self.save_path, f"{self.title}_{session_id}_comment.json")
        async with aiofiles.open(path, 'w', encoding='utf-8') as f:
            await f.write(json.dumps(data, ensure_ascii=False, indent=4))

        print(f'{self.title} 完整评论数据已保存至 JSON 文件')

    async def save_comment_txt(self, data):
        if not os.path.exists(self.save_path):
            os.makedirs(self.save_path, exist_ok=True)

        messages = jsonpath(data, '$..message')

        path = os.path.join(self.save_path, f"{self.title}_comment.txt")
        async with aiofiles.open(path, 'a', encoding='utf-8') as f:
            for message in messages[1:]:
                await f.write(message + '\n')

        print(f'{self.title} 评论数据已保存至 TXT 文件')

    async def download_video(self, session):
        # 获取视频
        video_urls = await self.get_video_url(session)
        if video_urls is None:
            return
        video_url, audio_url = video_urls
        await self.download_video_and_audio(video_url, audio_url, session)

    async def download_subtitle(self, session, cookie):
        # 获取字幕（需要有效的 Cookie）
        subtitle_url = await self.get_subtitle_url(session, cookie)
        if subtitle_url:
            subtitle_data = await self.get_subtitle(subtitle_url, session)
            if subtitle_data:
                await self.save_subtitle_json(subtitle_data)
                await self.save_subtitle_txt(subtitle_data)

    async def download_barrage(self, session, cookie, start_date, num_days):
        # 获取弹幕（需要有效的 Cookie）
        date_list = self.generate_date_list(start_date, num_days)
        for date in date_list:
            barrage_url = await self.get_barrage_url(session, date)
            if barrage_url:
                barrage_bytes = await self.get_barrage(barrage_url, session, cookie)
                if barrage_bytes:
                    barrage_data = self.parse_barrage_data(barrage_bytes)
                    await self.save_barrage_txt(barrage_data, date)
                    await self.save_barrage_json(barrage_data, date)

    async def download_single_comment(self, session, cookie, session_id, page_id):
        # 获取评论
        params = await self.get_comment_url_params(session, session_id)
        comment_data = await self.get_comment(session, params, cookie)
        if comment_data:
            await self.save_comment_json(comment_data, page_id)
            await self.save_comment_txt(comment_data)
            session_id = jsonpath(comment_data, '$..session_id')[0]
            return session_id

    async def download_comment(self, session, comment_page, cookie):
        session_id = ''  # 初始为空
        for page in range(comment_page):
            # 请求下一页评论，必须带上上一页的 session_id，如果没有评论了，session_id 会再次变为空
            session_id = await self.download_single_comment(session, cookie, session_id, page)
            if not session_id:
                print('没有更多评论了')
                break


async def main(url: str, ffmpeg_path: str, cookie: str, start_date: str = '', num_days: int = 1, comment_page=1):
    spider = BlibliSpider(url, ffmpeg_path)
    async with aiohttp.ClientSession() as session:
        # await spider.download_video(session)
        #
        # await spider.download_subtitle(session, cookie)
        #
        # if start_date and num_days > 0:
        #     await spider.download_barrage(session, cookie, start_date, num_days)
        #
        # # 如果只是获取一页的评论，可以不传 cookie，如果要获取多页的，就需要传入 cookie
        # await spider.download_comment(session, comment_page, cookie)

        # 创建并发任务
        tasks = [
            asyncio.create_task(spider.download_video(session)),  # 确保下载视频
            asyncio.create_task(spider.download_subtitle(session, cookie)),
            asyncio.create_task(spider.download_comment(session, comment_page, cookie))
        ]

        if start_date and num_days > 0:
            tasks.append(asyncio.create_task(spider.download_barrage(session, cookie, start_date, num_days)))

        # 确保所有任务执行完再退出
        await asyncio.gather(*tasks)


if __name__ == '__main__':
    url = 'https://www.bilibili.com/video/BV1KdNHeCEXo'
    ffmpeg_path = r"D:\software\ffmpeg\bin\ffmpeg.exe"

    # 请将以下 cookie 替换为有效的 Cookie 信息，否则可能无法获取 字幕/弹幕/多页评论 数据
    # cookie = ''
    cookie = "buvid3=FC3F9C95-5406-8A81-5741-8FFC4AC3BC7743476infoc; b_nut=1729567743; _uuid=85B7ADCB-37AD-FCD3-710D10-CF878D6BA8D444347infoc; buvid4=05EFEE9C-355D-FFE8-2878-154830C61C4244572-024102203-yYZ%2BxhRupPZmcaMcUsZnTA%3D%3D; buvid_fp=831458c9fa4270b79cbab9dc976b58fd; header_theme_version=CLOSE; iflogin_when_web_push=0; DedeUserID=3493079742941623; DedeUserID__ckMd5=b0c2759b6b212f7a; enable_web_push=DISABLE; rpdid=|(u)YRJlYJYk0J'u~kmlY~)lu; hit-dyn-v2=1; CURRENT_BLACKGAP=0; fingerprint=06a65751b02f493a56ab8158ccdc68a7; LIVE_BUVID=AUTO7817344504142297; PVID=2; enable_feed_channel=DISABLE; CURRENT_QUALITY=80; home_feed_column=5; browser_resolution=1699-907; SESSDATA=a0a71da4%2C1755239211%2C289c7%2A21CjCNtEGpkBjSkBqtYZjz7hQAG6cFD5sQyhaltPFP9bUE3XSDAwGZbZ_t6Vnm11I8CCQSVnV1TW9pYjY1aEozRGtuZUZTRnNjcEktenJQTWFIazhMLXZkSzlZd25hZEtqVXhudlVIQVlobGhINHlkZzVGV3dIMmcyNENYYjd4SGdRZWUwSWhEOTFnIIEC; bili_jct=eb2a9fef5501a529416bf7d4faab63ff; sid=6hn05xnr; bp_t_offset_3493079742941623=1035130995721895936; CURRENT_FNVAL=4048; b_lsid=103A49182_19517F6FD64; bili_ticket=eyJhbGciOiJIUzI1NiIsImtpZCI6InMwMyIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3NDAxMjY1NTcsImlhdCI6MTczOTg2NzI5NywicGx0IjotMX0.F8-uvpYaCHJrCvmmZDXBAw99hiuKf-jyjCAM5f2q3uQ; bili_ticket_expires=1740126497"
    date = '2025-02-17'
    comment_page = 5
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main(url, ffmpeg_path, cookie, date, comment_page=comment_page))
