# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html
import os

import pymysql
import redis
# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem


class HentaiComicInfoPipeline:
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
        if spider.name == 'nhentai':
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

    def redis_deduplication(self, id):
        """检查数据是否已存在，并标记已处理"""
        redis_key = f"hentai:{id}"
        exists = self.redis_conn.exists(redis_key)  # 检查 Redis 是否已存在

        if exists:
            return False  # 数据已存在，跳过

        # 记录这个数据，并设置过期时间（30 天）
        self.redis_conn.setex(redis_key, 60 * 60 * 24 * 30, "1")
        return True  # 允许存入数据库

    def close_spider(self, spider):
        if spider.name == 'nhentai':
            if self.cursor:
                self.cursor.close()
            if self.mysql_conn:
                self.mysql_conn.close()
                print(f"{self.__class__.__name__} MySQL 连接已关闭！")
            if self.redis_conn:
                self.redis_conn.close()
                print(f"{self.__class__.__name__} Redis 连接已关闭！")

    def create_table(self):
        create_table_sql = """
            CREATE TABLE IF NOT EXISTS comic_info (
                comic_id VARCHAR(10) PRIMARY KEY,  -- 漫画 ID，通常是数字，长度适当
                title VARCHAR(255) NOT NULL,  -- 漫画标题
                parodies VARCHAR(255),  -- 同人原作
                characters VARCHAR(255),  -- 角色
                tags VARCHAR(255),  -- 标签
                artists VARCHAR(255),  -- 作者
                `groups` VARCHAR(255),  -- 团队
                languages VARCHAR(255),  -- 语言
                categories VARCHAR(50),  -- 分类
                pages INT,  -- 页数
                uploaded DATETIME,  -- 上传时间
                favorite_num INT,  -- 喜爱人数
                comic_url VARCHAR(255) NOT NULL  -- 详情页 URL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        self.cursor.execute(create_table_sql)
        print("数据表 `comic_info` 已检查/创建！")

    def process_item(self, item, spider):
        # 如果不存在这个键就说明这个信息不是要存储的
        if not 'comic_id' in item:
            return item

        # 数据去重
        if not self.redis_deduplication(item["comic_id"]):
            print(f"数据已存在，跳过：{item['comic_id']}")
            return item

        # 存储数据
        if spider.name == 'nhentai' and self.mysql_conn:
            self.insert_data(item)
            return item

    def insert_data(self, item):
        sql = """
                INSERT INTO comic_info (
            comic_id, title, parodies, characters, tags, artists, `groups`, languages, categories, pages, uploaded, favorite_num, comic_url
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, STR_TO_DATE(%s, '%%Y-%%m-%%d %%H:%%i:%%s'), %s, %s)
            """
        try:
            self.cursor.execute(sql, (
                item["comic_id"], item["title"], item["Parodies"], item["Characters"],
                item["Tags"], item["Artists"], item["Groups"], item["Languages"],
                item["Categories"], item["Pages"], item["Uploaded"], item["favorite_num"],
                item["comic_url"]
            ))
            self.mysql_conn.commit()
            print(f"插入数据成功：{item['comic_id']}")
        except Exception as e:
            self.mysql_conn.rollback()
            print(f"插入数据失败：{item['comic_id']}，错误：{e}")
            raise DropItem(f"MySQL 插入失败：{item['comic_id']}，错误：{e}")


class HentaiComicPicturePipeline:
    @classmethod
    def from_crawler(cls, crawler):
        """从 settings.py 读取数据库配置，会被 scrapy 自动调用"""
        settings = crawler.settings
        return cls(
            save_path=settings.get("SAVE_PATH", cls.get_save_path()),
            redis_host=settings.get("REDIS_HOST"),
            redis_port=settings.getint("REDIS_PORT"),
            redis_db=settings.getint("REDIS_DB"),
        )

    @staticmethod
    def get_save_path():
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # 当前 spider 所在目录
        PROJECT_DIR = os.path.dirname(BASE_DIR)  # Scrapy 项目根目录
        SAVE_PATH = os.path.join(PROJECT_DIR, "downloads")  # 存到项目根目录下的 downloads 文件夹
        return SAVE_PATH

    def __init__(self, save_path, redis_host, redis_port, redis_db):
        """初始化 MySQL 和 Redis 配置"""
        self.save_path = save_path
        self.redis_host = redis_host
        self.redis_port = redis_port
        self.redis_db = redis_db

    def open_spider(self, spider):
        if spider.name == 'nhentai':
            try:
                # 创建保存文件夹
                if not os.path.exists(self.save_path):
                    os.makedirs(self.save_path, exist_ok=True)
                    print(f'保存文件夹 {self.save_path} 已创建')
            except Exception as e:
                print(f"保存文件 {self.save_path} 夹创建失败: {e}")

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

    def redis_deduplication(self, gallery_id, page):
        """检查数据是否已存在，并标记已处理"""
        redis_key = f"hentai:{gallery_id}:{page}"
        exists = self.redis_conn.exists(redis_key)  # 检查 Redis 是否已存在

        if exists:
            return False  # 数据已存在，跳过

        # 记录这个数据，并设置过期时间（30 天）
        self.redis_conn.setex(redis_key, 60 * 60 * 24 * 30, "1")
        return True  # 允许存入数据库

    def close_spider(self, spider):
        if spider.name == 'nhentai':
            if self.redis_conn:
                self.redis_conn.close()
                print(f"{self.__class__.__name__} Redis 连接已关闭！")

    def process_item(self, item, spider):
        if spider.name == 'nhentai':
            # 如果不存在这个键就说明这个信息不是要存储的
            if not 'gallery_id' in item:
                return item

            # 数据去重
            if not self.redis_deduplication(item["gallery_id"], item["page"]):
                print(f"数据已存在，跳过：{item['gallery_id']}_{item['page']}")
                return item

            # 保存图片
            dir_path = os.path.join(self.save_path, item['dir_name'])
            if not os.path.exists(dir_path):
                os.makedirs(dir_path, exist_ok=True)

            pic_path = os.path.join(str(dir_path), f'{item["page"]}.{item["suffix"]}')
            with open(pic_path, 'wb') as f:
                f.write(item["pic_content"])

            return item
