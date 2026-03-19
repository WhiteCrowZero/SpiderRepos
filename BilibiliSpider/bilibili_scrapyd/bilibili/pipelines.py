# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html
# useful for handling different item types with a single interface

import redis
import pymysql
from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem


class BilibiliPipeline:
    @classmethod
    def from_crawler(cls, crawler):
        """从 settings.py 读取数据库配置，会被 scrapy 自动调用"""
        settings = crawler.settings
        return cls(
            mysql_host=settings.get("MYSQL_HOST"),
            mysql_port=settings.getint("MYSQL_PORT"),
            mysql_user=settings.get("MYSQL_USER"),
            mysql_password=settings.get("MYSQL_PASSWORD"),
            mysql_db=settings.get("MYSQL_DB"),
            mysql_charset=settings.get("MYSQL_CHARSET"),
            redis_host=settings.get("REDIS_HOST"),
            redis_port=settings.getint("REDIS_PORT"),
            redis_db=settings.getint("REDIS_DB"),
        )

    def __init__(self, mysql_host, mysql_port, mysql_user, mysql_password, mysql_db, mysql_charset,
                 redis_host, redis_port, redis_db):
        """初始化 MySQL 和 Redis 配置"""
        self.mysql_host = mysql_host
        self.mysql_port = mysql_port
        self.mysql_user = mysql_user
        self.mysql_password = mysql_password
        self.mysql_db = mysql_db
        self.mysql_charset = mysql_charset
        self.redis_host = redis_host
        self.redis_port = redis_port
        self.redis_db = redis_db

    def open_spider(self, spider):
        if spider.name == 'barrage':
            try:
                # 连接 MySQL
                self.mysql_conn = pymysql.connect(
                    host=self.mysql_host,
                    port=self.mysql_port,
                    user=self.mysql_user,
                    password=self.mysql_password,
                    db=self.mysql_db,
                    charset=self.mysql_charset
                )
                self.cursor = self.mysql_conn.cursor()
                print(f"{self.__class__.__name__} MySQL 数据库已连接！")
                self.create_table()
            except Exception as e:
                print(f"MySQL 连接失败: {e}")
                self.mysql_conn = None

            try:
                # 连接 Redis
                self.redis_conn = redis.StrictRedis(
                    host=self.redis_host,
                    port=self.redis_port,
                    db=self.redis_db,
                    decode_responses=True
                )
                print(f"{self.__class__.__name__} Redis 连接成功！")
            except Exception as e:
                print(f"Redis 连接失败: {e}")
                self.redis_conn = None

    def redis_deduplication(self, type, id):
        """检查数据是否已存在，并标记已处理"""
        redis_key = f"bilibili:{type}:{id}"
        exists = self.redis_conn.exists(redis_key)  # 检查 Redis 是否已存在

        if exists:
            return False  # 数据已存在，跳过

        # 记录这个数据，并设置过期时间（30 天）
        self.redis_conn.setex(redis_key, 60 * 60 * 24 * 30, "1")
        return True  # 允许存入数据库

    def create_table(self):
        pass

    def process_item(self, item, spider):
        pass

    def insert_data(self, item, spider):
        pass

    def close_spider(self, spider):
        if spider.name == 'barrage':
            if self.cursor:
                self.cursor.close()
            if self.mysql_conn:
                self.mysql_conn.close()
                print(f"{self.__class__.__name__} MySQL 连接已关闭！")
            if self.redis_conn:
                self.redis_conn.close()
                print(f"{self.__class__.__name__} Redis 连接已关闭！")


class BilibiliVideoInfoPipeline(BilibiliPipeline):

    def create_table(self):
        create_table_sql = """
            CREATE TABLE IF NOT EXISTS video_info (
                video_id BIGINT PRIMARY KEY,        -- 视频 ID
                video_url VARCHAR(255) NOT NULL,    -- 视频 URL
                title VARCHAR(255) NOT NULL,        -- 标题
                author VARCHAR(100),                -- 作者
                `desc` TEXT,                        -- 描述
                tag VARCHAR(100),                   -- 标签
                honors TEXT,                        -- 荣誉
                cover_url VARCHAR(500),             -- 封面图 URL
                publish_time TIMESTAMP              -- 发布时间
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """
        self.cursor.execute(create_table_sql)
        print("数据表 `video_info` 已检查/创建！")

    def process_item(self, item, spider):
        # 数据去重
        if not self.redis_deduplication("video_info", item["video_id"]):
            print(f"数据已存在，跳过：{item['video_id']}")
            return item

        if spider.name == 'barrage' and self.mysql_conn:
            self.insert_data(item, spider)
            return item

    def insert_data(self, item, spider):
        sql = """
                INSERT INTO video_info (video_id,video_url, title, author, `desc`, tag, honors, cover_url, publish_time) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, FROM_UNIXTIME(%s))
            """
        try:
            self.cursor.execute(sql, (
                item["video_id"],
                item["video_url"],
                item["title"],
                item["author"],
                item["desc"],
                item["tag"],
                item["honors"],
                item["cover_url"],
                item["publish_time"]
            ))
            self.mysql_conn.commit()
            print(f"插入数据成功：{item['video_id']}")
        except Exception as e:
            self.mysql_conn.rollback()
            print(f"插入数据失败：{item['video_id']}，错误：{e}")
            raise DropItem(f"MySQL 插入失败：{item['video_id']}，错误：{e}")


class BilibiliBarragePipeline(BilibiliPipeline):

    def create_table(self):
        create_table_sql = """
            CREATE TABLE IF NOT EXISTS barrage (
                id BIGINT PRIMARY KEY,            -- 数据唯一标识符
                video_id BIGINT,                  -- 数据视频编号
                timestamp FLOAT,                  -- 时间戳（使用浮点数存储）
                mode INT,                         -- 模式（整数）
                font_size INT,                    -- 字体大小
                color VARCHAR(15),                -- 字体颜色（HEX值，最多15个字符）
                user_hash VARCHAR(32),            -- 用户哈希（长度32）
                content TEXT,                     -- 内容文本
                send_time DATETIME               -- 发送时间（日期时间格式）
            );
        """
        self.cursor.execute(create_table_sql)
        print("数据表 `barrage` 已检查/创建！")

    def process_item(self, item, spider):
        # barrage 有自带的 id（不是 video_id ）
        if not ("id" in item):
            return item
        # 数据去重
        if not self.redis_deduplication("barrage", item["id"]):
            print(f"数据已存在，跳过：{item['id']}")
            return item
        # 保存数据
        if spider.name == 'barrage' and self.mysql_conn:
            self.insert_data(item, spider)
            return item

    def insert_data(self, item, spider):
        sql = """
                INSERT INTO barrage (
                    id, video_id, timestamp, mode, font_size, color, user_hash, content, send_time
                ) VALUES (%s, %s,%s, %s, %s, %s, %s, %s, %s)
             """
        try:
            self.cursor.execute(sql, (
                item["id"], item["video_id"], item["timestamp"], item["mode"], item["font_size"],
                item["color"], item["user_hash"], item["content"], item["send_time"]
            ))
            self.mysql_conn.commit()
            print(f"插入数据成功：{item['id']}")
        except Exception as e:
            self.mysql_conn.rollback()
            print(f"插入数据失败：{item['id']}，错误：{e}")
            raise DropItem(f"MySQL 插入失败：{item['id']}，错误：{e}")
