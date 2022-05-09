import sys
import re
import datetime
import pytz
import scrapy
from scrapy.crawler import CrawlerProcess, CrawlerRunner
from os.path import dirname
# to manually run python cron/monitor/spider.py from top level folder
from twisted.internet import reactor

sys.path.append(dirname(dirname(sys.path[0])))
from bangumi_scraper.settings import HEADERS
from cron.monitor.items import TimelineSnapshot


class Spider(scrapy.Spider):
    name = 'timeline'

    def __init__(self, page_id=None):
        self.page_id = page_id

    def start_requests(self):
        # url = 'https://bangumi.tv/timeline?type=subject'
        url = 'file:///vagrant/timeline_{}.html'.format(self.page_id)
        yield scrapy.Request(url=url, headers=HEADERS, callback=self.parse)

    def parse(self, response, **kwargs):
        # from scrapy.shell import inspect_response
        # inspect_response(response, self)
        crawl_time = datetime.datetime.now(tz=pytz.UTC)
        print(crawl_time)
        links = response.css('#timeline ul li .info.clearit .l::attr(href)').extract()
        timelines = self.process_links(links)
        texts = response.css('#timeline ul li .info.clearit::text').extract()
        actions = self.process_texts(texts)
        dates = response.css('#timeline ul li .date::text').extract()
        timestamps, platforms = self.process_dates(dates, crawl_time)
        yield TimelineSnapshot(timelines=timelines,
                               actions=actions,
                               timestamps=timestamps,
                               platforms=platforms,)

    def process_dates(self, dates, crawl_time):
        timestamps = []
        platforms = []
        for date in dates:
            parts = date.split('·')
            ago = parts[0].strip()
            platform = parts[1].strip()
            timestamps.append(self.ago_to_datetime(ago, crawl_time))
            platforms.append(platform)
        return timestamps, platforms

    def ago_to_datetime(self, ago, crawl_time):
        if ago.find('分钟') != -1:
            deltas = re.split('分钟前', ago)
            minute = int(deltas[0])
            timestamp = crawl_time - datetime.timedelta(minutes=minute)
            return timestamp
        deltas = re.split('分|秒前', ago)
        if len(deltas) == 3:
            minute = int(deltas[0])
            second = int(deltas[1])
            timestamp = crawl_time - datetime.timedelta(minutes=minute, seconds=second)
        else:
            second = int(deltas[0])
            timestamp = crawl_time - datetime.timedelta(seconds=second)
        return timestamp

    def process_links(self, links):
        timeline = []
        for link in links:
            if link.find('user') == 19:
                user = link.rsplit('/', 1)[-1]
                timeline.append((user, []))
            else:
                subject = link.rsplit('/', 1)[-1]
                timeline[len(timeline)-1][1].append(subject)
        return timeline

    def process_texts(self, texts):
        actions = []
        for text in texts:
            t = (text.replace('\n', '').replace('\r', '').strip())
            if t in ["在玩", "在看", "在读", "在听", "想玩", "想看", "想读", "想听", "玩过", "看过", "读过", "听过", "抛弃了", "搁置了", ]:
                actions.append(t)
        return actions




runner = CrawlerRunner(settings={
    'ROBOTSTXT_OBEY': False,
    # 'LOG_LEVEL': 'INFO',
    'LOG_FILE': 'timeline.log',
    'LOG_LEVEL': 'INFO',
    'ITEM_PIPELINES': {
        'cron.monitor.pipelines.BangumiMonitorScarperPipepline': 300,
        # 'bangumi_scraper.pipelines.BangumiScraperPipeline': 300
    },
})

# process.crawl(Spider, page_id=sys.argv[1])
# process.start()

# d = runner.crawl(Spider, page_id=sys.argv[1])
# d.addBoth(lambda _: reactor.stop())
# reactor.run()