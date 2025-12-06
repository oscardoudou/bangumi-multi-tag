# Test Plan for UserProfile Feature

## Overview
This document outlines test cases for the new UserProfile feature that stores BGM usernames to avoid redirects during collection sync.

## Existing Tests to Update

### 1. OAuth Callback Tests (`oauth/api/tests.py`)
**Update**: `test_oauth_callback_success`
- Verify UserProfile is created during OAuth callback
- Verify UserProfile has correct bgm_user_id
- Verify bgm_username is None initially

## New Test Cases

### 2. UserProfile Model Tests (`usercollections/tests.py`)
**New test file or add to existing**

```python
class UserProfileModelTest(TestCase):
    def setUp(self):
        self.bgm_user_id = 12345
        self.bgm_username = "testuser"
        self.avatar_url = "lain.bgm.tv/pic/user/c/000/12/34/12345.jpg"
    
    def test_create_userprofile_with_bgm_user_id_only(self):
        """Test creating UserProfile with only bgm_user_id"""
        profile = UserProfile.objects.create(bgm_user_id=self.bgm_user_id)
        self.assertEqual(profile.bgm_user_id, self.bgm_user_id)
        self.assertIsNone(profile.bgm_username)
        self.assertIsNone(profile.avatar_url)
    
    def test_create_userprofile_with_username(self):
        """Test creating UserProfile with username"""
        profile = UserProfile.objects.create(
            bgm_user_id=self.bgm_user_id,
            bgm_username=self.bgm_username
        )
        self.assertEqual(profile.bgm_username, self.bgm_username)
    
    def test_create_userprofile_with_avatar(self):
        """Test creating UserProfile with avatar_url"""
        profile = UserProfile.objects.create(
            bgm_user_id=self.bgm_user_id,
            avatar_url=self.avatar_url
        )
        self.assertEqual(profile.avatar_url, self.avatar_url)
    
    def test_userprofile_primary_key_is_bgm_user_id(self):
        """Test that bgm_user_id is the primary key"""
        profile = UserProfile.objects.create(bgm_user_id=self.bgm_user_id)
        self.assertEqual(profile.pk, self.bgm_user_id)
    
    def test_userprofile_unique_bgm_user_id(self):
        """Test that bgm_user_id must be unique"""
        UserProfile.objects.create(bgm_user_id=self.bgm_user_id)
        with self.assertRaises(IntegrityError):
            UserProfile.objects.create(bgm_user_id=self.bgm_user_id)
    
    def test_userprofile_str_representation_with_username(self):
        """Test __str__ when username exists"""
        profile = UserProfile.objects.create(
            bgm_user_id=self.bgm_user_id,
            bgm_username=self.bgm_username
        )
        self.assertIn(self.bgm_username, str(profile))
    
    def test_userprofile_str_representation_without_username(self):
        """Test __str__ when username is None"""
        profile = UserProfile.objects.create(bgm_user_id=self.bgm_user_id)
        self.assertIn("N/A", str(profile))
```

### 3. UserProfileService Tests (`usercollections/tests.py`)
**New test class**

```python
class UserProfileServiceTest(TestCase):
    def setUp(self):
        self.bgm_user_id = 12345
        self.bgm_username = "testuser"
    
    def test_get_user_identifier_with_username(self):
        """Test get_user_identifier returns username when available"""
        UserProfile.objects.create(
            bgm_user_id=self.bgm_user_id,
            bgm_username=self.bgm_username
        )
        identifier = UserProfileService.get_user_identifier(self.bgm_user_id)
        self.assertEqual(identifier, self.bgm_username)
    
    def test_get_user_identifier_without_username(self):
        """Test get_user_identifier returns bgm_user_id when username not set"""
        UserProfile.objects.create(bgm_user_id=self.bgm_user_id)
        identifier = UserProfileService.get_user_identifier(self.bgm_user_id)
        self.assertEqual(identifier, str(self.bgm_user_id))
    
    def test_get_user_identifier_profile_not_exists(self):
        """Test get_user_identifier returns bgm_user_id when profile doesn't exist"""
        identifier = UserProfileService.get_user_identifier(self.bgm_user_id)
        self.assertEqual(identifier, str(self.bgm_user_id))
        # Verify profile was not created
        self.assertFalse(UserProfile.objects.filter(bgm_user_id=self.bgm_user_id).exists())
```

### 4. OAuth Callback UserProfile Creation (`oauth/api/tests.py`)
**Update existing test or add new**

```python
@patch('oauth.services.OAuthTokenService.exchange_code_for_token')
def test_oauth_callback_creates_userprofile(self, mock_exchange):
    """Test that OAuth callback creates UserProfile"""
    mock_exchange.return_value = self.token
    
    response = self.client.get(reverse('oauth_callback'), {'code': 'test_code'})
    
    self.assertEqual(response.status_code, 200)
    
    # Verify UserProfile was created
    from usercollections.models import UserProfile
    profile = UserProfile.objects.get(bgm_user_id=self.bgm_user_id)
    self.assertEqual(profile.bgm_user_id, self.bgm_user_id)
    self.assertIsNone(profile.bgm_username)  # Not set during OAuth
    
@patch('oauth.services.OAuthTokenService.exchange_code_for_token')
def test_oauth_callback_get_existing_userprofile(self, mock_exchange):
    """Test that OAuth callback gets existing UserProfile"""
    from usercollections.models import UserProfile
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
```

### 5. Pipeline UserProfile Processing (`cron/usercollection/tests.py`)
**Add new test class**

```python
class UserProfilePipelineTest(TestCase):
    def setUp(self):
        self.pipeline = UserCollectionPipeline()
        self.pipeline.item_to_exporter = {}
        self.spider = MagicMock()
        self.spider.name = 'test_spider'
        
        self.user_id = 12345
        self.user_name = "testuser"
        self.avatar_url = "lain.bgm.tv/pic/user/c/000/12/34/12345.jpg"
    
    def test_process_userprofile_creates_profile(self):
        """Test processing UserProfile item creates profile"""
        from cron.usercollection.items import UserProfile as UserProfileItem
        
        item = UserProfileItem(
            user_id=self.user_id,
            user_name=self.user_name,
            avatar_url=self.avatar_url
        )
        
        self.pipeline.process_user_profile(item)
        
        # Verify profile was created
        from usercollections.models import UserProfile
        profile = UserProfile.objects.get(bgm_user_id=self.user_id)
        self.assertEqual(profile.bgm_username, self.user_name)
        self.assertEqual(profile.avatar_url, self.avatar_url)
    
    def test_process_userprofile_updates_existing_profile(self):
        """Test processing UserProfile item updates existing profile"""
        from usercollections.models import UserProfile
        from cron.usercollection.items import UserProfile as UserProfileItem
        
        # Create existing profile
        profile = UserProfile.objects.create(bgm_user_id=self.user_id)
        
        item = UserProfileItem(
            user_id=self.user_id,
            user_name=self.user_name,
            avatar_url=self.avatar_url
        )
        
        self.pipeline.process_user_profile(item)
        
        # Verify profile was updated
        profile.refresh_from_db()
        self.assertEqual(profile.bgm_username, self.user_name)
        self.assertEqual(profile.avatar_url, self.avatar_url)
    
    def test_process_userprofile_without_avatar(self):
        """Test processing UserProfile item without avatar_url"""
        from cron.usercollection.items import UserProfile as UserProfileItem
        
        item = UserProfileItem(
            user_id=self.user_id,
            user_name=self.user_name,
            avatar_url=None
        )
        
        self.pipeline.process_user_profile(item)
        
        from usercollections.models import UserProfile
        profile = UserProfile.objects.get(bgm_user_id=self.user_id)
        self.assertEqual(profile.bgm_username, self.user_name)
        self.assertIsNone(profile.avatar_url)
    
    def test_process_item_handles_userprofile(self):
        """Test process_item calls process_user_profile for UserProfile items"""
        from cron.usercollection.items import UserProfile as UserProfileItem
        
        item = UserProfileItem(
            user_id=self.user_id,
            user_name=self.user_name,
            avatar_url=self.avatar_url
        )
        
        with patch.object(self.pipeline, 'process_user_profile') as mock_process:
            result = self.pipeline.process_item(item, self.spider)
            mock_process.assert_called_once_with(item)
            self.assertEqual(result, item)
```

### 6. Spider Username Lookup (Integration Test)
**New test file: `cron/usercollection/test_spider.py`**

```python
class UserCollectionSpiderTest(TestCase):
    def setUp(self):
        self.user_id = 12345
        self.username = "testuser"
    
    @patch('cron.usercollection.spider.OAuthTokenService.get_valid_token')
    @patch('cron.usercollection.spider.HEADERS', {})
    def test_start_requests_uses_stored_username(self, mock_get_token):
        """Test that spider uses stored username from UserProfile"""
        from usercollections.models import UserProfile
        from cron.usercollection.spider import UserCollectionSpider
        
        # Create profile with username
        UserProfile.objects.create(
            bgm_user_id=self.user_id,
            bgm_username=self.username
        )
        
        # Mock token
        mock_token = MagicMock()
        mock_token.access_token = "test_token"
        mock_get_token.return_value = mock_token
        
        spider = UserCollectionSpider(user_id=self.user_id, subject_type=2, status=3)
        requests = list(spider.start_requests())
        
        # Verify request uses username
        self.assertEqual(len(requests), 1)
        self.assertIn(self.username, requests[0].url)
        self.assertNotIn(str(self.user_id), requests[0].url)
    
    @patch('cron.usercollection.spider.OAuthTokenService.get_valid_token')
    @patch('cron.usercollection.spider.HEADERS', {})
    def test_start_requests_uses_user_id_when_no_username(self, mock_get_token):
        """Test that spider uses user_id when username not stored"""
        from cron.usercollection.spider import UserCollectionSpider
        
        # Don't create profile - simulate user without custom username
        
        mock_token = MagicMock()
        mock_token.access_token = "test_token"
        mock_get_token.return_value = mock_token
        
        spider = UserCollectionSpider(user_id=self.user_id, subject_type=2, status=3)
        requests = list(spider.start_requests())
        
        # Verify request uses user_id
        self.assertEqual(len(requests), 1)
        self.assertIn(str(self.user_id), requests[0].url)
    
    @patch('cron.usercollection.spider.OAuthTokenService.get_valid_token')
    @patch('cron.usercollection.spider.HEADERS', {})
    def test_start_requests_handles_missing_profile(self, mock_get_token):
        """Test that spider handles missing UserProfile gracefully"""
        from cron.usercollection.spider import UserCollectionSpider
        
        mock_token = MagicMock()
        mock_token.access_token = "test_token"
        mock_get_token.return_value = mock_token
        
        spider = UserCollectionSpider(user_id=self.user_id, subject_type=2, status=3)
        requests = list(spider.start_requests())
        
        # Should still work, using user_id
        self.assertEqual(len(requests), 1)
        self.assertIn(str(self.user_id), requests[0].url)
```

### 7. Avatar URL Format Test
**Add to pipeline tests**

```python
def test_process_userprofile_strips_avatar_url_protocol(self):
    """Test that avatar_url is stored without protocol prefix"""
    from cron.usercollection.items import UserProfile as UserProfileItem
    
    # Avatar URL with // prefix
    item = UserProfileItem(
        user_id=self.user_id,
        user_name=self.user_name,
        avatar_url="//lain.bgm.tv/pic/user/c/000/12/34/12345.jpg"
    )
    
    self.pipeline.process_user_profile(item)
    
    from usercollections.models import UserProfile
    profile = UserProfile.objects.get(bgm_user_id=self.user_id)
    # Should be stored without leading //
    self.assertEqual(profile.avatar_url, "lain.bgm.tv/pic/user/c/000/12/34/12345.jpg")
    self.assertNotEqual(profile.avatar_url.startswith("//"), True)
    self.assertNotEqual(profile.avatar_url.startswith("https://"), True)
```

## Test Execution Order

1. Model tests (UserProfile)
2. Service tests (UserProfileService)
3. OAuth callback tests (UserProfile creation)
4. Pipeline tests (UserProfile item processing)
5. Spider tests (username lookup)

## Notes

- Use `@patch` to mock external dependencies (OAuthTokenService, scrapy requests)
- Use `MagicMock` for spider objects
- Ensure database is properly isolated per test
- Test both happy paths and edge cases (missing profile, None values, etc.)

