#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : a_config_set.py
Author      : wzw
Date Created: 2025/4/26
Description : Add your script's purpose here.
"""

import sys
import types
import redis
import urllib3
import configparser
from pymongo import MongoClient
from confluent_kafka import Producer as ckProducer

# —— 1. 读取配置 ——
CONFIG_FILE = 'temu_sim_config.ini'
parser = configparser.ConfigParser(interpolation=None)
parser.read(CONFIG_FILE, encoding='utf-8')


# —— 2. 定义配置类 ——
class Config:
    """
    集中管理所有外部依赖的连接和参数。
    仅从 temu_sim_config.ini 读取，不依赖环境变量。
    """

    def __init__(self):
        # 基础信息
        self.name = parser.get('app', 'name', fallback='wzw')
        self.db_name = parser.get('app', 'db_name', fallback=self.name)
        self.user_name = parser.get('app', 'user_name', fallback=self.name)

        # MongoDB
        self.mongodb_url = parser.get('mongodb', 'url', fallback='')
        self.mongodb_db = parser.get('mongodb', 'db', fallback=self.db_name)

        # Redis 主实例
        self.redis_host = parser.get('redis', 'host', fallback='localhost')
        self.redis_port = parser.getint('redis', 'port', fallback=6379)
        self.redis_password = parser.get('redis', 'password', fallback='')
        self.redis_db = parser.getint('redis', 'db', fallback=0)

        # Redis 外网
        self.redis_host_waiwang = parser.get('redis_waiwang', 'host', fallback='localhost')
        self.redis_port_waiwang = parser.getint('redis_waiwang', 'port', fallback=6379)
        self.redis_password_waiwang = parser.get('redis_waiwang', 'password', fallback='')
        self.redis_db_waiwang = parser.getint('redis_waiwang', 'db', fallback=0)

        # Kafka
        self.kafka_conf = {
            'bootstrap.servers': parser.get('kafka', 'bootstrap.servers', fallback=''),
            'compression.type': parser.get('kafka', 'compression.type', fallback=''),
            'acks': parser.getint('kafka', 'acks', fallback=-1),
        }

        # Clash 配置
        self.clash_api_url = parser.get('clash', 'api_url', fallback='http://127.0.0.1:9090')
        self.selector_name = parser.get('clash', 'selector', fallback='GLOBAL')
        # 从 [clash.group_map] 节读取映射
        self.group_map = dict(parser.items('clash.group_map')) \
            if parser.has_section('clash.group_map') else {'GLOBAL': '国外流量'}
        self.socks5_host = parser.get('clash', 'socks5_host', fallback='127.0.0.1')
        self.socks5_port = parser.getint('clash', 'socks5_port', fallback=7891)
        self.secret = parser.get('clash', 'secret', fallback='')
        self.max_delay = parser.getint('clash', 'max_delay', fallback=1000)
        self.min_limit = parser.getint('clash', 'min_limit', fallback=5)
        exclude = parser.get('clash', 'exclude_nodes', fallback='')
        self.exclude_nodes = [n.strip() for n in exclude.split(',') if n.strip()]


        # —— 3. 依赖注入 ——
        # Mock kafka.vendor.six.moves.range：解决 Kafka 库依赖问题
        m = types.ModuleType('kafka.vendor.six.moves', 'Mock module')
        setattr(m, 'range', range)
        sys.modules['kafka.vendor.six.moves'] = m

        # 关闭 urllib3 警告
        urllib3.disable_warnings()

        # 初始化客户端
        self.mongo_client = MongoClient(self.mongodb_url)
        self.mongo_db = self.mongo_client[self.mongodb_db]

        self.redis_main = redis.Redis(
            host=self.redis_host,
            port=self.redis_port,
            db=self.redis_db,
            password=self.redis_password or None
        )

        self.kafka_client = ckProducer(self.kafka_conf)

        self.redis_waiwang = redis.Redis(
            host=self.redis_host_waiwang,
            port=self.redis_port_waiwang,
            db=self.redis_db_waiwang,
            password=self.redis_password_waiwang or None
        )

if __name__ == '__main__':
    # 全局单例，其他模块直接导入使用
    settings = Config()
