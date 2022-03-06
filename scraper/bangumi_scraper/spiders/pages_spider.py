import scrapy
import os

def getCookie():
    cookie = os.getenv('COOKIE')
    dict = {}
    cookie = cookie.replace(' ', '').split(';')
    for x in cookie:
        x = x.split('=')
        dict[x[0]] = x[1]
    return dict


class PagesSpider(scrapy.Spider):
    name = 'pages'
    cookie = getCookie()

    headers = {
      "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/98.0.4758.102 Safari/537.36",
      # "Referer": "https://bangumi.tv/index/24629"
    }

    # request <GET https://bangumi.tv/subject/69437>
    def start_requests(self):
        urls = [
                'https://bangumi.tv/subject/69436',
                'https://bangumi.tv/subject/69437',
                ]
        for url in urls:
            yield scrapy.Request(url=url, cookies=self.cookie,
                                 headers=self.headers, callback=self.parse)

    # resposnse <200 https://bangumi.tv/subject/69437>
    def parse(self, response):
        page_url = response.url
        page_id = page_url[page_url.rfind('/') + 1:]

        tag_section = response.css('div.subject_tag_section').extract()
        print(tag_section)

