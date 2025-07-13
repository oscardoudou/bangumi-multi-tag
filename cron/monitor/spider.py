import logging
import sys
import re
import datetime
import traceback
import subprocess
import pytz
import scrapy
from scrapy.crawler import CrawlerProcess, CrawlerRunner
from os.path import dirname
# to manually run python cron/monitor/spider.py from top level folder
from twisted.internet import reactor

sys.path.append(dirname(dirname(sys.path[0])))
from bangumi_scraper.settings import HEADERS
from cron.monitor.items import TimelineSnapshot

logger = logging.getLogger(__name__)

class Spider(scrapy.Spider):
    name = 'timeline'

    def __init__(self, page_id=None):
        self.url = 'https://bangumi.tv/timeline?type=subject'
        # uncomment below when test against local actual db(not test db!) part1
        # self.url = 'file:///vagrant/timeline_{}.html'.format(page_id)

    def start_requests(self):
        yield scrapy.Request(url=self.url, headers=HEADERS, callback=self.parse)

    def parse(self, response, **kwargs):
        # from scrapy.shell import inspect_response
        # inspect_response(response, self)
        crawl_time = datetime.datetime.now(tz=pytz.UTC)
        try:
            logger.info("crawl_time: {}".format(crawl_time))
            links = response.css('#timeline ul li .info.clearit .l::attr(href)').extract()
            timelines = self.process_links(links)
            texts = response.css('#timeline ul li .info.clearit::text').extract()
            actions = self.process_texts(texts)
            dates = response.css('#timeline ul li .date span::text').extract()
            timestamps = self.process_dates(dates, crawl_time)
            extra_texts = response.css('#timeline ul li .date::text').extract()
            platforms = self.process_platforms(extra_texts)
            yield TimelineSnapshot(timelines=timelines,
                                   actions=actions,
                                   timestamps=timestamps,
                                   platforms=platforms,)
        except Exception as e:
            logger.error('Failed to parse timeline: {}'.format(''.join(traceback.format_exception(etype=type(e), value=e, tb=e.__traceback__))))
            with open('timeline_problematic_{}.html'.format(crawl_time), 'w') as snapshot_file:
                capture_page = ['curl', 'https://bangumi.tv/timeline?type=subject' ]
                subprocess.run(capture_page, stdout=snapshot_file)


    def process_dates(self, dates, crawl_time):
        timestamps = []
        for date in dates:
            ago = date.strip()
            timestamps.append(self.ago_to_datetime(ago, crawl_time))
        return timestamps

    # <div class="post_actions date">
    # <span title="2024-10-13 09:34" class="titleTip">23秒前</span> · mobile</div>
    def process_platforms(self, extra_texts):
        filtered_texts = [el.strip() for el in extra_texts if
                             el.strip() and '·' in el]
        platforms = []
        for extra_text in filtered_texts:
            platform = extra_text.split('·')[1]
            platforms.append(platform)
        return platforms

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