import requests
import logging
from bangumi_scraper.settings import HEADERS
from oauth.services import OAuthTokenService

logger = logging.getLogger(__name__)

class CronService(object):
    @classmethod
    def is_subject_nsfw(cls, sub):
        api_url = 'https://api.bgm.tv/v0/subjects/{}'.format(sub)
        headers = HEADERS
                # Get valid token for user 706266 (your user)
        token = OAuthTokenService.get_valid_token(706266)
        if not token:
            logger.error("No valid token found for user 706266, cannot check NSFW status")
            return False
        headers['Authorization'] = 'Bearer {}'.format(token.access_token)
        response = requests.get(api_url, headers=headers)
        logger.info('Cron service api response: {}'.format(response.json()))
        logger.info('Cron service api response: {}'.format(response.json()['nsfw']))
        return response.json()['nsfw']

    @classmethod
    def get_access_token(cls, authorization_code):
        api_url = 'https://bgm.tv/oauth/access_token'
        data = {"grant_type": "authorization_code",
                "client_id": "bgm15205ecc1c26e8e09",
                "client_secret": "f3bcac286f0d843d6f7451f935af313d",
                "redirect_uri": "https://oscardoudou.github.io/",
                "code": authorization_code}
        headers = HEADERS 
        response = requests.post(api_url, data=data, headers=headers)
        response.raise_for_status()
        logger.info('get access token: {}'.format(response.json()))
        return response.json()
