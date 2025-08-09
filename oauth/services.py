# oauth/services.py
import requests
import logging
from django.utils import timezone
from datetime import timedelta
from oauth.models import UserOauthToken
from bangumi_scraper.settings import HEADERS
from bgm.settings import BANGUMI_OAUTH_CONFIG

logger = logging.getLogger(__name__)

class OAuthTokenService:
    @staticmethod
    def exchange_code_for_token(code):
        """Exchange authorization code for tokens"""
        data = {
            'grant_type': 'authorization_code',
            'client_id': BANGUMI_OAUTH_CONFIG['client_id'],
            'client_secret': BANGUMI_OAUTH_CONFIG['client_secret'],
            'code': code,
            'redirect_uri': BANGUMI_OAUTH_CONFIG['redirect_uri'],
        }
        
        headers = HEADERS
        
        resp = requests.post('https://bgm.tv/oauth/access_token', data=data, headers=headers)
        logger.info(f"DEBUG: Token exchange response: {resp.text}")
        if resp.status_code != 200:
            raise Exception(f'Token exchange failed: {resp.text}')
        
        token_data = resp.json()
        
        # Save or update token
        token, created = UserOauthToken.objects.update_or_create(
            bgm_user_id=token_data['user_id'],
            defaults={
                'access_token': token_data['access_token'],
                'refresh_token': token_data['refresh_token'],
                'expires_at': timezone.now() + timedelta(seconds=token_data['expires_in']),
            }
        )
        
        return token

    @staticmethod
    def refresh_token(token):
        """Refresh access token using refresh token"""
        data = {
            'grant_type': 'refresh_token',
            'client_id': BANGUMI_OAUTH_CONFIG['client_id'],
            'client_secret': BANGUMI_OAUTH_CONFIG['client_secret'],
            'refresh_token': token.refresh_token,
            'redirect_uri': BANGUMI_OAUTH_CONFIG['redirect_uri'],  # Same as original
        }
        
        headers = HEADERS
        
        resp = requests.post('https://bgm.tv/oauth/access_token', data=data, headers=headers)
        if resp.status_code != 200:
            raise Exception(f'Token refresh failed: {resp.text}')
        
        token_data = resp.json()
        
        # Update token
        token.access_token = token_data['access_token']
        token.refresh_token = token_data.get('refresh_token', token.refresh_token)  # New refresh token if provided
        token.expires_at = timezone.now() + timedelta(seconds=token_data['expires_in'])
        token.save()
        
        return token

    @staticmethod
    def get_valid_token(bgm_user_id):
        """Get a valid token for user, refreshing if necessary"""
        try:
            token = UserOauthToken.objects.get(bgm_user_id=bgm_user_id)
            
            if token.needs_refresh():
                token = OAuthTokenService.refresh_token(token)
            
            return token
        except UserOauthToken.DoesNotExist:
            return None