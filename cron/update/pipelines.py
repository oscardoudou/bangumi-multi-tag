import csv
import logging
import os
import datetime

import django
# need to reference django models
from django.db.models import F

from bangumi_scraper.settings import FIELDS_TO_EXPORT
from bangumi_scraper.pipelines import BangumiScraperPipeline
from scrapy.exporters import CsvItemExporter

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bgm.settings")
django.setup()
from subjects.models import Subject, Marking
from tags.models import Tag

logger = logging.getLogger(__name__)

class BangumiUpdateScraperPipeline(BangumiScraperPipeline):
    def _exporter_for_item(self, item):
        if item.__class__.__name__ not in self.item_to_exporter:
            csv_file = open('{}_{}.csv'.format(item.__class__.__name__, datetime.datetime.utcnow().strftime("%Y-%m-%d")), 'ab')
            # quotechar default to " delimiter default to , QUOTE_NONNUMERIC means
            # integer field no quoting, other than that same as QUOTE_ALL
            exporter = CsvItemExporter(csv_file, include_headers_line=False, quoting=csv.QUOTE_NONNUMERIC)
            exporter.fields_to_export = FIELDS_TO_EXPORT[item.__class__.__name__]
            exporter.start_exporting()
            self.item_to_exporter[item.__class__.__name__] = (exporter, csv_file)
        return self.item_to_exporter[item.__class__.__name__][0]

    def process_item(self, item, spider):
        exporter = self._exporter_for_item(item)
        exporter.export_item(item)
        subject_data = self.get_subject_data(item)
        instance, created = Subject.objects.update_or_create(defaults=subject_data, id=item['subject_id'], cat=item['subject_type_id'])
        self.update_tag(item, instance, created)
        return item

    def get_subject_data(self, item):
        total = 0
        for k, v in item['rating'].items():
            total += k * v
        avg_rating = None if item['votes'] == 0 else total / item['votes']
        return {
            'name': item['name'],
            'name_cn': item['name_cn'],
            'release_date': None if not item['date'] else item['date'],
            'img_url': item['img_url'],
            'rating': avg_rating,
            'ranking': None if not item['ranking'] else item['ranking'],
            'votes': item['votes'],
            'nsfw': item['nsfw'],
        }

    def update_tag(self, item, subject, created):
        tags = item['tag']
        cat = item['subject_type_id']
        subject_id = subject.id
        tag_name_id_lut = {}
        tag_id_name_lut = {}
        logger.info('---------------update tag & marking start---------------')

        # get existing tag id name mapping for later bulk update
        existing_tags = Tag.objects.filter(name__in=tags.keys(), cat=cat).values('id', 'name')
        for tag in existing_tags:
            tag_name_id_lut[tag['name']] = tag['id']
            tag_id_name_lut[tag['id']] = tag['name']

        # existing tags are tags that are already in the database, so when its derived tag_named_id_lut 
        # xor(^) with current being processed item tags, it will only return new tags
        # probably should rename tag_name_id_lut and tag_id_name_lut with existing_tags_name_id_lut and existing_tags_id_name_lut
        insert_tags_names = tags.keys() ^ tag_name_id_lut.keys()
        upsert_markings_tag_names = tags.keys() & tag_name_id_lut.keys()

        # bulk create new tags
        new_tags = Tag.objects.bulk_create([
            Tag(name=name, cat=cat)
            for name in insert_tags_names
        ])

        # prepare(bulk create) brand-new markings from newly created tag
        marking_for_new_tags = [
            Marking(subject_id=subject_id, tag_id=tag.id, count=tags[tag.name])
            for tag in new_tags
        ]

        # bulk update existing markings
        # upsert_markings as in: some tag are already there marking the subject, we just update the count on the marking
        # but some tag even though already there, don't even have the marking for this subject, thus marking need to be inserted
        upsert_markings_tag_ids = [tag_name_id_lut[name] for name in upsert_markings_tag_names]
        update_markings_tag_ids = []
        if not created:
            update_markings = Marking.objects.filter(subject_id=subject_id, tag_id__in=upsert_markings_tag_ids)
            for marking in update_markings:
                marking.count = tags[tag_id_name_lut[marking.tag_id]]
                update_markings_tag_ids.append(marking.tag_id)
            Marking.objects.bulk_update(update_markings, ['count'])

        # bulk create markings for both new tags and existing tags
        insert_markings_tag_ids = (set(update_markings_tag_ids) ^ set(upsert_markings_tag_ids))
        marking_for_existing_tags = [
            Marking(subject_id=subject_id, tag_id=tag_id, count=tags[tag_id_name_lut[tag_id]])
            for tag_id in insert_markings_tag_ids
        ]
        Marking.objects.bulk_create(marking_for_existing_tags + marking_for_new_tags)

        # bulk update existing tags subject count
        Tag.objects.filter(pk__in=insert_markings_tag_ids).update(count=F('count')+1)
        logger.info('---------------update tag & marking end---------------')



