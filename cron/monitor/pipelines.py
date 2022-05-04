import os
import logging
from bangumi_scraper.pipelines import BangumiScraperPipeline

EVENT_KEY = 'event:{user}_{action}_{timestamp}_{platform}'
REDIS_KEY_EXPIRE_TIME = 90
from utils.redis_client import RedisClient
# avoid setting REDIS_HOST, but settings are not configured error
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bgm.settings")
django.setup()
logger = logging.getLogger(__name__)

class BangumiMonitorScarperPipepline(BangumiScraperPipeline):
    def process_item(self, item, spider):
        merged_events = self.get_merged_events(item)
        print(merged_events)
        subs_to_be_updated = self.fanout_update_task(merged_events)
        return subs_to_be_updated

    def fanout_update_task(self, merged_events):
        subs_to_be_updated = set()
        for key, crawled_sublist in merged_events.items():
            logger.info('{}: {}'.format(key, crawled_sublist))
            sub_ids = self.get_sub_ids_for_key(key, crawled_sublist)
            subs_to_be_updated.update(sub_ids)
        logger.info('{}: {}'.format('subs_to_be_updated', subs_to_be_updated))
        return subs_to_be_updated

    def get_sub_ids_for_key(self, key, crawled_sub_ids):
        conn = RedisClient.get_connection()
        crawled_set = set(crawled_sub_ids)
        cached_sublist = []
        # event_key found
        if conn.exists(key):
            cached_raw_sublist = conn.lrange(key, 0, -1)
            for cached_raw_sub in cached_raw_sublist:
                cached_sublist.append(cached_raw_sub.decode())
            cached_set = set(cached_sublist)
            remained = cached_set & crawled_set
            added = crawled_set ^ remained
            self._load_sub_ids_to_cache(key, list(remained) + list(added))
            return added
        self._load_sub_ids_to_cache(key, crawled_sub_ids)
        return crawled_set

    def _load_sub_ids_to_cache(self, key, sub_ids):
        conn = RedisClient.get_connection()
        serialized_list = []
        for crawled_sub in sub_ids:
            serialized_list.append(crawled_sub.encode())
        conn.rpush(key, *serialized_list)
        conn.expire(key, REDIS_KEY_EXPIRE_TIME)


    def get_merged_events(self, item):
        merged_events = {}
        for timeline, action, timestamp, platform in zip(item['timelines'],
                                                         item['actions'],
                                                         item['timestamps'],
                                                         item['platforms']):
            user = timeline[0]
            subs = timeline[1]
            key = EVENT_KEY.format(user=user, action=action,
                                   timestamp=timestamp.replace(second=0,
                                                               microsecond=0),
                                   platform=platform)
            logger.info('{}: {}'.format(key, subs))
            if key not in merged_events:
                merged_events[key] = subs
            else:
                merged_events[key] += subs
        return merged_events


