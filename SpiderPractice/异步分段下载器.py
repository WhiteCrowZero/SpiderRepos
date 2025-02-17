#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 异步分段下载器.py
Author      : wzw
Date Created: 2025/2/14
Description : 基于 韩 之前写的下载器，进行了一些修改和完善
                改进：
                    1. 添加必要注释说明
                    2. 使用原生支持异步的 aiohttp 和 aiofiles
                    3. 完善文件合并函数
"""

import os
import math
import time
import shutil
import asyncio
import aiohttp
import aiofiles
from pathlib import Path
from urllib.parse import urlparse
from typing import Optional, Tuple
from fake_useragent import UserAgent


def clear_folder(folder_path):
    """清空指定文件夹的所有内容（不删除该文件夹）"""
    if os.path.exists(folder_path):
        for item in os.scandir(folder_path):
            if item.is_file():
                os.remove(item.path)
            elif item.is_dir():
                shutil.rmtree(item.path)


def calculate_speed(size: int, time_span: float):
    """计算当前下载速度"""
    time_span = time_span if time_span > 0 else 0.0001  # 防止分母为 0
    speed = size / time_span  # bytes/s

    if speed >= 1024 * 1024:
        speed /= (1024 * 1024)
        unit = "MB/s"
    elif speed >= 1024:
        speed /= 1024
        unit = "KB/s"
    else:
        unit = "byte/s"

    return f"{round(speed, 2)} {unit}"


async def download_partial_file(session: aiohttp.ClientSession, url: str, unit: str, start: int, end: int,
                                folder_path: str, filename: str, chunk_size=1024 * 1024):
    """
    根据分段下载文件的一部分

    :param session: 共享的 aiohttp 会话
    :param url: 目标文件的下载 URL
    :param unit: HTTP Range 请求的单位（通常是 "bytes"）
    :param start: 下载起始位置
    :param end: 下载结束位置
    :param folder_path: 存放分片文件的文件夹路径
    :param filename: 原始文件名（用于日志输出）
    :param chunk_size: 每次下载的块大小（默认 1 MB）
    """

    # 设置 HTTP 头部，实现分块下载
    headers = {
        "Range": f"{unit}={start}-{end}",
        "User-Agent": UserAgent().random
    }

    # 计算分段文件，并确保父目录存在
    splice_filename = f"{start}-{end}.tmp"
    filepath = os.path.join(folder_path, splice_filename)

    # 控制打印频率
    downloaded_size = 0
    start_time = time.time()
    last_print_time = start_time
    PRINT_INTERVAL = 3  # 3秒打印一次

    # 下载内容
    try:
        async with session.get(url, headers=headers) as response:
            async with aiofiles.open(filepath, 'wb') as file:
                async for chunk in response.content.iter_chunked(chunk_size):
                    if chunk:
                        await file.write(chunk)
                        downloaded_size += len(chunk)

                    # 计算下载速度
                    if time.time() - last_print_time >= PRINT_INTERVAL:
                        speed = calculate_speed(downloaded_size, time.time() - start_time)
                        print(f"{filename} [{start}-{end}] 速度：{speed}")
                        last_print_time = time.time()  # 更新上次打印时间
    except Exception as e:
        print(f"下载出错: {filename} [{start}-{end}] {e}")


async def get_download_info(url: str, session: aiohttp.ClientSession) -> Tuple[
    bool, str, str, Optional[str], Optional[int]]:
    """获取待下载文件的基本信息，为下一步分段下载做准备"""
    async with session.head(url) as response:
        headers = response.headers

        accept_ranges = headers.get("Accept-Ranges")  # 服务器是否支持分块下载（断点续传）
        content_disposition = headers.get("Content-Disposition")  # 服务器返回的文件名
        content_length = headers.get("Content-Length")  # 文件大小

        # 判断是否支持分块下载（Accept-Ranges 存在且不为 "none"）
        support_split = bool(accept_ranges and accept_ranges.lower() != "none")

        # 如果服务器没有提供 Content-Disposition，则从 URL 解析文件名
        if not content_disposition:
            parsed_url = urlparse(url)
            content_disposition = Path(parsed_url.path).name or "unknown_file"  # 提取 URL 路径中的文件名
            suffix = content_disposition.split('.')[-1] if '.' in content_disposition else 'unkown'
            content_disposition = content_disposition.replace(".", "_")

        # Content-Length 可能为 None，转换为 int 时要做处理
        content_length = int(content_length) if content_length else None

        return support_split, content_disposition, suffix, accept_ranges, content_length


async def merge_file(save_path: str, filename: str, suffix: str):
    # 处理读取文件位置和保存文件的名称
    folder_path = os.path.join(save_path, filename)
    filename += '.' + suffix
    merged_file_path = os.path.join(folder_path, filename)

    # 获取所有分片文件
    splices = list(filter(lambda x: x.endswith('.tmp'), os.listdir(folder_path)))
    splices = sorted(splices, key=lambda x: int(x.split('-')[0]))  # 按起始字节排序
    print(f"开始合并 {len(splices)} 个分片...")

    # 异步写入文件
    async with aiofiles.open(merged_file_path, "wb") as final_file:
        for splice in splices:
            splice_path = os.path.join(folder_path, splice)
            async with aiofiles.open(splice_path, "rb") as part_file:
                data = await part_file.read()
                await final_file.write(data)

            # 删除分片，释放存储空间
            os.remove(splice_path)

    print(f"文件合并完成：{merged_file_path}")


async def download_file(url: str, save_path: str, segment: int = 8):
    start_time = time.time()
    assert segment >= 1  # 断言分段段数

    async with aiohttp.ClientSession() as session:
        # 获取基本信息，并判断是否支持异步
        support_split, filename, suffix, unit, size = await get_download_info(url, session)
        if not support_split:
            raise RuntimeError("服务器不支持分段下载")
        if size is None or size <= 0:
            raise RuntimeError("无法获取有效的文件大小")
        splice_size = math.ceil(size / segment)

        # 创建并清空存放分片的文件夹（只操作一次）
        folder_path = os.path.join(save_path, filename)
        os.makedirs(folder_path, exist_ok=True)
        clear_folder(folder_path)

        # 创建相应任务
        task_list = [
            asyncio.create_task(
                download_partial_file(session, url, unit, i * splice_size, (i + 1) * splice_size - 1, folder_path,
                                      filename)
            ) for i in range(segment - 1)
        ]
        # 最后一部分单独添加，防止计算超出
        task_list.append(
            asyncio.create_task(
                download_partial_file(session, url, unit, (segment - 1) * splice_size, size, folder_path, filename)
            )
        )

        # 等待任务完成，并合并文件
        await asyncio.gather(*task_list)
        await merge_file(save_path, filename, suffix)

    # 下载总用时
    total_time = time.time() - start_time
    total_size = size / 1024 / 1024
    total_speed = total_size / total_time
    print(f'总共花费时间：{total_time:.2f} 秒，文件大小：{total_size:.2f} MB，速度：{total_speed:.2f} MB/s。')


def main(download_url, save_path, segment):
    try:
        loop = asyncio.get_event_loop()
        loop.run_until_complete(download_file(download_url, save_path, segment))
    except Exception as e:
        print(f'发生错误：{e}')


if __name__ == "__main__":
    save_path = r"temp"
    # download_url = r"https://releases.ubuntu.com/24.04/ubuntu-24.04.1-desktop-amd64.iso"
    download_url = r"https://cdn.npmmirror.com/binaries/git-for-windows/v2.11.1.mingit-prerelease.4/MinGit-2.11.1.mingit.prerelease.4-32-bit.zip"
    segment = 5

    main(download_url, save_path, segment)
