import scrapy
import os

from bangumi_scraper.items import Index, IndexSubject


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
        urls = []
        for i in range(1, 3):
            urls.append(
                'https://bangumi.tv/index/browser?orderby=collect&page={}'.format(
                    i))
        for url in urls:
            yield scrapy.Request(url=url,
                                 headers=self.headers, callback=self.parse)

    # resposnse <200 https://bangumi.tv/subject/69437>
    def parse(self, response):
        index_urls = response.css('#timeline h3 a::attr(href)').extract()
        for index_url in index_urls:
            yield scrapy.Request(url='https://bangumi.tv{}'.format(index_url),
                                 cookies=self.cookie, headers=self.headers,
                                 callback=self.parse2)

    def parse2(self, response):
        # from scrapy.shell import inspect_response
        # inspect_response(response, self)
        page_url = response.url
        index_id = int(page_url[page_url.rfind('/') + 1:])
        title = response.css('#header h1::text').get()
        author_name = response.xpath('//*[@id="columnSubjectBrowserA"]/div[1]/a').css('a::text').get()
        index_meta = response.xpath('//*[@id="columnSubjectBrowserA"]/div[1]/span/span')
        created_at = index_meta.css('span::text').extract()[0]

        if len(index_meta) == 2:
            fav_cnt = int(index_meta.css('span::text').extract()[1])
        else:
            fav_cnt = 0

        lines = []
        for line in response.css(
                '.line_detail span ::text, .line_detail span a::attr(href)').extract():
            # remove linebreak \r\n, which is default lineterminator is csv
            lines.append(line.strip())
        description = '<br>'.join(lines)

        # yield Index(index_id=index_id, title=title, author_name=author_name,
        #             fav_cnt=fav_cnt, created_at=created_at,
        #             description=description)

        subject_urls = response.css(
            '#browserItemList .subjectCover::attr(href)').extract()
        subject_names = response.css('#browserItemList h3 a::text').extract()
        # can't return null if no comment_box
        # response.css('#browserItemList #comment_box .text::text').extract()
        comments = []
        for item in response.css('#browserItemList .item.clearit'):
            # get is same as extract_first()
            comment = item.css('#comment_box .text::text').get()
            # remove line break without looping
            comments.append(comment.replace('\n', '').replace('\r', '').strip() if comment else comment)

        for i in range(len(subject_urls)):
            subject_id = subject_urls[i][subject_urls[i].rfind('/') + 1:]
            subject_name = subject_names[i]
            comment = comments[i]
            yield IndexSubject(index_id=index_id, subject_id=subject_id,
                               subject_name=subject_name, comment=comment)

    def close(self, reason):
        start_time = self.crawler.stats.get_value('start_time')
        finish_time = self.crawler.stats.get_value('finish_time')
        print('Total run time: {}'.format(finish_time - start_time))