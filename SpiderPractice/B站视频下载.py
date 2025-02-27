#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : B站视频下载.py
Author      : wzw
Date Created: 2025/2/25
Description : 把之前实现的B站视频下载部分整理一下，做成单独一个小脚本
              优化版支持并发控制的B站视频下载脚本
"""

import os
import re
import json
import asyncio
import aiohttp
import aiofiles
from lxml import etree
from jsonpath import jsonpath
from fake_useragent import UserAgent


class BilibiliVideoDownloader:
    def __init__(self, cookie="", ffmpeg_path='ffmpeg', save_path=""):
        self.cookie = cookie
        self.ffmpeg_path = ffmpeg_path
        self.save_path = save_path if save_path else 'downloads'
        os.makedirs(self.save_path, exist_ok=True)
        self.chunk_size = 1024 * 1024  # 1MB 块大小
        self.max_retries = 3  # 最大重试次数

    def sanitize_filename(self, name):
        """清理文件名中的非法字符"""
        return re.sub(r'[\\/:*?"<>|]', '', name).strip()

    async def get_headers(self, mode='any', need_cookie=False):
        """获取随机的请求头。如果 mode 为 'pc' 则确保 User-Agent 属于桌面端。"""
        ua = UserAgent()
        random_ua = ua.random
        if mode == 'pc':
            while not ('Windows' in random_ua or 'Macintosh' in random_ua):
                random_ua = ua.random
        headers = {'User-Agent': random_ua}
        if self.cookie and need_cookie:
            headers['Cookie'] = self.cookie
        return headers

    async def get_video_info(self, session, url):
        """获取视频元数据"""
        async with session.get(url, headers=await self.get_headers('pc', True)) as resp:
            html = await resp.text()

        # 提取视频标题
        title_match = etree.HTML(html).xpath('//h1/text()')
        if not title_match:
            print("无法获取视频标题")
            return None
        title = self.sanitize_filename(title_match[0])

        # 提取视频信息
        play_info = re.search(r"window.__playinfo__\s*=\s*({.*?})\s*</script>", html, re.S)
        if not play_info:
            print("未找到视频播放信息")
            return None

        try:
            video_info = json.loads(play_info.group(1))
            video_data = jsonpath(video_info, "$..dash")[0]
            return {
                'title': title,
                'video_url': video_data['video'][0]['baseUrl'],
                'audio_url': video_data['audio'][0]['baseUrl']
            }
        except Exception as e:
            print(f"解析视频信息失败: {e}")
            return None

    async def download_with_retry(self, session, title, url, file_path, referer):
        """带重试机制的分块下载"""
        for attempt in range(self.max_retries):
            try:
                async with session.get(
                        url,
                        headers={'Referer': referer, **await self.get_headers()},
                        timeout=aiohttp.ClientTimeout(total=60)
                ) as resp:
                    resp.raise_for_status()
                    async with aiofiles.open(file_path, 'wb') as f:
                        async for chunk in resp.content.iter_chunked(self.chunk_size):
                            await f.write(chunk)
                    return True
            except Exception as e:
                print(f"下载失败（尝试 {attempt + 1}/{self.max_retries}）: {title} {e}")
                if os.path.exists(file_path):
                    os.remove(file_path)
        return False

    async def process_video(self, session, url):
        """处理单个视频下载全流程"""
        meta = await self.get_video_info(session, url)
        if not meta:
            return

        print(f"开始下载: {meta['title']}")
        base_name = os.path.join(self.save_path, meta['title'])
        video_file = f"{base_name}_video.tmp"
        audio_file = f"{base_name}_audio.tmp"

        # 并行下载视频和音频
        download_tasks = [
            self.download_with_retry(session, meta['title'], meta['video_url'], video_file, url),
            self.download_with_retry(session, meta['title'], meta['audio_url'], audio_file, url)
        ]
        results = await asyncio.gather(*download_tasks)

        if all(results):
            await self.merge_streams(meta['title'], video_file, audio_file)
            print(f"下载完成: {meta['title']}")
        else:
            print(f"下载失败: {meta['title']}")

    async def merge_streams(self, title, video_path, audio_path):
        """使用FFmpeg合并音视频流"""
        output = os.path.join(self.save_path, f"{title}.mp4")
        cmd = [
            self.ffmpeg_path,
            '-y',
            '-i', video_path,
            '-i', audio_path,
            '-c:v', 'copy',
            '-c:a', 'copy',
            '-movflags', 'faststart',
            '-loglevel', 'error',
            output
        ]

        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        await proc.communicate()

        if proc.returncode == 0:
            for f in [video_path, audio_path]:
                try:
                    os.remove(f)
                except OSError as e:
                    print(f"删除临时文件失败: {e}")


async def worker(sem, session, downloader, url):
    """工作协程，带信号量控制"""
    async with sem:
        await downloader.process_video(session, url)


async def main(urls, cookie, ffmpeg_path, save_path, concurrency=5):
    downloader = BilibiliVideoDownloader(cookie, ffmpeg_path, save_path)
    sem = asyncio.Semaphore(concurrency)

    async with aiohttp.ClientSession() as session:
        tasks = [
            asyncio.create_task(worker(sem, session, downloader, url))
            for url in urls
        ]
        await asyncio.gather(*tasks)


if __name__ == '__main__':
    # 配置参数
    video_urls = ['https://www.bilibili.com/video/BV1EESTYmEUf', 'https://www.bilibili.com/video/BV1KdNHeCEXo']
    ffmpeg_path = r"D:\software\ffmpeg\bin\ffmpeg.exe"
    # 要下载 1080p 高清视频，必须要传入 cookie，否则只能下载到 480p 的视频
    cookie = ""
    save_dir = 'downloads'

    # 启动下载
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main(video_urls, cookie, ffmpeg_path, save_dir))
