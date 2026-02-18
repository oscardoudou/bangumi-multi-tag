import json
import re
import scrapy
import logging
from oauth.services import OAuthTokenService
from cron.usercollection.items import UserSubjectCollection, UserProfile as UserProfileItem
from bangumi_scraper.settings import HEADERS
from scrapy.crawler import CrawlerRunner
from usercollections.services import UserProfileService

logger = logging.getLogger(__name__)

# Initialize Django for DB access
import os
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bgm.settings")
django.setup()
from django.utils.dateparse import parse_datetime
from django.utils import timezone
from usercollections.models import UserCollectionSubject

# users/ychz/collections?subject_type=4&type=3&limit=30&offset=0'
class UserCollectionSpider(scrapy.Spider):
    name = 'collection'
    handle_httpstatus_list = [404]
    url_template = 'https://api.bgm.tv/v0/users/{user}/collections?subject_type={subject_type}&type={status}&limit=30&offset=0'

    def __init__(self, user_id=None, subject_type=None, status=None):
        self.user_ids = [user_id]
        self.subject_type = subject_type
        self.status = status
        self.task_url_template = self.url_template.format(user='{user}',subject_type=self.subject_type, status=self.status)
        # Track collections per user for batch checking
        self.collections_by_user = {}  # {user_id: [collection_dict, ...]}
        self.pending_requests_by_user = {}  # {user_id: count} to track when all pages are done

    def start_requests(self):
        for user_id in self.user_ids:
            token = OAuthTokenService.get_valid_token(user_id)
            HEADERS['accept'] = 'application/json'
            HEADERS['Authorization'] = f'Bearer {token.access_token}'
            
            # Check if we have username cached in UserProfile
            user_identifier = UserProfileService.get_user_identifier(user_id)
            
            # Initialize tracking for this user
            self.collections_by_user[user_id] = []
            self.pending_requests_by_user[user_id] = 1  # Start with 1 pending request
            
            url = self.task_url_template.format(user=user_identifier)
            yield scrapy.Request(url=url, headers=HEADERS, callback=self.parse,
                                 meta={'user_id': user_id, 'user_identifier': user_identifier})

    def parse(self, response, **kwargs):
        # from scrapy.shell import inspect_response
        logger.debug('user_id: {}'.format(response.meta['user_id']))
        logger.debug("headers: {}".format(response.request.headers))
        logger.debug("request url: {}".format(response.request.url))
        logger.debug("response url: {}".format(response.url))
        headers = response.request.headers
        # inspect_response(response, self)
        user_id = response.meta['user_id']
        
        # Handle redirect for user ID resolution
        if response.meta.get('is_redirect'):
            user_name = response.url.rsplit('/', 1)[-1]
            user_identifier = user_name  # Extract username from redirect URL
            
            # Extract avatar URL from response HTML
            avatar_url = None
            avatar_selector = response.css('span.avatarNeue::attr(style)')
            if avatar_selector:
                style_attr = avatar_selector.get()
                # Extract URL from style="background-image:url('//lain.bgm.tv/...')"
                url_match = re.search(r"url\('([^']+)'\)", style_attr)
                if url_match:
                    # Remove leading // and return as plain URL
                    avatar_url = url_match.group(1).lstrip('/')
            
            yield UserProfileItem(user_id=user_id, user_name=user_name, avatar_url=avatar_url)
            # Continue with API request using resolved username
            yield scrapy.Request(url=self.task_url_template.format(user=user_identifier), headers=headers, callback=self.parse,
                                 meta={'user_id': user_id, 'user_identifier': user_identifier})
            return
            
        # Handle non-200 responses - redirect to user profile page to resolve username
        if response.status != 200:
            yield scrapy.Request(url='https://bgm.tv/user/{}'.format(user_id), headers=headers, callback=self.parse,
                                 meta={'user_id': user_id, 'is_redirect': True})
            return
        
        # Extract user_identifier from meta (always provided by start_requests or previous requests)
        user_identifier = response.meta['user_identifier']
        
        api_json = json.loads(response.text)
        offset = api_json['offset']
        total = api_json['total']
        
        # Collect all collections from this page
        for collection in api_json['data']:
            collection_dict = {
                'subject_id': collection['subject_id'],
                'updated_at': collection['updated_at'],
                'comment': collection['comment'],
                'rating': collection['rate'],
                'tags': ' '.join(collection['tags'])
            }
            self.collections_by_user[user_id].append(collection_dict)
        
        # Decrement pending count for this completed request
        self.pending_requests_by_user[user_id] -= 1
        
        # Check if there are more pages to fetch
        if offset + 30 < total:
            # Extract base URL without offset parameter
            base_url = response.url.rsplit('offset=')[0]
            new_offset = min(offset + 30, total)
            new_offset_url = base_url + 'offset={}'.format(new_offset)
            # Increment pending count for the new request we're about to make
            self.pending_requests_by_user[user_id] += 1
            yield scrapy.Request(url=new_offset_url, headers=headers, callback=self.parse,
                                 meta={'user_id': user_id, 'user_identifier': user_identifier})
            return  # Early return - pending != 0, so skip batch check below

        # All pages are done (no more pending requests), batch check and yield changed items
        if self.pending_requests_by_user[user_id] == 0:
            for item in self._batch_check_and_yield_collections(user_id):
                yield item
    
    def _batch_check_and_yield_collections(self, user_id):
        """
        Batch check which collections have changed by comparing API updated_at 
        with DB collect_date, then yield only changed items.
        This reduces DB calls from 3k to 1 + N*3 where N is the number of changed items.
        """
        collections = self.collections_by_user.get(user_id, [])
        # Edge case: API returned empty response (user has no collections for this status/type)
        # This is rare but can happen if user hasn't marked any subjects yet
        if not collections:
            logger.info(f"No collections to process for user {user_id}")
            return
        
        logger.info(f"Batch checking {len(collections)} collections for user {user_id}")
        
        # Extract all subject_ids for batch query
        subject_ids = [c['subject_id'] for c in collections]
        
        # Safety check: This should never happen since collections require subjects
        # (a collection entry can only exist if user marked/collected a subject)
        # But keeping it as a defensive check in case API returns malformed data
        if not subject_ids:
            logger.warning(f"No subject_ids found in collections for user {user_id} - this should not happen")
            return
        
        # Single batch DB query to get all existing collect_date values
        # This replaces N individual queries (one per collection) with one query
        existing_collections = UserCollectionSubject.objects.filter(
            user_id=user_id,
            subject_id__in=subject_ids
        ).values('subject_id', 'collect_date')
        
        # Build lookup dict for O(1) access: {subject_id: collect_date}
        existing_collections_dict = {
            ec['subject_id']: ec['collect_date'] 
            for ec in existing_collections
        }
        
        # Compare each collection's updated_at with DB collect_date
        # Only yield items that have changed (new or modified)
        changed_count = 0
        skipped_count = 0
        
        for collection in collections:
            subject_id = collection['subject_id']
            api_updated_at = parse_datetime(collection['updated_at']).astimezone(timezone.utc)
            db_collect_date = existing_collections_dict.get(subject_id)
            
            # Process if: new collection (not in DB) or collect_date changed
            if db_collect_date is None or db_collect_date != api_updated_at:
                changed_count += 1
                yield UserSubjectCollection(
                    subject_id=subject_id,
                    user_id=user_id,
                    status=self.status,
                    updated_at=collection['updated_at'],
                    rating=collection['rating'],
                    comment=collection['comment'],
                    tags=collection['tags']
                )
            else:
                skipped_count += 1
        
        logger.info(f"User {user_id}: Processed {changed_count} changed collections, skipped {skipped_count} unchanged collections")
        
        # Clean up tracking
        del self.collections_by_user[user_id]
        del self.pending_requests_by_user[user_id]


# Configure the runner with proper pipelines
runner = CrawlerRunner(settings={
    'ROBOTSTXT_OBEY': False,
    'LOG_FILE': 'collection.log',
    'LOG_LEVEL': 'INFO',
    'ITEM_PIPELINES': {
        'cron.usercollection.pipelines.UserCollectionPipeline': 300,
    },
})