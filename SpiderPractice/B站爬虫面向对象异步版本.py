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
"""
from datetime import datetime

"""
待改进问题：
1. cookie动态化
2. 合并视频和音频成为完整的音视频（2/16使用ffmpeg解决）
3. 评论获取
4. 高码率视频下载
"""

import os
import re
import json
import asyncio
import aiohttp
import aiofiles
from lxml import etree
from typing import Optional
from jsonpath import jsonpath
from fake_useragent import UserAgent


class BlibliSpider:
    # 用于从页面中提取 JSON 数据的正则表达式
    pattern = {
        "video": r"window.__playinfo__\s*=\s*(.*?)\s*</script>",
        "subtitle": r"window.__INITIAL_STATE__\s*=\s*({.*?});",
        "barrage": r"window.__INITIAL_STATE__\s*=\s*({.*?});",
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
        subtitle_info = self.extract_json_from_js(html, self.pattern['subtitle'])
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
        video_info = self.extract_json_from_js(html, self.pattern['video'])
        if not video_info:
            print(f'未提取到 {self.title} 视频信息')
            return None

        video = jsonpath(video_info, "$..dash")[0]
        video_url = video['video'][0]['base_url']
        audio_url = video['audio'][0]['base_url']
        print(f'视频url: {video_url}')
        print(f'音频url: {audio_url}')
        return video_url, audio_url

    async def download_video_and_audio(self, video_url: str, audio_url: str, session: aiohttp.ClientSession):
        """分块下载视频和音频，并异步合并"""
        video_path = os.path.join(self.save_path, f'{self.title}_tmp.mp4')
        await self.download_file(video_url, video_path, session)
        print("视频下载完成")

        audio_path = os.path.join(self.save_path, f'{self.title}_tmp.mp3')
        await self.download_file(audio_url, audio_path, session)
        print("音频下载完成")

        # 等待片刻确保文件系统写入完成
        await asyncio.sleep(0.5)
        await self.merge_video_and_audio(video_path, audio_path)

    async def merge_video_and_audio(self, video_path: str, audio_path: str):
        """使用 FFmpeg 异步合并视频和音频"""
        merge_path = os.path.join(self.save_path, f"{self.title}.mp4")
        cmd = [
            self.ffmpeg_path,
            "-i", video_path,
            "-i", audio_path,
            "-map", "0:v",
            "-map", "1:a",
            "-c:v", "copy",
            "-c:a", "aac",
            merge_path,
            "-loglevel", "quiet"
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
            else:
                print(f"FFmpeg 运行失败: {stderr.decode()}")
        except Exception as e:
            print(f"FFmpeg 异步运行失败: {e}")

        # 异步删除临时文件
        try:
            if os.path.exists(video_path):
                os.remove(video_path)
            if os.path.exists(audio_path):
                os.remove(audio_path)
        except Exception as e:
            print(f"删除临时文件失败: {e}")

    async def get_barrage_url(self, session):
        html = await self.update_title_and_path(session)
        barrage_info = self.extract_json_from_js(html, self.pattern['barrage'])
        if not barrage_info:
            print(f'未提取到 {self.title} 视频信息')
            return None

        cid = barrage_info.get('cid')

        barrage_url = f'https://api.bilibili.com/x/v2/dm/web/history/seg.so?type=1&oid={cid}&date=2025-02-17'
        return barrage_url

    async def get_barrage(self, barrage_url, session, cookie):
        headers = self.get_headers()
        headers['Cookie'] = cookie
        async with session.get(barrage_url, headers=headers) as response:
            try:
                barrage_bytes = await response.read()
                return barrage_bytes
            except Exception as e:
                print(f"获取弹幕失败: {e}")
                return None

    async def save_barrage_txt(self, danmaku_list):
        """
        异步保存弹幕文本数据到 TXT 文件，仅包含弹幕内容。
        :param danmaku_list: 包含弹幕完整信息的列表
        """
        if not os.path.exists(self.save_path):
            os.makedirs(self.save_path, exist_ok=True)

        path = os.path.join(self.save_path, f"{self.title}_barrage.txt")
        async with aiofiles.open(path, 'w', encoding='utf-8') as f:
            for danmaku in danmaku_list:
                await f.write(danmaku.get("content", "") + '\n')

        print(f"{self.title} 弹幕文本信息已保存至 TXT 文件")

    async def save_barrage_json(self, danmaku_list):
        """
        异步保存完整弹幕数据到 JSON 文件，包含所有弹幕信息。
        :param danmaku_list: 包含弹幕完整信息的列表
        """
        if not os.path.exists(self.save_path):
            os.makedirs(self.save_path, exist_ok=True)

        path = os.path.join(self.save_path, f"{self.title}_barrage.json")
        async with aiofiles.open(path, 'w', encoding='utf-8') as f:
            await f.write(json.dumps(danmaku_list, ensure_ascii=False, indent=4))

        print(f"{self.title} 完整弹幕数据已保存至 JSON 文件")

    def parse_barrage_data(self, data):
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


async def main(url: str, ffmpeg_path: str, cookie: str):
    spider = BlibliSpider(url, ffmpeg_path)
    async with aiohttp.ClientSession() as session:
        # 获取视频和音频 URL
        video_urls = await spider.get_video_url(session)
        if video_urls is None:
            return
        video_url, audio_url = video_urls

        # 下载视频和音频，并异步合并
        await spider.download_video_and_audio(video_url, audio_url, session)

        # 获取字幕 URL（需要有效的 Cookie）
        subtitle_url = await spider.get_subtitle_url(session, cookie)
        if subtitle_url:
            subtitle_data = await spider.get_subtitle(subtitle_url, session)
            if subtitle_data:
                await spider.save_subtitle_json(subtitle_data)
                await spider.save_subtitle_txt(subtitle_data)

        # 获取弹幕 URL（需要有效的 Cookie）
        barrage_url = await spider.get_barrage_url(session)
        if barrage_url:
            barrage_bytes = await spider.get_barrage(barrage_url, session, cookie)
            if barrage_bytes:
                barrage_data = spider.parse_barrage_data(barrage_bytes)
                await spider.save_barrage_txt(barrage_data)
                await spider.save_barrage_json(barrage_data)


if __name__ == '__main__':
    url = 'https://www.bilibili.com/video/BV1KdNHeCEXo/'
    ffmpeg_path = r"D:\software\ffmpeg\bin\ffmpeg.exe"
    # 请将以下 cookie 替换为有效的 Cookie 信息，否则可能无法获取 字幕/弹幕 数据
    cookie = "buvid3=FC3F9C95-5406-8A81-5741-8FFC4AC3BC7743476infoc; b_nut=1729567743; _uuid=85B7ADCB-37AD-FCD3-710D10-CF878D6BA8D444347infoc; buvid4=05EFEE9C-355D-FFE8-2878-154830C61C4244572-024102203-yYZ%2BxhRupPZmcaMcUsZnTA%3D%3D; buvid_fp=831458c9fa4270b79cbab9dc976b58fd; header_theme_version=CLOSE; iflogin_when_web_push=0; DedeUserID=3493079742941623; DedeUserID__ckMd5=b0c2759b6b212f7a; enable_web_push=DISABLE; rpdid=|(u)YRJlYJYk0J'u~kmlY~)lu; hit-dyn-v2=1; CURRENT_BLACKGAP=0; fingerprint=06a65751b02f493a56ab8158ccdc68a7; LIVE_BUVID=AUTO7817344504142297; PVID=2; enable_feed_channel=DISABLE; CURRENT_QUALITY=80; home_feed_column=5; browser_resolution=1699-907; bili_ticket=eyJhbGciOiJIUzI1NiIsImtpZCI6InMwMyIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3Mzk4NjkxODQsImlhdCI6MTczOTYwOTkyNCwicGx0IjotMX0.zC7759VQHroWSSJAxW2Bs3TRr5oi6DPWymNzWb90Ahw; bili_ticket_expires=1739869124; bp_t_offset_3493079742941623=1034180034127986688; SESSDATA=a0a71da4%2C1755239211%2C289c7%2A21CjCNtEGpkBjSkBqtYZjz7hQAG6cFD5sQyhaltPFP9bUE3XSDAwGZbZ_t6Vnm11I8CCQSVnV1TW9pYjY1aEozRGtuZUZTRnNjcEktenJQTWFIazhMLXZkSzlZd25hZEtqVXhudlVIQVlobGhINHlkZzVGV3dIMmcyNENYYjd4SGdRZWUwSWhEOTFnIIEC; bili_jct=eb2a9fef5501a529416bf7d4faab63ff; sid=6hn05xnr; CURRENT_FNVAL=4048; b_lsid=5ABE8C43_19512D5A6A4"
    # cookie = ''
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main(url, ffmpeg_path, cookie))
