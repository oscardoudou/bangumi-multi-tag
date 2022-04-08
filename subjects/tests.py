from testing.testcases import TestCase
from utils.redis_client import RedisClient
from utils.redis_serializers import DjangoModelSerializer


class SubjectTest(TestCase):
    def test_caching_subject_in_redis(self):
        subject = self.create_subject(cat=1)
        tag = self.create_tag(cat=1)
        self.create_marking(subject=subject, tag=tag)
        conn = RedisClient.get_connection()
        serialized_data = DjangoModelSerializer.serialize(subject)
        conn.set('subject:{}'.format(subject.id), serialized_data)
        data = conn.get('subject:not_exists')
        self.assertEqual(data, None)

        serialized_data = conn.get('subject:{}'.format(subject.id))
        cached_subject = DjangoModelSerializer.deserialize(serialized_data)
        self.assertEqual(subject, cached_subject)