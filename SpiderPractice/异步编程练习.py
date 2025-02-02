#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 异步编程练习.py
Author      : wzw
Date Created: 2025/1/29
Description : Add your script's purpose here.
"""

#
# # 执行并发任务
# import asyncio
#
# async def fetch_data(n):
#     print(f"开始获取数据 {n}")
#     await asyncio.sleep(2)  # 模拟耗时操作
#     print(f"数据 {n} 获取完成")
#     return f"数据 {n}"
#
# async def main():
#     tasks = [fetch_data(i) for i in range(1, 4)]
#     results = await asyncio.gather(*tasks)
#     print("所有数据获取完毕：", results)
#
# asyncio.run(main())

# # 构建异步上下文管理器
# import asyncio
#
# class AsyncResource:
#     async def __aenter__(self):
#         print("异步资源初始化")
#         await asyncio.sleep(1)
#         return self
#
#     async def __aexit__(self, exc_type, exc, tb):
#         print("异步资源清理")
#         await asyncio.sleep(1)
#
# async def main():
#     async with AsyncResource() as resource:
#         print("使用异步资源中...")
#         await asyncio.sleep(2)
#
# asyncio.run(main())


# # 同时查询多个 API 接口
# import asyncio
# import aiohttp
#
# API_URLS = [
#     "https://jsonplaceholder.typicode.com/todos/1",
#     "https://jsonplaceholder.typicode.com/todos/2",
#     "https://jsonplaceholder.typicode.com/todos/3",
# ]
#
# async def fetch_api(url, session):
#     async with session.get(url) as response:
#         data = await response.json()
#         print(f"获取数据: {data['title']}")
#         return data
#
# async def main():
#     async with aiohttp.ClientSession() as session:
#         tasks = [fetch_api(url, session) for url in API_URLS]
#         results = await asyncio.gather(*tasks)
#         print("所有数据获取完成")
#
# asyncio.run(main())

# # 使用 Semaphore 限制任务数量
# import asyncio
# import aiohttp
#
# semaphore = asyncio.Semaphore(3)  # 限制并发数最多 3 个
#
# async def fetch(url, session):
#     async with semaphore:  # 只有 3 个任务可以同时运行
#         print(f"开始请求 {url}")
#         async with session.get(url) as response:
#             await asyncio.sleep(2)  # 模拟请求耗时
#             print(f"完成 {url}")
#             return await response.text()
#
# async def main():
#     urls = [
#         "https://www.example.com",
#         "https://www.python.org",
#         "https://www.baidu.com",
#         "https://www.jd.com",
#         "https://www.bilibili.com",
#     ]
#
#     async with aiohttp.ClientSession() as session:
#         tasks = [fetch(url, session) for url in urls]
#         await asyncio.gather(*tasks)
#
# asyncio.run(main())


# # 使用asyncio.Queue() 复用任务（任务池）
# import asyncio
# import aiohttp
#
# async def worker(name, queue, session):
#     while True:
#         url = await queue.get()
#         if url is None:  # 任务结束信号
#             break
#         print(f"{name} 开始请求 {url}")
#         async with session.get(url) as response:
#             await asyncio.sleep(2)  # 模拟耗时
#             print(f"{name} 完成 {url}")
#         queue.task_done()
#
# async def main():
#     urls = [
#         "https://www.example.com",
#         "https://www.python.org",
#         "https://www.baidu.com",
#         "https://www.jd.com",
#         "https://www.bilibili.com",
#     ]
#
#     queue = asyncio.Queue()
#
#     # 预先将所有任务加入队列
#     for url in urls:
#         await queue.put(url)
#
#     async with aiohttp.ClientSession() as session:
#         # 创建 3 个 worker 处理任务
#         workers = [asyncio.create_task(worker(f"Worker-{i}", queue, session)) for i in range(3)]
#
#         await queue.join()  # 等待队列里的任务完成
#
#         # 发送结束信号
#         for _ in workers:
#             await queue.put(None)
#
#         await asyncio.gather(*workers)  # 等待所有 worker 退出
#
# asyncio.run(main())
