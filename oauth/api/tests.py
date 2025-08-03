from testing.testcases import TestCase
from django.test import Client
from django.urls import reverse
from unittest.mock import patch
from datetime import timedelta
from oauth.models import UserOauthToken, User
from django.utils import timezone
from django.contrib.sessions.models import Session as DjangoSession

class OauthApiTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.bgm_user_id = 12345
        self.access_token = "test_access_token"
        self.refresh_token = "test_refresh_token"

        self.token = UserOauthToken.objects.create(
            bgm_user_id=self.bgm_user_id,
            access_token=self.access_token,
            refresh_token=self.refresh_token,
            expires_at=timezone.now() + timedelta(hours=1)
        )

    def test_oauth_callback_no_code(self):
        """Test OAuth callback without authorization code"""
        response = self.client.get(reverse('oauth_callback'))
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn('error', data)
        self.assertEqual(data['error'], 'No code provided')

    def test_oauth_callback_empty_code(self):
        """Test OAuth callback with empty code parameter"""
        response = self.client.get(reverse('oauth_callback'), {
            'code': ''
        })
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn('error', data)
        self.assertEqual(data['error'], 'No code provided')

    @patch('oauth.services.OAuthTokenService.exchange_code_for_token')
    def test_oauth_callback_success(self, mock_exchange):
        mock_exchange.return_value = self.token
        user_count_before = User.objects.count()
        session_count_before = DjangoSession.objects.count()
        
        response = self.client.get(reverse('oauth_callback'), {'code': 'test_code'})
        # verify the response is 200
        self.assertEqual(response.status_code, 200)
        # verify the mock_exchange is called once with the test_code
        mock_exchange.assert_called_once_with('test_code')
        # verify the sessionid is in the response cookies
        self.assertIn('sessionid', response.cookies)

        # verify the user and session are created
        user_count_after = User.objects.count()
        session_count_after = DjangoSession.objects.count()
        self.assertEqual(user_count_after, user_count_before + 1)
        self.assertEqual(session_count_after, session_count_before + 1)

        # get the last created user and session and inspect their values
        user = User.objects.order_by('-id').first()
        session = DjangoSession.objects.get(session_key=response.cookies['sessionid'].value)
        
        self.assertIsNotNone(user)
        self.assertEqual(user.username, str(self.bgm_user_id))
        self.assertEqual(session.get_decoded()['_auth_user_id'], str(user.id))

        # verify the user_oauth_token is linked to the User with user_id
        user_oauth_token = UserOauthToken.objects.get(bgm_user_id=self.bgm_user_id)
        self.assertEqual(user_oauth_token.user_id, user.id)
    
    @patch('oauth.services.OAuthTokenService.exchange_code_for_token')
    def test_oauth_callback_service_exception(self, mock_exchange):
        """Test OAuth callback when service raises an exception"""
        mock_exchange.side_effect = Exception('Token exchange failed')
        
        response = self.client.get(reverse('oauth_callback'), {'code': 'test_code'})
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn('error', data)
        self.assertEqual(data['error'], 'Token exchange failed')
