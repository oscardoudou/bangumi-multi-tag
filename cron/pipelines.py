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
        is_created = False
        logger.info("---------------create/update subject start---------------")
        try:
            subject = Subject.objects.get(id=item['subject_id'])
            new_subject = self.update_subject(subject, item)
        except Subject.DoesNotExist:
            new_subject = self.create_subject(item)
            is_created = True
        self.update_tag(item, new_subject, is_created)
        return item

    def create_subject(self, item):
        subject_id = item['subject_id']
        cat = item['subject_type_id']
        name = item['name']
        name_cn = item['name_cn']
        release_date = None if not item['date'] else item['date']
        img_url = item['img_url']
        ranking = None if not item['ranking'] else item['ranking']
        votes = item['votes']
        total = 0
        for k, v in item['rating'].items():
            total += k * v
        avg_rating = None if item['votes'] == 0 else total / item['votes']
        new_subject = Subject.objects.create(id=subject_id,
                                             cat=cat,
                                             name=name,
                                             name_cn=name_cn,
                                             release_date=release_date,
                                             rating=avg_rating,
                                             ranking=ranking,
                                             votes=votes,
                                             img_url=img_url,)
        logger.info("---------------create subject end---------------")
        return new_subject

    def update_subject(self, subject, item):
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
        logger.info('---------------update subject start---------------')
        return subject

    def update_tag(self, item, subject, is_created):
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
        upsert_markings_tag_ids = [tag_name_id_lut[name] for name in upsert_markings_tag_names]
        update_markings_tag_ids = []
        if not is_created:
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



