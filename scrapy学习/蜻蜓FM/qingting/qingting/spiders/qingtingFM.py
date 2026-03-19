import scrapy
from scrapy import cmdline
from scrapy.http import Response


class QingTingFMSpider(scrapy.Spider):
    name = "qingting"
    allowed_domains = ["m.qingting.fm", "pic.qtfm.cn"]
    start_urls = ["http://m.qingting.fm/rank/"]

    def parse(self, response: Response, **kwargs):
        a_list = response.xpath("//div[@class='rank-list']/a")

        for a in a_list:
            rank = a.xpath("./div[@class='badge']/text()").extract_first()
            img_url = a.xpath("./img/@src").extract_first()
            title = a.xpath("./div[@class='content']/div[@class='title']/text()").extract_first()
            desc = a.xpath("./div[@class='content']/div[@class='desc']/text()").extract_first()
            hot_number = a.xpath(".//div[@class='info-item'][1]/span/text()").extract_first()
            chapter_number = a.xpath(".//div[@class='info-item'][2]/span/text()").extract_first()

            info = {
                'type': 'text',
                'rank': rank,
                'img_url': img_url,
                'title': title,
                'desc': desc,
                'hot_number': hot_number,
                'chapter_number': chapter_number,
            }
            print(info)

            yield info

    #         # 构造新的请求对象: 使用cb_kwargs传递形参
    #         yield scrapy.Request(img_url, callback=self.parse_image, cb_kwargs={"image_name": title})
    #
    # def parse_image(self, response: Response, image_name):
    #     image_info = {
    #         'type': 'image',
    #         'name': image_name + '.png',
    #         'image': response.body  # 请求到的图片信息
    #     }
    #     yield image_info


if __name__ == '__main__':
    cmdline.execute('scrapy crawl qingting'.split())
