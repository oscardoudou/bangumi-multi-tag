import logging

from celery import shared_task
from scrapy import signals
from twisted.internet import reactor

from cron.monitor.spider import Spider as MonitorSpider
from cron.update.spider import Spider as UpdateSpider
from scrapy.signalmanager import dispatcher

logger = logging.getLogger(__name__)

@shared_task(routing_key='update', time_limit=5)
def update_task(subject_id):
    # from cron.update import process
    # process.crawl(Spider, subject=subject_id)
    # process.start()
    # process.stop()
    from cron.update.spider import runner
    d = runner.crawl(UpdateSpider, subject=subject_id)
    d.addBoth(lambda _: reactor.stop())
    reactor.run()
    return subject_id


@shared_task(routing_key='default', time_limit=5)
def monitor_task(page_id):
    results = []
    def crawler_results(signal, sender, item, response, spider):
        results.append(item)
    dispatcher.connect(crawler_results, signal=signals.item_scraped)
    from cron.monitor.spider import runner
    d = runner.crawl(MonitorSpider, page_id=page_id)
    d.addBoth(lambda _: reactor.stop())
    reactor.run()
    subs_to_be_updated = results[0]
    print('to_be_updated: {}'.format(subs_to_be_updated))
    for sub in subs_to_be_updated:
        print('update_task.delay({})'.format(sub))
        update_task.delay(sub)
    return subs_to_be_updated