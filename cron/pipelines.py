import os
import django
# need to reference django models
from bangumi_scraper.pipelines import BangumiScraperPipeline
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bgm.settings")
django.setup()
from subjects.models import Subject, Marking
from tags.models import Tag


class BangumiUpdateScraperPipeline(BangumiScraperPipeline):
    def process_item(self, item, spider):
        exporter = self._exporter_for_item(item)
        exporter.export_item(item)
        self.update_subject(item)
        self.update_tag(item)
        return item

    def update_subject(self, item):
        subject = Subject.objects.get(id=item['subject_id'])
        # subject.name = item['name']
        # subject.name_cn = item['name_cn']
        subject.date = None if not item['date'] else item['date']
        subject.img_url = item['img_url']
        subject.ranking = None if not item['ranking'] else item['ranking']
        subject.votes = item['votes']
        total = 0
        for k, v in item['rating'].items():
            total += k * v
        avg_rating = None if item['votes'] == 0 else total / item['votes']
        subject.rating = avg_rating
        subject.save()

    def update_tag(self, item):
        tags = item['tag']
        for name, marked_cnt in tags.items():
            tag, created = Tag.objects.get_or_create(name=name, cat=item['subject_type_id'])
            if created:
                tag.count += 1
            tag.save()
            marking, marking_created = Marking.objects.get_or_create(subject_id=item['subject_id'], tag=tag)
            marking.count = marked_cnt
            marking.save()

