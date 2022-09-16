from bgm.settings import REDIS_KEY_EXPIRE_TIME
from tags.models import Tag
from tags.services import TagService
from testing.testcases import TestCase
from time import sleep
from utils.cache import TAG_CAT_PREFIX_PATTERN
from utils.redis_client import RedisClient

class TagServiceTests(TestCase):
    def setUp(self):
        self.clear_cache()
        self.tags = [
            self.create_tag(cat=1, name='{}'.format('foo'[:(i+1)]))
            for i in range(len('foo'))
        ]
        tags_length = len(self.tags)
        # f: 3, fo: 2, foo: 1
        for i in range(tags_length):
            self.tags[i].count = tags_length - i
            self.tags[i].save()

    def test_get_cached_tags(self):
        RedisClient.clear()
        conn = RedisClient.get_connection()
        prefix = 'fo'
        cat = 1
        key = TAG_CAT_PREFIX_PATTERN.format(cat, prefix)
        # cache miss
        self.assertEqual(conn.exists(key), False)
        queryset = Tag.objects.filter(cat=cat, name__contains=prefix).order_by('-count')
        tags = TagService.get_cached_tags(queryset, cat, prefix)
        self.assertEqual(tags[0].name, 'fo')
        self.assertEqual(tags[1].name, 'foo')
        # cache hit
        self.assertEqual(conn.exists(key), True)
        tags = TagService.get_cached_tags(queryset, cat, prefix)
        self.assertEqual(tags[0].name, 'fo')
        self.assertEqual(tags[1].name, 'foo')
        # cache expire
        sleep(REDIS_KEY_EXPIRE_TIME)
        self.assertEqual(conn.exists(key), False)
