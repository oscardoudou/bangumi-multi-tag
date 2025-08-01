from testing.testcases import TestCase
from django.test import Client
from django.urls import reverse
from unittest.mock import patch
from datetime import timedelta
from oauth.models import UserOauthToken
from django.utils import timezone

class OauthApiTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user_id = 12345
        self.access_token = "test_access_token"
        self.refresh_token = "test_refresh_token"

        self.token = UserOauthToken.objects.create(
            user_id=self.user_id,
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

    def test_oauth_callback_success(self):
        with patch('oauth.services.OAuthTokenService.exchange_code_for_token') as mock_exchange:
            mock_exchange.return_value = self.token

            response = self.client.get(reverse('oauth_callback'), {'code': 'test_code'})
            
            self.assertEqual(response.status_code, 200)
            mock_exchange.assert_called_once_with('test_code')
    
    def test_oauth_callback_service_exception(self):
        """Test OAuth callback when service raises an exception"""
        with patch('oauth.services.OAuthTokenService.exchange_code_for_token') as mock_exchange:
            mock_exchange.side_effect = Exception('Token exchange failed')
            
            response = self.client.get(reverse('oauth_callback'), {'code': 'test_code'})
            
            self.assertEqual(response.status_code, 400)
            data = response.json()
            self.assertIn('error', data)
            self.assertEqual(data['error'], 'Token exchange failed')
