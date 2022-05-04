import datetime
from time import sleep

import pytz

from cron.monitor.items import TimelineSnapshot
from cron.monitor.pipelines import BangumiMonitorScarperPipepline, EVENT_KEY
from testing.testcases import TestCase
# from random import randrange

class PipelineTest(TestCase):
    def setUp(self):
        self.clear_cache()
        crawl_time = datetime.datetime(2022, 4, 29, 20, 6, 50, 123456, tzinfo=pytz.UTC)
        timestamps = [ crawl_time - datetime.timedelta(seconds=multiplier*4) for multiplier in range(20)]
        actions = [ "在玩", "在看", "在读", "想玩", "想看", "想读", "玩过", "看过",
                    "读过", "抛弃了", "在玩", "在看", "在读", "想玩",
                    "想看", "想读", "玩过", "看过", "读过", "搁置了", ]
        timelines = [
            (
                'user{}'.format(i % 5),
                [j for j in range((i % 5+1))]
            )
            for i in range(20)
        ]
        platforms = ['mobile' for i in range(5)] + ['web' for i in range(5)] + ['mobile' for i in range(10)]
        self.item = TimelineSnapshot(
            timelines=timelines,
            actions=actions,
            timestamps=timestamps,
            platforms=platforms,
        )

    def test_get_merged_events(self):
        pipeline = BangumiMonitorScarperPipepline()
        merged_events = pipeline.get_merged_events(self.item)
        self.assertEqual(len(merged_events), 17)

    def test_fanout_update_task(self):
        t0_merged_events = {
            'event:yyfll_在读_2022-05-03 03:15:00+00:00_web': ['303186'],
            'event:yyfll_读过_2022-05-03 03:14:00+00:00_web': ['41437'],
            'event:247173_看过_2022-05-03 03:14:00+00:00_web': ['347887'],
            'event:jinnan_在看_2022-05-03 03:13:00+00:00_web': ['212005'],
            'event:553397_抛弃了_2022-05-03 03:12:00+00:00_web': ['361280'],
            'event:516514_看过_2022-05-03 03:15:00+00:00_web': ['296076', '277954', '278658', '236020'],
            'event:516514_搁置了_2022-05-03 03:07:00+00:00_web': ['88868'],
            'event:516514_玩过_2022-05-03 03:07:00+00:00_web': ['283762', '293554', '136802'],
            'event:516514_抛弃了_2022-05-03 03:06:00+00:00_web': ['293554'],
            'event:516514_搁置了_2022-05-03 03:06:00+00:00_web': ['276', '233926'],
            'event:516514_看过_2022-05-03 03:06:00+00:00_web': ['531'],
            'event:516514_看过_2022-05-03 03:05:00+00:00_web': ['3774'],
            'event:msm831_想看_2022-05-03 03:04:00+00:00_web': ['361280'],
            'event:660094_玩过_2022-05-03 03:04:00+00:00_mobile': ['305045'],
            'event:382858_看过_2022-05-03 03:02:00+00:00_web': ['299434'],
            'event:605774_想看_2022-05-03 03:02:00+00:00_mobile': ['314638', '247182'],
            'event:109335_看过_2022-05-03 03:00:00+00:00_web': ['59583'],
            'event:660094_看过_2022-05-03 02:59:00+00:00_mobile': ['309670'],
            'event:misaki_rikka_在看_2022-05-03 02:59:00+00:00_mobile': ['379853'],
        }
        t1_merged_events = {
            'event:551598_想看_2022-05-03 03:16:00+00:00_mobile': ['56686'],
            # this event supposed to be 03:15:00 if no new sub merged to this
            # event, the ago time refresh, which is why we failed to find key
            # and treat entire sub_ids of this key to sub_to_be_update
            'event:yyfll_在读_2022-05-03 03:16:00+00:00_web': ['298455', '303186'],
            'event:yyfll_读过_2022-05-03 03:14:00+00:00_web': ['41437'],
            'event:247173_看过_2022-05-03 03:14:00+00:00_web': ['347887'],
            'event:jinnan_在看_2022-05-03 03:13:00+00:00_web': ['212005'],
            'event:553397_抛弃了_2022-05-03 03:12:00+00:00_web': ['361280'],
            # when calculate sub_is for this event key, if time part is 03:16:00
            # then current test would fail as there is no key for this user at
            # 03:16, which measn whatever crawl this time is brand new, there
            # would be 4 more sub to_be_updated
            'event:516514_看过_2022-05-03 03:15:00+00:00_web': ['296076', '277954', '278658', '236020', '218712'],
            'event:516514_搁置了_2022-05-03 03:07:00+00:00_web': ['88868'],
            'event:516514_玩过_2022-05-03 03:07:00+00:00_web': ['283762', '293554', '136802'],
            'event:516514_抛弃了_2022-05-03 03:06:00+00:00_web': ['293554'],
            'event:516514_搁置了_2022-05-03 03:06:00+00:00_web': ['276', '233926'],
            'event:516514_看过_2022-05-03 03:06:00+00:00_web': ['531'],
            'event:516514_看过_2022-05-03 03:05:00+00:00_web': ['3774'],
            'event:msm831_想看_2022-05-03 03:04:00+00:00_web': ['361280'],
            'event:660094_玩过_2022-05-03 03:04:00+00:00_mobile': ['305045'],
            'event:382858_看过_2022-05-03 03:02:00+00:00_web': ['299434'],
            'event:605774_想看_2022-05-03 03:02:00+00:00_mobile': ['314638', '247182'],
            'event:109335_看过_2022-05-03 03:00:00+00:00_web': ['59583'],
            'event:660094_看过_2022-05-03 02:59:00+00:00_mobile': ['309670'],
        }
        pipeline = BangumiMonitorScarperPipepline()
        t0_subs_to_be_updated = pipeline.fanout_update_task(t0_merged_events)
        print(t0_subs_to_be_updated)
        # his is not quite right, supposedly, should be start exact 1 min after
        # frist crawl, currently, it incur processing time in fanout_update_task
        sleep(60)
        t1_subs_to_be_updated = pipeline.fanout_update_task(t1_merged_events)
        print(t1_subs_to_be_updated)
        expected_subs_to_be_updated= ['218712', '56686', '298455', '303186']
        self.assertEqual(t1_subs_to_be_updated, set(expected_subs_to_be_updated))