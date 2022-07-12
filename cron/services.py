import requests
import logging
from bangumi_scraper.settings import HEADERS
from bgm.settings import NSFW_TOKEN

logger = logging.getLogger(__name__)

class CronService(object):
    @classmethod
    def is_subject_nsfw(cls, sub):
        api_url = 'https://api.bgm.tv/v0/subjects/{}'.format(sub)
        headers = HEADERS
        headers['Authorization'] = 'Bearer {}'.format(NSFW_TOKEN)
        response = requests.get(api_url, headers=headers)
        logger.info('Cron service api response: {}'.format(response.json()['nsfw']))
        return response.json()['nsfw']
