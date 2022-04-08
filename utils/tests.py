from testing.testcases import TestCase
from utils.redis_client import RedisClient


class UtilsTest(TestCase):
    def setUp(self):
        self.clear_cache()

    def test_redis_client(self):
        conn = RedisClient.get_connection()
        conn.lpush('redis_key', 1)
        conn.lpush('redis_key', 2)
        cached_raw_list = conn.lrange('redis_key', 0, -1)
        self.assertEqual(cached_raw_list, [b'2', b'1'])

        RedisClient.clear()
        cached_raw_list = conn.lrange('redis_key', 0, -1)
        self.assertEqual(cached_raw_list, [])