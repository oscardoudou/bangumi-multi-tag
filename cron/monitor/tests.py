import datetime
from time import sleep

import pytz

from cron.monitor.items import TimelineSnapshot
from cron.monitor.pipelines import BangumiMonitorScarperPipepline
from testing.testcases import TestCase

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
            ('user1', '在读', datetime.datetime(2022, 5, 4, 20, 38), 'web'): ['303186'],
            ('user1', '读过', datetime.datetime(2022, 5, 4, 20, 37), 'web'): ['41437'],
            ('user2', '看过', datetime.datetime(2022, 5, 4, 20, 36), 'web'): ['347887'],
            ('user3', '在看', datetime.datetime(2022, 5, 4, 20, 35), 'web'): ['212005'],
            ('user4', '抛弃了', datetime.datetime(2022, 5, 4, 20, 34), 'web'): ['361280'],
            ('user5', '看过', datetime.datetime(2022, 5, 4, 20, 37), 'web'): ['296076', '277954', '278658', '236020'],
            ('user5', '搁置了', datetime.datetime(2022, 5, 4, 20, 29), 'web'): ['88868'],
            ('user5', '玩过', datetime.datetime(2022, 5, 4, 20, 29), 'web'): ['283762', '293554', '136802'],
            ('user5', '抛弃了', datetime.datetime(2022, 5, 4, 20, 29), 'web'): ['293554'],
            ('user5', '搁置了', datetime.datetime(2022, 5, 4, 20, 28), 'web'): ['276', '233926'],
            ('user5', '看过', datetime.datetime(2022, 5, 4, 20, 28), 'web'): ['531'],
            ('user5', '看过', datetime.datetime(2022, 5, 4, 20, 27), 'web'): ['3774'],
            ('user6', '想看', datetime.datetime(2022, 5, 4, 20, 27), 'web'): ['361280'],
            ('user7', '玩过', datetime.datetime(2022, 5, 4, 20, 26), 'mobile'): ['305045'],
            ('user8', '看过', datetime.datetime(2022, 5, 4, 20, 24), 'web'): ['299434'],
            ('user9', '想看', datetime.datetime(2022, 5, 4, 20, 25), 'mobile'): ['314638', '247182'],
            ('user10', '看过', datetime.datetime(2022, 5, 4, 20, 22), 'web'): ['59583'],
            ('user7', '看过', datetime.datetime(2022, 5, 4, 20, 22), 'mobile'): ['309670'],
            ('user11', '在看', datetime.datetime(2022, 5, 4, 20, 22), 'mobile'): ['379853'],
        }
        t1_merged_events = {
            ('user12', '想看', datetime.datetime(2022, 5, 4, 20, 38), 'mobile'): ['56686'],
            ('user1', '在读', datetime.datetime(2022, 5, 4, 20, 39), 'web'): ['298455', '303186'],
            ('user1', '读过', datetime.datetime(2022, 5, 4, 20, 37), 'web'): ['41437'],
            ('user2', '看过', datetime.datetime(2022, 5, 4, 20, 36), 'web'): ['347887'],
            ('user3', '在看', datetime.datetime(2022, 5, 4, 20, 35), 'web'): ['212005'],
            ('user4', '抛弃了', datetime.datetime(2022, 5, 4, 20, 34), 'web'): ['361280'],
            ('user5', '看过', datetime.datetime(2022, 5, 4, 20, 38), 'web'): ['296076', '277954', '278658', '236020', '218712'],
            ('user5', '搁置了', datetime.datetime(2022, 5, 4, 20, 29), 'web'): ['88868'],
            ('user5', '玩过', datetime.datetime(2022, 5, 4, 20, 29), 'web'): ['283762', '293554', '136802'],
            ('user5', '抛弃了', datetime.datetime(2022, 5, 4, 20, 29), 'web'): ['293554'],
            ('user5', '搁置了', datetime.datetime(2022, 5, 4, 20, 28), 'web'): ['276', '233926'],
            ('user5', '看过', datetime.datetime(2022, 5, 4, 20, 28), 'web'): ['531'],
            ('user5', '看过', datetime.datetime(2022, 5, 4, 20, 27), 'web'): ['3774'],
            ('user6', '想看', datetime.datetime(2022, 5, 4, 20, 27), 'web'): ['361280'],
            ('user7', '玩过', datetime.datetime(2022, 5, 4, 20, 26), 'mobile'): ['305045'],
            ('user8', '看过', datetime.datetime(2022, 5, 4, 20, 24), 'web'): ['299434'],
            ('user9', '想看', datetime.datetime(2022, 5, 4, 20, 25), 'mobile'): ['314638', '247182'],
            ('user10', '看过', datetime.datetime(2022, 5, 4, 20, 22), 'web'): ['59583'],
            ('user7', '看过', datetime.datetime(2022, 5, 4, 20, 22), 'mobile'): ['309670'],
        }
        pipeline = BangumiMonitorScarperPipepline()
        t0_subs_to_be_updated = pipeline.fanout_update_task(t0_merged_events)
        # his is not quite right, supposedly, should be start exact 1 min after
        # frist crawl, currently, it incur processing time in fanout_update_task
        sleep(60)
        t1_subs_to_be_updated = pipeline.fanout_update_task(t1_merged_events)
        expected_subs_to_be_updated = ['218712', '56686', '298455',]
        self.assertEqual(t1_subs_to_be_updated, set(expected_subs_to_be_updated))

    # user1: 303186: 在读
    # user1: 41437: 读过
    # user2: 347887: 看过
    # user3: 212005: 在看
    # user4: 361280: 抛弃了
    # user5: 277954: 看过
    # user5: 296076: 看过
    # user5: 236020: 看过
    # user5: 278658: 看过
    # user5: 88868: 搁置了
    # user5: 136802: 玩过
    # user5: 283762: 玩过
    # user5: 293554: 抛弃了
    # user5: 276: 搁置了
    # user5: 233926: 搁置了
    # user5: 531: 看过
    # user5: 3774: 看过
    # user6: 361280: 想看
    # user7: 305045: 玩过
    # user7: 309670: 看过
    # user8: 299434: 看过
    # user9: 247182: 想看
    # user9: 314638: 想看
    # user10: 59583: 看过
    # user11: 379853: 在看

    # t0 there will be 24 uniq sub, but there will be 25 total item in user_sub_action
    # bc 361280 is marked by 2 different user, but for us to get marking and comment of each user
    # we still need to go to different collect/wish etc url to get those data
    # t1 there are only 3 events, and this time user_sub_action is also 3 items
    def test_user_sub_action(self):
        pass