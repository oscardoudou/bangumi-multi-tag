from testing.testcases import TestCase
from django.test import Client
from django.urls import reverse
from unittest.mock import patch
from datetime import timedelta
from oauth.models import UserOauthToken, User
from usercollections.models import UserProfile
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
        userprofile_count_before = UserProfile.objects.count()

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
        userprofile_count_after = UserProfile.objects.count()

        self.assertEqual(user_count_after, user_count_before + 1)
        self.assertEqual(session_count_after, session_count_before + 1)
        self.assertEqual(userprofile_count_after, userprofile_count_before + 1)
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


    '''
    After user authorize(go through oauth_callback), we create the session and log user in, 
    Test the behavior of request.user and is_authenticated in the subsequent request
    '''
    @patch('oauth.services.OAuthTokenService.exchange_code_for_token')
    def test_test_authentication(self, mock_exchange):
        # setup the exchange_code_for_token response
        mock_exchange.return_value = self.token

        # call the oauth_callback endpoint to create a session  
        self.client.get(reverse('oauth_callback'), {'code': 'test_code'})

        # call the test_authentication endpoint to mimic the user's subsequent request after authorize, 
        # so we could verify the session is authenticated
        response = self.client.get(reverse('test_authentication'))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['authenticated'])
        self.assertEqual(response.json()['username'], str(self.bgm_user_id))

    '''
    After user authorize(go through oauth_callback), we create the session and log user in, 
    Test the behavior token access in the subsequent request
    '''
    @patch('oauth.services.OAuthTokenService.exchange_code_for_token')
    def test_test_token_access(self, mock_exchange):
        mock_exchange.return_value = self.token

        # call the oauth_callback endpoint to create a session  
        self.client.get(reverse('oauth_callback'), {'code': 'test_code'})

        # call the test_authentication endpoint to mimic the user's subsequent request after authorize, 
        # so we could verify the session is authenticated and token is valid(not expired)
        response = self.client.get(reverse('test_token_access'))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['authenticated'])
        self.assertEqual(response.json()['user_id'], self.bgm_user_id)
        self.assertTrue(response.json()['has_valid_token'])


    '''
    After user authorize(go through oauth_callback), we create the session and log user in, 
    Test the behavior token refresh in the subsequent request
    '''
    @patch('oauth.services.OAuthTokenService.refresh_token')
    @patch('oauth.services.OAuthTokenService.exchange_code_for_token')
    def test_test_token_access_with_expired_token(self, mock_exchange, mock_refresh):
        mock_exchange.return_value = self.token
        
        # call the oauth_callback endpoint to create a session
        self.client.get(reverse('oauth_callback'), {'code': 'test_code'})

        # Create a fresh, valid token as the refresh response, but don't create it in db due to uniq bgm_user_id constraint
        # despite I provide the new_access_token and new_refresh_token as refresh_token
        # the actual token in db tie to this bgm_user_id is still having old value, "test_access_token"
        # bc the token corresonds this bgm_user_id is not actually updated, the refresh_token method didn't actually get run
        # we just mock the response so that we could unit test when token expired, need_refresh() return true, therefore refresh_token will be called
        refreshed_token = UserOauthToken(
            bgm_user_id=self.bgm_user_id,
            access_token='new_access_token', 
            refresh_token='new_refresh_token',
            expires_at=timezone.now() + timedelta(hours=1)
        )

        mock_refresh.return_value = refreshed_token
        
        # Expire the original token, mimic time flies
        self.token.expires_at = timezone.now() - timedelta(hours=1)
        # now UserOauthToken.objects.get(bgm_user_id=bgm_user_id) returned token should be expired
        self.token.save()

        # call the test_token_access endpoint to verify the token is refreshed
        response = self.client.get(reverse('test_token_access'))
        # the refresh_token method will be called with the old token, which is expired
        mock_refresh.assert_called_once_with(self.token)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['authenticated'])
        self.assertEqual(response.json()['user_id'], self.bgm_user_id)
        self.assertTrue(response.json()['has_valid_token'])

    @patch('oauth.services.OAuthTokenService.exchange_code_for_token')
    def test_oauth_callback_creates_userprofile(self, mock_exchange):
        """Test that OAuth callback creates UserProfile"""
        mock_exchange.return_value = self.token
        
        response = self.client.get(reverse('oauth_callback'), {'code': 'test_code'})
        
        self.assertEqual(response.status_code, 200)
        
        # Verify UserProfile was created
        profile = UserProfile.objects.get(bgm_user_id=self.bgm_user_id)
        self.assertEqual(profile.bgm_user_id, self.bgm_user_id)
        self.assertIsNone(profile.bgm_username)  # Not set during OAuth
    
    @patch('oauth.services.OAuthTokenService.exchange_code_for_token')
    def test_oauth_callback_get_existing_userprofile(self, mock_exchange):
        """Test that OAuth callback gets existing UserProfile"""
        existing_profile = UserProfile.objects.create(
            bgm_user_id=self.bgm_user_id,
            bgm_username="existinguser"
        )
        
        mock_exchange.return_value = self.token
        response = self.client.get(reverse('oauth_callback'), {'code': 'test_code'})
        
        self.assertEqual(response.status_code, 200)
        
        # Verify existing profile is not overwritten
        profile = UserProfile.objects.get(bgm_user_id=self.bgm_user_id)
        self.assertEqual(profile.bgm_username, "existinguser")
