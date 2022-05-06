from bgm.settings import REDIS_EVENT_KEY_EXPIRE_TIME
from utils.redis_client import RedisClient


class RedisHelper:
    @classmethod
    def get_cached_sub_ids(cls, key):
        conn = RedisClient.get_connection()
        cached_sub_ids = []
        cached_raw_sublist = conn.lrange(key, 0, -1)
        for cached_raw_sub in cached_raw_sublist:
            cached_sub_ids.append(cached_raw_sub.decode())
        return cached_sub_ids

    @classmethod
    def load_sub_ids_to_cache(cls, key, sub_ids):
        conn = RedisClient.get_connection()
        serialized_list = []
        for crawled_sub in sub_ids:
            serialized_list.append(crawled_sub.encode())
        conn.rpush(key, *serialized_list)
        conn.expire(key, REDIS_EVENT_KEY_EXPIRE_TIME)