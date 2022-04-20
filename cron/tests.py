from django.conf import settings
from bangumi_scraper.items import SubjectTagRecord
from cron.pipelines import BangumiUpdateScraperPipeline
from cron.update import Spider
from subjects.api.serializers import MarkingSerializer
from subjects.models import Marking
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
        self.unmarked_tags = [
            self.create_tag(cat=1, name='tag{}'.format(i))
            for i in range(4, 6)
        ]

    def test_process_item(self):
        spider = Spider()
        # pipeline action(process_item) would be run manually by this instance
        pipeline = BangumiUpdateScraperPipeline()

        # pick the subject with most tags attached
        subject = self.subjects[len(self.subjects)-1]
        avg_rating_before = 5
        votes_before = 9
        subject.votes = votes_before
        subject.rating = avg_rating_before
        subject.save()
        # mimic some update on tag data
        tags = self._generate_latest_tags(subject)
        # create subjectTagRecord item to mimic parse
        # dummy rating avoid none crash in update_subject
        new_rating = {10: 1, 9: 1, 8: 1, 7: 1, 6: 1, 5: 1, 4: 1, 3: 1, 2: 1, 1: 1}
        item = SubjectTagRecord(subject_id=subject.id,
                               subject_type_id=subject.cat,
                               name=subject.name,
                               name_cn=subject.name_cn,
                               img_url='https://img_url.after',
                               date=subject.release_date,
                               tag=tags,
                               rating=new_rating,
                               votes=(subject.votes+1),
                               ranking=subject.ranking)

        # store the state before process_item
        most_freq_tag_marking_cnt_before = Marking.objects.get(
            subject=self.subjects[len(self.subjects)-1],
            tag=self.tags[0]
        ).count
        total_markings_cnt_before = Marking.objects.filter(subject=item['subject_id']).count()
        # mimic item is passed to pipeline
        pipeline.open_spider(spider)
        pipeline.process_item(item, spider)
        pipeline.close_spider(spider)
        # verify the state after process_item
        most_freq_tag_marking_cnt_after = Marking.objects.get(
            subject=self.subjects[len(self.subjects)-1],
            tag=self.tags[0]
        ).count
        total_markings_cnt_after = Marking.objects.filter(subject=item['subject_id']).count()

        self.assertEqual(most_freq_tag_marking_cnt_before + 1, most_freq_tag_marking_cnt_after)
        self.assertEqual(total_markings_cnt_before + 3, total_markings_cnt_after)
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