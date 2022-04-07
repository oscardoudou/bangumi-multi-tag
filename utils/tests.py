import random

from django.test import TestCase as DjangoTestCase
from rest_framework.test import APIClient

from subjects.models import Subject, Marking
from tags.models import Tag


class TestCase(DjangoTestCase):
    @property
    def anonymous_client(self):
        if hasattr(self, '_anonymous_client'):
            return self._anonymous_client
        self._anonymous_client = APIClient()
        return self._anonymous_client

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
            count = random.randint(1,10)
        return Marking.objects.create(subject=subject, tag=tag, count=count)