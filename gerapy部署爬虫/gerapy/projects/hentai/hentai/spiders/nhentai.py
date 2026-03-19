import re
import random
from lxml import etree
from datetime import datetime
from scrapy.http import Request, Response
from urllib.parse import urlencode, urljoin
from scrapy_redis.spiders import RedisSpider

class NhentaiSpider(RedisSpider):
    name = "nhentai"

    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        settings = crawler.settings  # 获取 Scrapy 的 settings
        # 将 crawler 作为关键字参数传入 __init__
        spider = cls(
            max_page=settings.getint("MAX_PAGE", 20958),
            crawler=crawler,
            *args,
            **kwargs
        )
        spider.settings = settings  # 直接给 spider 赋值 settings
        return spider

    def __init__(self, max_page, crawler=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.max_page = max_page
        self.crawler = crawler  # 存储 crawler 对象

    def start_requests(self):
        start_url = "https://nhentai.net/"
        self.logger.info('NHentai Start!')
        for page in range(1, self.max_page):
            params = {"page": page}
            page_url = f"{start_url}?{urlencode(params)}"
            self.logger.info(f"Grab page_url:{page_url}")
            yield Request(
                url=page_url,
                callback=self.parse
            )

    def parse(self, response:Response, **kwargs):
        comics = response.xpath("//div[@class='gallery']/a")
        base_url = 'https://nhentai.net/'
        for comic in comics:
            part_url = comic.xpath("@href").get()
            comic_url = urljoin(base_url, part_url)
            self.logger.info(f"Grab comic_url:{comic_url}")
            yield Request(
                url=comic_url,
                callback=self.parse_comic_info,
                meta={'comic_url': comic_url}
            )

    def parse_comic_info(self, response):
        html = etree.HTML(response.text)
        info_data = self.extract_info(html)
        comic_url = response.meta['comic_url']
        info_data['comic_url'] = comic_url
        yield info_data

        gallery_id, suffix = self.get_gallery_id(html)
        if not gallery_id:
            self.logger.warning(f'未找到 {comic_url} 的图片ID')
            return

        page_num = info_data.get('Pages', 0)
        for page in range(1, page_num + 1):
            page_url = f'https://i{random.randint(1, 4)}.nhentai.net/galleries/{gallery_id}/{page}.{suffix}'
            # print(page_url)
            yield Request(
                url=page_url,
                callback=self.download_comic,
                meta={'title': info_data['title'], 'page': page, "gallery_id": gallery_id, 'suffix': suffix}
            )

    def extract_info(self, html):
        info_data = {}
        info = html.xpath("//div[@id='info']")[0]

        # 处理大概信息
        comic_id = info.xpath("./h3[@id='gallery_id']/text()")[0].strip('"')
        title = info.xpath("./h1[@class='title']/span[@class='pretty']/text()")[0]
        title = re.sub(r'[\\/*?:"<>|! ]', '', title.strip())
        info_data['comic_id'] = comic_id
        info_data['title'] = title

        # 处理细节信息
        details = info.xpath("./section[@id='tags']/div")
        for container in details:
            label = container.text.strip('"').strip().split(':')[0]  # 获取标签名称
            if 'hidden' in container.get('class'):
                info_data[label] = None
                continue

            tag_elements = container.xpath('.//span[@class="tags"]//a/span[@class="name"]')
            if tag_elements:
                info_data[label] = ''.join([tag.text.strip() for tag in tag_elements])
            else:
                info_data[label] = None

        # 处理上传时间
        uploaded_time = info.xpath('./section[@id="tags"]/div[contains(text(), "Uploaded")]/span/time/@datetime')
        if uploaded_time:
            uploaded_time = datetime.fromisoformat(uploaded_time[0][:-6])
            info_data['Uploaded'] = uploaded_time.strftime("%Y-%m-%d %H:%M:%S")
        else:
            info_data['Uploaded'] = None

            # 喜爱人数
        favorite_num = info.xpath('./div[@class="buttons"]//span[@class="nobold"]/text()')[0]
        favorite_num = int(favorite_num.strip('()'))
        info_data['favorite_num'] = favorite_num

        # 页数转成整数
        info_data['Pages'] = int(info_data['Pages'])

        return info_data

    def get_gallery_id(self, html):
        meta_contents = html.xpath("//meta/@content")
        for content in meta_contents:
            match = re.search(r'/galleries/(\d+)/cover\.(\w+)', content)
            if match:
                gallery_id = match.group(1)
                suffix = match.group(2)
                # print(gallery_id, suffix)
                return gallery_id, suffix
        return None, None

    def download_comic(self, response):
        # print(response.body)
        yield {
            'gallery_id': response.meta["gallery_id"],
            'dir_name': response.meta["title"],
            'page': response.meta["page"],
            'suffix': response.meta["suffix"],
            'pic_content': response.body,
        }
