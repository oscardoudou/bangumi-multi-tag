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

    def start_requests(self):
        for user_id in self.user_ids:
            token = OAuthTokenService.get_valid_token(user_id)
            HEADERS['accept'] = 'application/json'
            HEADERS['Authorization'] = f'Bearer {token.access_token}'
            
            # Check if we have username cached in UserProfile
            user_identifier = UserProfileService.get_user_identifier(user_id)
            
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
            yield scrapy.Request(url=self.task_url_template.format(user=user_identifier), headers=headers, callback=self.parse,
                                 meta={'user_id': user_id, 'user_identifier': user_identifier})
            return
            
        # Handle non-200 responses
        if response.status != 200:
            yield scrapy.Request(url='https://bgm.tv/user/{}'.format(user_id), headers=headers, callback=self.parse,
                                 meta={'user_id': user_id, 'is_redirect': True})
            return
        
        # Extract user_identifier from meta (always provided by start_requests or previous requests)
        user_identifier = response.meta['user_identifier']
        
        api_json = json.loads(response.text)
        offset = api_json['offset']
        total = api_json['total']
        if offset + 30 < total:
            # Extract base URL without offset parameter
            base_url = response.url.rsplit('offset=')[0]
            new_offset = min(offset + 30, total)
            new_offset_url = base_url + 'offset={}'.format(new_offset)
            yield scrapy.Request(url=new_offset_url, headers=headers, callback=self.parse,
                                 meta={'user_id': user_id, 'user_identifier': user_identifier})

        for collection in api_json['data']:
            collection_subject_id = collection['subject_id']
            collection_updated_at = collection['updated_at']
            collection_comment = collection['comment']
            collection_rating = collection['rate']
            collection_tags = ' '.join(collection['tags'])
            # this data type we write only once, timeline data would have
            # every entry while collection would only have the latest record
            # of given subject_id and user_id
            yield UserSubjectCollection(subject_id=collection_subject_id,
                                        user_id=user_id,
                                        status=self.status,
                                        updated_at=collection_updated_at,
                                        rating=collection_rating,
                                        comment=collection_comment,
                                        tags=collection_tags)



# Configure the runner with proper pipelines
runner = CrawlerRunner(settings={
    'ROBOTSTXT_OBEY': False,
    'LOG_FILE': 'collection.log',
    'LOG_LEVEL': 'INFO',
    'ITEM_PIPELINES': {
        'cron.usercollection.pipelines.UserCollectionPipeline': 300,
    },
})