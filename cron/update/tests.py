from django.conf import settings
from bangumi_scraper.items import SubjectTagRecord
from cron.update.pipelines import BangumiUpdateScraperPipeline
from cron.update.spider import Spider
from subjects.api.serializers import MarkingSerializer
from subjects.models import Marking, Subject
from tags.models import Tag
from testing.testcases import TestCase


class PipelineTest(TestCase):
    def setUp(self):
        settings.DEBUG = True
        self.subjects = [
            self.create_subject(cat=1, name='subject{}'.format(i))
            for i in range(4)
        ]
        self.tags = [
            self.create_tag(cat=1, name='tag{}'.format(i))
            for i in range(4)
        ]

        for i in range(len(self.subjects)):
            for j in range(0, 1 + i):
                self.create_marking(subject=self.subjects[i],
                                    tag=self.tags[j],
                                    count=(i + 1) * (i - j + 1))
            self.subjects[i].votes = 1 + i
            self.subjects[i].save()
        # book0: tag0(1)                            votes:1
        # book1: tag0(4)  tag1(2)                   votes:2
        # book2: tag0(9)  tag1(6)  tag2(3)          votes:3
        # book3: tag0(16) tag1(12) tag2(8) tag3(4)  votes:4
        # create tag4 tag5 that also exists, but used by book3
        self.unmarked_tags = [
            self.create_tag(cat=1, name='tag{}'.format(i))
            for i in range(4, 6)
        ]
        for tag in self.unmarked_tags:
            self.create_marking(subject=self.subjects[0], tag=tag)

    def test_process_item_create(self):
        subCnt = Subject.objects.count()
        maxSubId = Subject.objects.last().id
        tagCnt = Tag.objects.count()
        maxTagId = Tag.objects.last().id
        item = SubjectTagRecord(subject_id=maxSubId+1,
                                subject_type_id=1,
                                name='new subject',
                                name_cn='新条目',
                                img_url='https://new.subject',
                                date='2049-10-01',
                                tag={'tag3': 3, 'tag2': 2, 'tag{}'.format(maxTagId+1): maxTagId+1, 'tag{}'.format(maxTagId+2): maxTagId+2},
                                rating={10: 1, 9: 1, 8: 1, 7: 1, 6: 1, 5: 1, 4: 1, 3: 1, 2: 1, 1: 1},
                                votes=maxTagId+2,
                                ranking=maxTagId,
                                nsfw=False)
        spider = Spider()
        pipeline = BangumiUpdateScraperPipeline()
        pipeline.open_spider(spider)
        pipeline.process_item(item, spider)
        pipeline.close_spider(spider)
        self.assertEqual(subCnt+1, Subject.objects.count())
        self.assertEqual(tagCnt+2, Tag.objects.count())
        self.assertEqual(4, Marking.objects.filter(subject_id=maxSubId+1).count())
        subject = Subject.objects.get(id=maxSubId+1)
        self.assertEqual('new subject', subject.name)

    def test_process_item_update(self):
        spider = Spider()
        # pipeline action(process_item) would be run manually by this instance
        pipeline = BangumiUpdateScraperPipeline()

        # pick the subject with most tags and overwrite some data for test
        subject, votes_before = self._preprocess()

        item = self._get_update_page_data(subject)

        state = self._get_state_before_process_item(subject)

        # mimic item is passed to pipeline
        pipeline.open_spider(spider)
        pipeline.process_item(item, spider)
        pipeline.close_spider(spider)

        self._verify_state_after_process_item(subject, votes_before, state)

    # pick the subject with most tags and overwrite some data for test
    def _preprocess(self):
        subject = self.subjects[len(self.subjects) - 1]
        avg_rating_before = 5
        votes_before = 9
        subject.votes = votes_before
        subject.rating = avg_rating_before
        subject.save()
        return subject, votes_before

    # mimic some update on tag data
    def _get_update_page_data(self, subject):
        tags = self._generate_latest_tags(subject)
        # create subjectTagRecord item to mimic parse
        # dummy rating avoid none crash in update_subject
        new_rating = {10: 1, 9: 1, 8: 1, 7: 1, 6: 1, 5: 1, 4: 1, 3: 1, 2: 1,
                      1: 1}
        item = SubjectTagRecord(subject_id=subject.id,
                                subject_type_id=subject.cat,
                                name=subject.name,
                                name_cn=subject.name_cn,
                                img_url='https://img_url.after',
                                date=subject.release_date,
                                tag=tags,
                                rating=new_rating,
                                votes=(subject.votes + 1),
                                ranking=subject.ranking,
                                nsfw=False)
        return item

    # store the state before process_item
    def _get_state_before_process_item(self, subject):
        most_freq_tag_marking_cnt_before = Marking.objects.get(
            subject=self.subjects[len(self.subjects) - 1],
            tag=self.tags[0]
        ).count
        total_markings_cnt_before = Marking.objects.filter(
            subject=subject.id).count()
        unmarked_tag_before = Tag.objects.filter(
            name__in=[t.name for t in self.unmarked_tags])
        tag_subject_count_for_unmarked_tag_before = {}
        for t in unmarked_tag_before:
            tag_subject_count_for_unmarked_tag_before[t.name] = t.count
        return (tag_subject_count_for_unmarked_tag_before,
                most_freq_tag_marking_cnt_before,
                total_markings_cnt_before)

    # verify the state after process_item
    def _verify_state_after_process_item(self, subject, votes_before, state):
        tag_subject_count_for_unmarked_tag_before = state[0]
        most_freq_tag_marking_cnt_before = state[1]
        total_markings_cnt_before = state[2]
        # verify the state after process_item
        most_freq_tag_marking_cnt_after = Marking.objects.get(
            subject=self.subjects[len(self.subjects) - 1],
            tag=self.tags[0]
        ).count
        total_markings_cnt_after = Marking.objects.filter(
            subject=subject.id).count()
        unmarked_tag_after = Tag.objects.filter(
            name__in=[t.name for t in self.unmarked_tags])
        for t in unmarked_tag_after:
            self.assertEqual(
                tag_subject_count_for_unmarked_tag_before[t.name] + 1, t.count)
        self.assertEqual(most_freq_tag_marking_cnt_before + 1,
                         most_freq_tag_marking_cnt_after)
        self.assertEqual(total_markings_cnt_before + 3,
                         total_markings_cnt_after)
        subject.refresh_from_db()
        self.assertEqual(votes_before + 1, subject.votes)
        self.assertEqual('https://img_url.after', subject.img_url)
        self.assertEqual(5.5, subject.rating)

    def _generate_latest_tags(self, subject):
        markings = Marking.objects.filter(subject=subject).select_related(
            'tag').order_by('count')
        existing_markings = MarkingSerializer(markings, many=True).data
        # most freq tag: tag0 now has 1 more person mark it
        existing_markings[len(self.tags) - 1]['count'] += 1
        tags = {}
        for marking in existing_markings:
            # existing_tags is ReturnList type, list of orderdict
            tags[marking['tag_name']] = marking['count']
        # new marking on existing tags
        tags['tag4'] = 1
        tags['tag5'] = 2
        # brand new tag6 with count 2 has been added
        tags['tag6'] = 2
        return tags