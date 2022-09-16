from bgm.settings import REDIS_EVENT_KEY_EXPIRE_TIME, REDIS_KEY_EXPIRE_TIME, REDIS_LIST_SIZE_LIMIT
from utils.redis_client import RedisClient
from utils.redis_serializers import DjangoModelSerializer
import logging

logger = logging.getLogger(__name__)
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

    @classmethod
    def load_objects(cls, key, queryset):
        conn = RedisClient.get_connection()
        # cache hit
        if conn.exists(key):
            logger.info('cache hit')
            serialized_list = conn.lrange(key, 0, -1)
            objects = []
            logger.info('before DjangoModelSerializer.deserialize')
            for serialized_data in serialized_list:
                deserialized_obj = DjangoModelSerializer.deserialize(
                    serialized_data)
                objects.append(deserialized_obj)
            logger.info('after DjangoModelSerializer.deserialize')
            return objects
        # cache miss
        logger.info('cache miss')
        logger.info('start of lazy_load_objects')
        lazy_load_objects = queryset[:REDIS_LIST_SIZE_LIMIT]
        # lazy_load_objects = queryset
        logger.info('end of lazy_load_objects slice')
        cls._load_objects_to_cache(key, lazy_load_objects)
        logger.info('end of _load_objects_to_cache')
        l = list(lazy_load_objects)
        logger.info('end of list assign')
        return l

    @classmethod
    def _load_objects_to_cache(cls, key, objects):
        conn = RedisClient.get_connection()
        serialized_list = []
        for obj in objects:
            serialized_data = DjangoModelSerializer.serialize(obj)
            serialized_list.append(serialized_data)
        if serialized_list:
            conn.rpush(key, *serialized_list)
            conn.expire(key, REDIS_KEY_EXPIRE_TIME)

    # @classmethod
    # def push_object(cls, key, object, queryset):
    #     conn = RedisClient.get_connection()
    #     if not conn.exists(key):
    #         cls._load_objects_to_cache(key, queryset)
    #         return
    #     serialized_data = DjangoModelSerializer.serialize(object)
    #     conn.rpush(key, serialized_data)
    #     conn.expire(key, REDIS_KEY_EXPIRE_TIME)