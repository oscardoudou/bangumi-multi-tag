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
        logger.info('---------------update start---------------')
        # get existing tag id name mapping for later bulk update
        existing_tags = Tag.objects.filter(name__in=tags.keys(),
                                                 cat=item['subject_type_id']).values('id', 'name')
        tag_name_id_lut = {}
        tag_id_name_lut = {}
        for existing_tag in existing_tags:
            tag_name_id_lut[existing_tag['name']] = existing_tag['id']
            tag_id_name_lut[existing_tag['id']] = existing_tag['name']

        create_keys = tags.keys() ^ tag_name_id_lut.keys()
        update_keys = tags.keys() & tag_name_id_lut.keys()

        # update_tag_ids != tag_name_id_lut.values(), as not every existing tag
        # would be updated(eg, legacy tag that not present on page bc low count)
        update_tag_ids = [tag_name_id_lut[name] for name in update_keys]
        # bulk create new tags
        create_tags = [Tag(name=create_key, cat=item['subject_type_id'])
                       for create_key in create_keys]
        new_tags = Tag.objects.bulk_create(create_tags)

        # bulk update existing markings
        # retrieve record order not respect __in list?
        # existing_markings = Marking.objects.filter(subject_id=item['subject_id'], tag_id__in=tag_name_id_lut.values())
        existing_markings = Marking.objects.filter(
            subject_id=item['subject_id'], tag_id__in=update_tag_ids)
        for existing_marking in existing_markings:
            existing_marking.count = tags[tag_id_name_lut[existing_marking.tag_id]]
        Marking.objects.bulk_update(existing_markings, ['count'])
        # bulk create new marking without filter ?
        # Marking.objects.bulk_update([Marking(subject_id=item['subject_type_id'],
        #                                      tag_id=tag_name_id_lut[tag_name],
        #                                      count=tags[tag_name])
        #                             for tag_name in update_keys], ['count'])

        # bulk create new markings
        # loop through create_keys again would lack id of the new created tag
        new_markings = [Marking(subject_id=item['subject_id'],
                                tag_id=tag.id,
                                count=tags[tag.name])
                        for tag in new_tags]
        Marking.objects.bulk_create(new_markings)
        logger.info('---------------update end---------------')



