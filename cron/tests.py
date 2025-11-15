from time import sleep

from cron.services import CronService
from testing.testcases import TestCase


class CronServiceTest(TestCase):
    def test_is_nsfw(self):
        # this test would fail bc test database doesn't have the valid token
        self.assertEqual(CronService.is_subject_nsfw(838), True)
        self.assertEqual(CronService.is_subject_nsfw(1), False)
