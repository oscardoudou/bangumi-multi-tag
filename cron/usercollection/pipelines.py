import csv
import logging
import os
import datetime
from time import sleep

import django
from django.db.models import F
from django.utils.dateparse import parse_datetime
from django.utils import timezone

from bangumi_scraper.settings import FIELDS_TO_EXPORT
from bangumi_scraper.pipelines import BangumiScraperPipeline
from scrapy.exporters import CsvItemExporter

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bgm.settings")
django.setup()
from subjects.models import Subject
from usercollections.models import UserCollectionSubject, UserCollectionMarking, UserProfile
from tags.models import Tag

logger = logging.getLogger(__name__)

class UserCollectionPipeline(BangumiScraperPipeline):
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
        
        if item.__class__.__name__ == 'UserProfile':
            self.process_user_profile(item)
        
        if item.__class__.__name__ == 'UserSubjectCollection':
            try:
                self.process_user_collection(item)
            except Subject.DoesNotExist:
                logger.warning(f"Subject {item['subject_id']} does not exist, triggering update_task")
                
                # Determine if subject is NSFW
                from cron.services import CronService
                nsfw = CronService.is_subject_nsfw(item['subject_id'])
                
                # Trigger update_task to create the subject asynchronously
                from cron.tasks import update_task, process_user_collection_task
                try:
                    update_task.apply_async(args=[item['subject_id'], nsfw])
                    logger.info(f"Successfully created subject {item['subject_id']} via update_task") 
                    # Now process the collection item
                    # self.process_user_collection(item)
                    item_dict = dict(item)
                    process_user_collection_task.apply_async(args=[item_dict], countdown=10)
                    logger.info(f"Queued update_task and process_user_collection_task for subject {item['subject_id']}")
                except Exception as e:
                    logger.error(f"Failed to create subject {item['subject_id']}: {str(e)}")
                    return item
        
        return item
    
    def process_user_collection(self, item):
        # Subject existence is now checked in process_item, so we can assume it exists
        subject = Subject.objects.get(id=item['subject_id'])
        
        # Create/update UserCollectionSubject
        collect_date_utc = parse_datetime(item['updated_at']).astimezone(timezone.utc)   # convert to timezone-aware datetime in +08:00 then to UTC
        user_collection, created = UserCollectionSubject.objects.update_or_create(
        user_id=item['user_id'],
        subject_id=item['subject_id'],
        defaults={
            'status': item['status'],
            'comment': item['comment'],
            'user_rating': item['rating'],
            'collect_date': collect_date_utc,
            # updated_at will be handled automatically by Django
        }
        )
        
        if item['tags']:
            self.update_user_tags(item, user_collection, created)
        
        return item
    
    def update_user_tags(self, item, user_collection, created):
        user_id = item['user_id']
        subject_id = item['subject_id']
        tags = item['tags'].split()
        tags_dict = {tag: 1 for tag in tags}  # User tags always have count=1
        cat = 2  # Anime category
        
        tag_name_id_lut = {}
        tag_id_name_lut = {}
        logger.info('---------------update user collection marking start---------------')
        
        # get existing tag id name mapping for later bulk update
        existing_tags = Tag.objects.filter(name__in=tags_dict.keys(), cat=cat).values('id', 'name')
        for tag in existing_tags:
            tag_name_id_lut[tag['name']] = tag['id']
            tag_id_name_lut[tag['id']] = tag['name']
        
        # existing tags are tags that are already in the database, so when its derived tag_named_id_lut 
        # xor(^) with item tags, it will only return new tags
        insert_tags_names = tags_dict.keys() ^ tag_name_id_lut.keys()
        upsert_markings_tag_names = tags_dict.keys() & tag_name_id_lut.keys()
        
        # bulk create new tags
        new_tags = Tag.objects.bulk_create([
            Tag(name=name, cat=cat)
            for name in insert_tags_names
        ])
        
        # prepare(bulk create) brand-new markings from newly created tag
        marking_for_new_tags = [
            UserCollectionMarking(user_id=user_id, subject_id=subject_id, tag_id=tag.id)
            for tag in new_tags
        ]
        
        # bulk update existing markings
        # upsert_markings as in: some tag are already there marking the subject, we just update the count on the marking
        # but some tag even though already there, don't even have the marking for this subject, thus marking need to be inserted
        upsert_markings_tag_ids = [tag_name_id_lut[name] for name in upsert_markings_tag_names]
        update_markings_tag_ids = []
        delete_markings_tag_ids = []
        
        if not created:
            existing_markings = UserCollectionMarking.objects.filter(user_id=user_id, subject_id=subject_id)
            for marking in existing_markings:
                # No need to update count since user only marks once, but we track which ones were found
                if marking.tag_id in upsert_markings_tag_ids:
                    # No bulk_update needed since we don't change anything
                    update_markings_tag_ids.append(marking.tag_id)
                else:
                    delete_markings_tag_ids.append(marking.tag_id)
            
        
        # bulk create markings for both new tags and existing tags
        insert_markings_tag_ids = (set(update_markings_tag_ids) ^ set(upsert_markings_tag_ids))
        marking_for_existing_tags = [
            UserCollectionMarking(user_id=user_id, subject_id=subject_id, tag_id=tag_id)
            for tag_id in insert_markings_tag_ids
        ]
        UserCollectionMarking.objects.bulk_create(marking_for_existing_tags + marking_for_new_tags)
        
        if delete_markings_tag_ids:
            UserCollectionMarking.objects.filter(
                user_id=user_id, 
                subject_id=subject_id, 
                tag_id__in=delete_markings_tag_ids
            ).delete()
        
        logger.info('---------------update user collection marking end---------------')
    
    def process_user_profile(self, item):
        """Update UserProfile model with username when UserProfile item is processed during redirect"""
        user_id = item['user_id']
        user_name = item['user_name']
        avatar_url = item['avatar_url']
        
        try:
            profile = UserProfile.objects.get(bgm_user_id=user_id)
            profile.bgm_username = user_name
            profile.avatar_url = avatar_url
            profile.save()
            logger.info(f"Updated username to {user_name} for user_id {user_id}")
        except UserProfile.DoesNotExist:
            # Legacy user handling: create profile directly
            UserProfile.objects.create(
                bgm_user_id=user_id,
                bgm_username=user_name,
                avatar_url=avatar_url
            )
            logger.info(f"Created profile with username {user_name} for legacy user_id {user_id}")
        
        return item
    
