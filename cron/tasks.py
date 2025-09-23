import logging
from celery import shared_task
from scrapy import signals
from twisted.internet import reactor

from cron.monitor.spider import Spider as MonitorSpider
from cron.update.spider import Spider as UpdateSpider
from cron.usercollection.spider import UserCollectionSpider
from cron.services import CronService
from scrapy.signalmanager import dispatcher
from subjects.models import Subject

logger = logging.getLogger(__name__)

@shared_task(routing_key='usercollection', time_limit=5)
def collection_task(user_id, subject_type, status):
    """ 
    Celery task to scrape user collection data for a specific user, subject type, and status.
    
    Args:
        user_id (str): User ID to scrape collections for
        subject_type (int): Subject type (1=Book, 2=Anime, 3=Music, 4=Game, 6=Real)
        status (int): Collection status (1=想看, 2=看过, 3=在看, 4=搁置, 5=抛弃)
    
    Returns:
        dict: Summary of the task execution
    """
    logger.info(f'Starting collection task for user {user_id}, subject_type {subject_type}, status {status}')

    from cron.usercollection.spider import runner
    d = runner.crawl(UserCollectionSpider, user_id=user_id, subject_type=subject_type, status=status)
    d.addBoth(lambda _: reactor.stop())
    reactor.run()
    return user_id


@shared_task(routing_key='update', time_limit=5)
def update_task(subject_id, nsfw):
    # from cron.update import process
    # process.crawl(Spider, subject=subject_id)
    # process.start()
    # process.stop()
    from cron.update.spider import runner
    d = runner.crawl(UpdateSpider, subject=subject_id, nsfw=nsfw)
    d.addBoth(lambda _: reactor.stop())
    reactor.run()
    return subject_id


@shared_task(routing_key='default', time_limit=5)
def monitor_task(page_id=None):
    results = []
    def crawler_results(signal, sender, item, response, spider):
        results.append(item)
    dispatcher.connect(crawler_results, signal=signals.item_scraped)
    from cron.monitor.spider import runner
    d = runner.crawl(MonitorSpider, page_id=page_id)
    d.addBoth(lambda _: reactor.stop())
    reactor.run()
    subs_to_be_updated = results[0]
    # convert list of string to list of int for later set oeperation
    subs_to_be_updated = set(int(sub) for sub in subs_to_be_updated)

    existing_subs = Subject.objects.filter(id__in=subs_to_be_updated).values('id', 'nsfw')
    existing_sub_ids = set()
    nsfw_sub_ids = set()
    for sub in existing_subs:
        # None or false won't be picked up here
        if sub['nsfw']:
            nsfw_sub_ids.add(sub['id'])
        existing_sub_ids.add(sub['id'])
    non_existing_sub_ids = subs_to_be_updated ^ existing_sub_ids

    for sub in non_existing_sub_ids:
        if CronService.is_subject_nsfw(sub):
            nsfw_sub_ids.add(sub)

    # non_nsfw_sub_ids = subs_to_be_updated ^ nsfw_sub_ids
    #
    # for sub in non_nsfw_sub_ids:
    #     update_task.delay(sub, False)

    logger.info('nsfw_sub_ids: {}'.format(nsfw_sub_ids))
    for sub in nsfw_sub_ids:
        logger.debug('update_task.delay({})'.format(sub))
        update_task.delay(sub, True)
    return nsfw_sub_ids
