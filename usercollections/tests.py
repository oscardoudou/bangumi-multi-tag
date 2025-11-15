from django.test import TestCase
from django.db import IntegrityError
from usercollections.models import UserProfile
from usercollections.services import UserProfileService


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
