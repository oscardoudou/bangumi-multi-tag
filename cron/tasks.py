from celery import shared_task
from twisted.internet import reactor

from cron.update.spider import Spider


@shared_task
def update_task(subject_id):
    # from cron.update import process
    # process.crawl(Spider, subject=subject_id)
    # process.start()
    # process.stop()
    from cron.update.spider import runner
    d = runner.crawl(Spider, subject=subject_id)
    d.addBoth(lambda _: reactor.stop())
    reactor.run()
    return subject_id