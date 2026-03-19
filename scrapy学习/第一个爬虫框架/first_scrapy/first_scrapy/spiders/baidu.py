import scrapy
from scrapy.http import Response
from scrapy import cmdline


class BaiduSpider(scrapy.Spider):
    name = "baidu"
    allowed_domains = ["www.baidu.com"]
    start_urls = ["http://www.baidu.com/"]

    def parse(self, response: Response, **kwargs):
        print(response.status)
        p_ls = response.xpath("//p").extract()
        for p in p_ls:
            yield 1


if __name__ == '__main__':
    cmdline.execute("scrapy crawl baidu".split())
