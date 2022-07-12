import datetime
import os
import logging
from bangumi_scraper.pipelines import BangumiScraperPipeline
from utils.redis_helpers import RedisHelper

EVENT_KEY = 'event:{user}_{action}_{timestamp}_{platform}'
from utils.redis_client import RedisClient
# avoid setting REDIS_HOST, but settings are not configured error
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bgm.settings")
django.setup()
logger = logging.getLogger(__name__)

class BangumiMonitorScarperPipepline(BangumiScraperPipeline):
    def process_item(self, item, spider):
        merged_events = self.get_merged_events(item)
        logger.debug("merged_events: {}".format(merged_events))
        subs_to_be_updated = self.fanout_update_task(merged_events)
        return subs_to_be_updated

    def fanout_update_task(self, merged_events):
        subs_to_be_updated = set()
        for tuple_key, crawled_sublist in merged_events.items():
            logger.info('{}: {}'.format(tuple_key, crawled_sublist))
            sub_ids = self.get_sub_ids_for_key(tuple_key, crawled_sublist)
            subs_to_be_updated.update(sub_ids)
        logger.info('{}: {}'.format('subs_to_be_updated', subs_to_be_updated))
        return subs_to_be_updated

    def get_sub_ids_for_key(self, tuple_key, crawled_sub_ids):
        conn = RedisClient.get_connection()
        crawled_set = set(crawled_sub_ids)
        # event_key found
        user, action, timestamp, platform = tuple_key
        base_key = EVENT_KEY.format(user=user, action=action, timestamp=timestamp, platform=platform)
        # look back 5 min
        for i in range(5):
            prev_min_key = EVENT_KEY.format(user=user, action=action, timestamp=timestamp - datetime.timedelta(minutes=i), platform=platform)
            # if any derived eventkey found, compute incremental & update redis
            if conn.exists(prev_min_key):
                return self.get_incremental_sub_ids_and_udpate(prev_min_key, crawled_set)
        # if non derived event key found, simply write ids to redis
        RedisHelper.load_sub_ids_to_cache(base_key, crawled_sub_ids)
        return crawled_set

    def get_incremental_sub_ids_and_udpate(self, key, crawled_set):
        cached_sub_ids = RedisHelper.get_cached_sub_ids(key)
        cached_set = set(cached_sub_ids)
        remained = cached_set & crawled_set
        added = crawled_set ^ remained
        RedisHelper.load_sub_ids_to_cache(key, list(remained) + list(added))
        return added


    def get_merged_events(self, item):
        merged_events = {}
        for timeline, action, timestamp, platform in zip(item['timelines'],
                                                         item['actions'],
                                                         item['timestamps'],
                                                         item['platforms']):
            user = timeline[0]
            subs = timeline[1]
            tuple_key = (user, action, timestamp.replace(second=0, microsecond=0), platform)
            if tuple_key not in merged_events:
                merged_events[tuple_key] = subs
            else:
                merged_events[tuple_key] += subs
        return merged_events


