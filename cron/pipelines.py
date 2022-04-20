import logging
import os
import django
# need to reference django models

from bangumi_scraper.pipelines import BangumiScraperPipeline
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bgm.settings")
django.setup()
from subjects.models import Subject, Marking
from tags.models import Tag

logger = logging.getLogger(__name__)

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
        cat = item['subject_type_id']
        subject_id = item['subject_id']
        tag_name_id_lut = {}
        tag_id_name_lut = {}
        logger.info('---------------update start---------------')

        # get existing tag id name mapping for later bulk update
        existing_tags = Tag.objects.filter(name__in=tags.keys(), cat=cat).values('id', 'name')
        for tag in existing_tags:
            tag_name_id_lut[tag['name']] = tag['id']
            tag_id_name_lut[tag['id']] = tag['name']
        logger.info("tag_name_id_lut: {}".format(tag_name_id_lut))
        create_keys = tags.keys() ^ tag_name_id_lut.keys()
        logger.info("create_keys: {}".format(create_keys))
        update_keys = tags.keys() & tag_name_id_lut.keys()
        logger.info("update_keys: {}".format(update_keys))

        # bulk create new tags
        new_tags = Tag.objects.bulk_create([
            Tag(name=name, cat=cat)
            for name in create_keys
        ])
        logger.info("new_tags: {}".format(new_tags))
        # bulk create brand new markings from newly created tag
        brand_new_markings = [
            Marking(subject_id=subject_id, tag_id=tag.id, count=tags[tag.name])
            for tag in new_tags
        ]
        Marking.objects.bulk_create(brand_new_markings)

        # bulk update existing markings
        # update_tag_ids != tag_name_id_lut.values(), as not every existing tag
        # would be updated(eg, legacy tag that not present on page bc low count)
        # bulk_update w/o filter first requires primary key set(marking_id)
        update_tag_ids = [tag_name_id_lut[name] for name in update_keys]
        existing_markings = Marking.objects.filter(subject_id=subject_id, tag_id__in=update_tag_ids)
        actual_update_tag_ids = []
        for marking in existing_markings:
            marking.count = tags[tag_id_name_lut[marking.tag_id]]
            actual_update_tag_ids.append(marking.tag_id)
        Marking.objects.bulk_update(existing_markings, ['count'])
        
        # bulk create new marking from existing tags
        new_tag_ids = (set(actual_update_tag_ids) ^ set(update_tag_ids))
        Marking.objects.bulk_create([
            Marking(subject_id=subject_id, tag_id=tag_id, count=tags[tag_id_name_lut[tag_id]])
            for tag_id in new_tag_ids
        ])

        logger.info('---------------update end---------------')



