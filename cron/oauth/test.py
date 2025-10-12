from django.test import TestCase
from unittest.mock import patch, MagicMock
from oauth.models import UserOauthToken
from django.utils import timezone
from datetime import timedelta
from oauth.services import OAuthTokenService
from cron.tasks import refresh_oauth_token_task, check_and_schedule_token_refreshes
from django.conf import settings


class TokenRefreshTaskTestCase(TestCase):
    """Integration tests for token refresh tasks"""
    
    def setUp(self):
        self.test_bgm_user_id = 706266
        self.access_token = "test_access_token_706266"
        self.refresh_token = "test_refresh_token_706266"
        
        # Create a test token that expires soon
        self.test_token = UserOauthToken.objects.create(
            bgm_user_id=self.test_bgm_user_id,
            access_token=self.access_token,
            refresh_token=self.refresh_token,
            expires_at=timezone.now() + timedelta(hours=1)  # Expires in 1 hour
        )

    @patch('oauth.services.requests.post')
    def test_refresh_oauth_token_task_success(self, mock_post):
        """Test successful token refresh task"""
        # Mock the API response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'access_token': 'new_access_token',
            'refresh_token': 'new_refresh_token',
            'expires_in': 3600  # 1 hour
        }
        mock_post.return_value = mock_response
        
        # Record original expiry time
        original_expires_at = self.test_token.expires_at
        
        # Execute the task
        result = refresh_oauth_token_task(self.test_token.id)
        
        # Verify result
        self.assertTrue(result['success'])
        self.assertEqual(result['bgm_user_id'], self.test_bgm_user_id)
        
        # Verify token was updated
        self.test_token.refresh_from_db()
        self.assertEqual(self.test_token.access_token, 'new_access_token')
        self.assertEqual(self.test_token.refresh_token, 'new_refresh_token')
        self.assertGreater(self.test_token.expires_at, original_expires_at)
        
        # Verify API call was made
        mock_post.assert_called_once()
        call_args = mock_post.call_args
        self.assertEqual(call_args[0][0], 'https://bgm.tv/oauth/access_token')
        
        data = call_args[1]['data']
        self.assertEqual(data['grant_type'], 'refresh_token')
        self.assertEqual(data['refresh_token'], self.refresh_token)

    def test_refresh_oauth_token_task_token_not_found(self):
        """Test refresh task when token doesn't exist"""
        result = refresh_oauth_token_task(99999)  # Non-existent token ID
        
        self.assertFalse(result['success'])
        self.assertEqual(result['error'], 'Token not found')

    @patch('oauth.services.requests.post')
    def test_refresh_oauth_token_task_api_failure(self, mock_post):
        """Test refresh task when API fails"""
        # Mock API failure
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.text = 'Invalid refresh token'
        mock_post.return_value = mock_response
        
        # Execute task - should raise exception for retry
        with self.assertRaises(Exception):
            refresh_oauth_token_task(self.test_token.id)

    @patch('cron.tasks.refresh_oauth_token_task.apply_async')
    def test_check_and_schedule_token_refreshes(self, mock_apply_async):
        """Test the daily checker task that schedules refresh tasks"""
        # Create another token that expires in 12 hours (within 24 hour window)
        another_token = UserOauthToken.objects.create(
            bgm_user_id=99999,
            access_token="another_access_token",
            refresh_token="another_refresh_token",
            expires_at=timezone.now() + timedelta(hours=12)
        )
        
        # Mock the apply_async to return a mock task
        mock_task = MagicMock()
        mock_apply_async.return_value = mock_task
        
        # Execute the checker task
        result = check_and_schedule_token_refreshes()
        
        # Verify result
        self.assertEqual(result['total_tokens_checked'], 2)  # Both tokens
        self.assertEqual(result['refresh_tasks_scheduled'], 2)
        self.assertEqual(result['advance_hours'], settings.TOKEN_REFRESH_ADVANCE_HOURS)
        self.assertEqual(result['delay_seconds'], settings.TOKEN_REFRESH_DELAY_SECONDS)
        
        # Verify apply_async was called twice (once for each token)
        self.assertEqual(mock_apply_async.call_count, 2)
        
        # Verify the calls were made with correct arguments and staggered delays
        calls = mock_apply_async.call_args_list
        
        # First call should have countdown=0
        self.assertEqual(calls[0][1]['args'], [self.test_token.id])
        self.assertEqual(calls[0][1]['countdown'], 0)
        
        # Second call should have countdown=10 (1 * delay_seconds)
        self.assertEqual(calls[1][1]['args'], [another_token.id])
        self.assertEqual(calls[1][1]['countdown'], 10)

    def test_check_and_schedule_token_refreshes_no_expiring_tokens(self):
        """Test checker task when no tokens are expiring soon"""
        # Update test token to expire in 48 hours (outside 24 hour window)
        self.test_token.expires_at = timezone.now() + timedelta(hours=48)
        self.test_token.save()
        
        result = check_and_schedule_token_refreshes()
        
        self.assertEqual(result['total_tokens_checked'], 0)
        self.assertEqual(result['refresh_tasks_scheduled'], 0)

    @patch('cron.tasks.refresh_oauth_token_task.apply_async')
    def test_check_and_schedule_token_refreshes_with_staggered_delays(self, mock_apply_async):
        """Test that refresh tasks are scheduled with proper staggered delays"""
        # Create multiple tokens expiring soon
        tokens = []
        for i in range(3):
            token = UserOauthToken.objects.create(
                bgm_user_id=700000 + i,
                access_token=f"token_{i}",
                refresh_token=f"refresh_{i}",
                expires_at=timezone.now() + timedelta(hours=12)
            )
            tokens.append(token)
        
        mock_task = MagicMock()
        mock_apply_async.return_value = mock_task
        
        result = check_and_schedule_token_refreshes()
        
        # Should schedule 4 tasks total (original + 3 new)
        self.assertEqual(result['refresh_tasks_scheduled'], 4)
        self.assertEqual(mock_apply_async.call_count, 4)
        
        # Verify staggered delays: 0, 10, 20, 30 seconds
        calls = mock_apply_async.call_args_list
        expected_delays = [0, 10, 20, 30]
        for i, call in enumerate(calls):
            self.assertEqual(call[1]['countdown'], expected_delays[i])
