from django.test import TestCase, Client
from django.urls import reverse
from unittest.mock import patch, MagicMock
from oauth.models import UserOauthToken
from django.utils import timezone
from datetime import timedelta
from oauth.services import OAuthTokenService


class OAuthServiceTestCase(TestCase):
    def setUp(self):
        self.bgm_user_id = 12345
        self.access_token = "test_access_token"
        self.refresh_token = "test_refresh_token"

    @patch('oauth.services.requests.post')
    def test_exchange_code_for_token_success(self, mock_post):
        """Test successful token exchange"""
        # Mock the API response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'bgm_user_id': self.bgm_user_id,
            'access_token': self.access_token,
            'refresh_token': self.refresh_token,
            'expires_in': 3600  # 1 hour
        }
        mock_post.return_value = mock_response
        
        # token_model_before = UserOauthToken.objects.filter(user_id=self.user_id).first()
        
        token = OAuthTokenService.exchange_code_for_token('test_code')

        # Verify token was created
        self.assertEqual(token.bgm_user_id, self.bgm_user_id)
        self.assertEqual(token.access_token, self.access_token)
        self.assertEqual(token.refresh_token, self.refresh_token)
        
        # Verify API call was made with correct parameters
        mock_post.assert_called_once()
        call_args = mock_post.call_args
        self.assertEqual(call_args[0][0], 'https://bgm.tv/oauth/access_token')
        
        # Check that the data contains the expected parameters
        data = call_args[1]['data']
        self.assertEqual(data['grant_type'], 'authorization_code')
        self.assertEqual(data['code'], 'test_code')

        # token_model_after = UserOauthToken.objects.filter(user_id=self.user_id).first()

        # # verify token model after has a later update_at if token model before is not None
        # if token_model_before:
        #     self.assertLess(token_model_after.update_at, token_model_before.update_at)
        # else:
        #     self.assertEqual(token_model_after.user_id, self.user_id)


    @patch('oauth.services.requests.post')
    def test_exchange_code_for_token_api_failure(self, mock_post):
        """Test token exchange when API returns error"""
        # Mock API failure
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.text = 'Invalid authorization code'
        mock_post.return_value = mock_response

        
        with self.assertRaises(Exception) as context:
            OAuthTokenService.exchange_code_for_token('invalid_code')
        
        self.assertIn('Token exchange failed', str(context.exception))

    def test_get_valid_token_exists(self):
        """Test getting valid token when it exists"""
        # Create a valid token
        token = UserOauthToken.objects.create(
            bgm_user_id=self.bgm_user_id,
            access_token=self.access_token,
            refresh_token=self.refresh_token,
            expires_at=timezone.now() + timedelta(hours=1)
        )
        
        result = OAuthTokenService.get_valid_token(self.bgm_user_id)
        
        self.assertEqual(result, token)

    def test_get_valid_token_not_exists(self):
        """Test getting token when it doesn't exist"""

        result = OAuthTokenService.get_valid_token(self.bgm_user_id)
        
        self.assertIsNone(result)

    @patch('oauth.services.requests.post')
    def test_refresh_token_success(self, mock_post):
        """Test successful token refresh"""
        # Mock the API response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'access_token': self.access_token,
            'refresh_token': self.refresh_token,
            'expires_in': 3600  # 1 hour
        }
        mock_post.return_value = mock_response

        token = UserOauthToken.objects.create(
            bgm_user_id=self.bgm_user_id,
            access_token=self.access_token,
            refresh_token=self.refresh_token,
            expires_at=timezone.now() - timedelta(hours=1)
        )
        old_expires_at = token.expires_at
        # timezone.now() + timedelta executed inside this call, so 2nd timezone.now() is later than first timezone.now()
        new_token = OAuthTokenService.refresh_token(token)

        self.assertEqual(new_token.access_token, self.access_token)
        self.assertEqual(new_token.refresh_token, self.refresh_token)
        self.assertEqual(new_token.bgm_user_id, self.bgm_user_id)
        
        self.assertGreater(new_token.expires_at, old_expires_at + timedelta(seconds=3600) + timedelta(seconds=mock_response.json.return_value['expires_in']))

class OAuthTokenModelTestCase(TestCase):
    def setUp(self):
        self.bgm_user_id = 12345
        self.access_token = "test_access_token"
        self.refresh_token = "test_refresh_token"

    def test_token_is_expired(self):
        """Test token expiration check"""
        # Create an expired token
        token = UserOauthToken.objects.create(
            bgm_user_id=self.bgm_user_id,
            access_token=self.access_token,
            refresh_token=self.refresh_token,
            expires_at=timezone.now() - timedelta(hours=1)
        )
        
        self.assertTrue(token.is_expired())

    def test_token_needs_refresh(self):
        """Test token refresh check"""
        # Create a token that expires in 3 minutes (needs refresh)
        token = UserOauthToken.objects.create(
            bgm_user_id=self.bgm_user_id,
            access_token=self.access_token,
            refresh_token=self.refresh_token,
            expires_at=timezone.now() + timedelta(minutes=3)
        )
        
        self.assertTrue(token.needs_refresh())

    def test_token_does_not_need_refresh(self):
        """Test token that doesn't need refresh"""
        # Create a token that expires in 10 minutes (doesn't need refresh)
        token = UserOauthToken.objects.create(
            bgm_user_id=self.bgm_user_id,
            access_token=self.access_token,
            refresh_token=self.refresh_token,
            expires_at=timezone.now() + timedelta(minutes=10)
        )
        
        self.assertFalse(token.needs_refresh())