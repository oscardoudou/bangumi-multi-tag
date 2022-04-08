import random
from django.test import TestCase as DjangoTestCase
from subjects.models import Subject, Marking
from tags.models import Tag
from utils.redis_client import RedisClient


class TestCase(DjangoTestCase):
    def create_subject(self, cat, name=None):
        if name is None:
            name = 'default subject name'
        return Subject.objects.create(cat=cat, name=name)

    def create_tag(self, cat, name=None):
        if name is None:
            name = 'default tag name'
        return Tag.objects.create(cat=cat, name=name)

    def create_marking(self, subject, tag, count=None):
        if count is None:
            count = random.randint(1, 10)
        return Marking.objects.create(subject=subject, tag=tag, count=count)

    def clear_cache(self):
        RedisClient.clear()