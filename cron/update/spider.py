import os
import sys
import scrapy
from scrapy.crawler import CrawlerProcess, CrawlerRunner
from twisted.internet import reactor
# sys.path.append(os.path.dirname(os.path.dirname(sys.path[0])))
sys.path.append(os.path.dirname(sys.path[0]))
from bangumi_scraper.settings import HEADERS
from bangumi_scraper.spiders.spider import SubjectSpider
from bangumi_scraper.items import SubjectTagRecord
from bangumi_scraper.utils import extractDate

def getCookie():
    cookie = os.getenv('COOKIE')
    dict = {}
    cookie = cookie.replace(' ', '').split(';')
    for x in cookie:
        x = x.split('=')
        dict[x[0]] = x[1]
    return dict


class Spider(SubjectSpider):
    name = 'subjectUpdate'
    cookie = getCookie()

    def __init__(self, subject=None, nsfw=None):
        self.subject = subject
        self.nsfw = nsfw

    def start_requests(self):
        urls = ['https://bangumi.tv/subject/{}'.format(self.subject)]

        for url in urls:
            yield scrapy.Request(url=url, headers=HEADERS, cookies=self.cookie,
                                 callback=self.parse)

    def parse(self, response, **kwargs):
        subject_id = int(response.url.rsplit('/', 1)[-1])
        subject_type, subject_type_id = self.parseSubjectTypeId(response)
        date = self.parseDate(subject_type, response)
        tag = self.parseTag(response)
        rating, votes, ranking = self.parseRating(response)
        name, name_cn = self.parseName(response)
        img_url = self.parseImageUrl(response)

        yield SubjectTagRecord(subject_id=subject_id,
                               subject_type_id=subject_type_id,
                               name=name,
                               name_cn=name_cn,
                               img_url=img_url,
                               date=extractDate(date),
                               tag=tag,
                               rating=rating,
                               votes=votes,
                               ranking=ranking,
                               nsfw=self.nsfw)



runner = CrawlerRunner(settings={
    # 'FEEDS': {
    #     'subjectUpdate.json': {
    #         'format': 'json',
    #     },
    # },
    # 'FEED_EXPORT_ENCODING': 'utf-8',
    # 'DEFAULT_REQUEST_HEADERS': {
    #     'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    #     'Accept-Language': 'en',
    # },
    'ROBOTSTXT_OBEY': False,
    'LOG_FILE': 'subjectUpdate.log',
    'LOG_LEVEL': 'INFO',
    'ITEM_PIPELINES': {
        'cron.update.pipelines.BangumiUpdateScraperPipeline': 300,
        # 'bangumi_scraper.pipelines.BangumiScraperPipeline': 300
    },
})

# d = runner.crawl(Spider, subject=139043)
# d.addBoth(lambda _: reactor.stop())
# reactor.run()