import os
import sys
import django
from django.test import TestCase
from unittest.mock import patch, MagicMock

from django.utils import timezone
from django.utils.dateparse import parse_datetime
from subjects.models import Subject
from tags.models import Tag, Category
from usercollections.models import UserCollectionSubject, UserCollectionMarking, UserProfile
from cron.usercollection.pipelines import UserCollectionPipeline
from cron.usercollection.items import UserSubjectCollection, UserProfile as UserProfileItem

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bgm.settings")
django.setup()


class UserCollectionPipelineTest(TestCase):
    def setUp(self):
        """Set up test data"""
        # Create test subject
        self.subject = Subject.objects.create(
            id=2,
            cat=Category.ANIME,
            name="Test Anime",
            name_cn="测试动画"
        )
        
        # Create test tags
        self.tag_heisi = Tag.objects.create(name="黑丝", cat=Category.ANIME)
        self.tag_gaoxiao = Tag.objects.create(name="搞笑", cat=Category.ANIME)
        self.tag_richang = Tag.objects.create(name="日常", cat=Category.ANIME)
        self.tag_xiaoyuan = Tag.objects.create(name="校园", cat=Category.ANIME)

        # Create pipeline instance
        self.pipeline = UserCollectionPipeline()
        self.pipeline.item_to_exporter = {}
        
        # Mock spider
        self.spider = MagicMock()
        self.spider.name = 'test_spider'

    # def tearDown(self):
    #     UserCollectionMarking.objects.all().delete()
    #     Tag.objects.all().delete()
    #     Subject.objects.all().delete()

    def test_process_item_non_user_collection(self):
        """Test that non-UserSubjectCollection items are passed through"""
        from bangumi_scraper.items import SubjectTagRecord
        
        item = SubjectTagRecord(subject_id=1, name="Test")
        # item = self.create_user_collection_item(1, 1, 3, "黑丝") 
        # use this would fail the test as process_user_collection is called
        with patch.object(self.pipeline, 'process_user_collection') as mock_process:
            # mock_process.return_value = (MagicMock(), True)
            result = self.pipeline.process_item(item, self.spider)
            mock_process.assert_not_called()

            self.assertEqual(result, item)
    
    def test_process_user_collection_subject_not_exists(self):
        """Test handling when subject doesn't exist"""
        item = self.create_user_collection_item(999, 1, 3, "黑丝")
        
        with patch('cron.usercollection.pipelines.logger') as mock_logger:
            result = self.pipeline.process_item(item, self.spider)
            
            mock_logger.warning.assert_called_once()
            self.assertEqual(result, item)

    def test_process_user_collection_empty_tags(self):
        """Test Case 5: Empty tags - should skip update_user_tags"""
        item = self.create_user_collection_item(2, 1, 3, "")
        
        with patch.object(self.pipeline, 'update_user_tags') as mock_update:
            result = self.pipeline.process_item(item, self.spider)
            
            mock_update.assert_not_called()
            self.assertEqual(result, item)

    def test_process_user_collection_non_empty_tags(self):
        """Test Case: non-empty tags will call update_user_tags"""
        # Setup: User has no existing markings
        item = self.create_user_collection_item(2, 1, 3, "黑丝 搞笑")
        
        # with patch.object(self.pipeline, 'process_user_collection') as mock_process:
        #     mock_process.return_value = (MagicMock(), True)  # created=True
        
        # Mock the actual update_user_tags call
        with patch.object(self.pipeline, 'update_user_tags') as mock_update:
            self.pipeline.process_item(item, self.spider)
            mock_update.assert_called_once()

    def create_user_collection_item(self, subject_id, user_id, status, tags):
        """Helper to create UserSubjectCollection item"""
        return UserSubjectCollection(
            subject_id=subject_id,
            user_id=user_id,
            status=status,
            updated_at="2023-04-09T05:25:39+08:00",
            rating=5,
            comment="comment1",
            tags=tags
        )

    def test_process_user_collection_creates_user_collection_subject(self):
        """Test that UserCollectionSubject is created"""
        item = self.create_user_collection_item(2, 1, 3, "黑丝 搞笑")
        
        # Process the item
        result = self.pipeline.process_item(item, self.spider)
        
        # Verify UserCollectionSubject was created
        user_collection = UserCollectionSubject.objects.get(user_id=1, subject_id=2)
        self.assertEqual(user_collection.status, 3)
        self.assertEqual(user_collection.comment, "comment1")
        self.assertEqual(user_collection.user_rating, 5)
        self.assertEqual(user_collection.collect_date, parse_datetime("2023-04-09T05:25:39+08:00").astimezone(timezone.utc))
        self.assertEqual(result, item)

    def test_update_user_tags_first_time_collection(self):
        """Test Case 0: First time user collection (created=True)"""
        item = self.create_user_collection_item(2, 1, 3, "黑丝 搞笑")
        
        # Process the item
        self.pipeline.process_item(item, self.spider)
        
        # Verify UserCollectionMarking records were created
        markings = UserCollectionMarking.objects.filter(user_id=1, subject_id=2)
        self.assertEqual(markings.count(), 2)
        
        # Verify specific tags
        tag_names = [marking.tag.name for marking in markings]
        self.assertIn("黑丝", tag_names)
        self.assertIn("搞笑", tag_names)

    def test_update_user_tags_created_false_add_new_tag(self):
        """Test Case 1: Adding new tag to existing collection"""
        user_id = 1
        subject_id = 2
        
        UserCollectionSubject.objects.create(
            user_id=user_id,
            subject_id=subject_id,
            status=3,
            comment=""
        )
        
        # Create existing markings
        UserCollectionMarking.objects.create(
            user_id=user_id,
            subject_id=subject_id,
            tag_id=self.tag_heisi.id
        )
        
        # Process item with additional tag
        item = self.create_user_collection_item(subject_id, user_id, 3, "黑丝 搞笑 日常")
        self.pipeline.process_item(item, self.spider)
        
        # Verify markings
        markings = UserCollectionMarking.objects.filter(user_id=user_id, subject_id=subject_id)
        self.assertEqual(markings.count(), 3)
        
        tag_names = [marking.tag.name for marking in markings]
        self.assertIn("黑丝", tag_names)
        self.assertIn("搞笑", tag_names)
        self.assertIn("日常", tag_names)

    def test_update_user_tags_created_false_change_tags(self):
        """Test Case 2: Changing tags in existing collection"""
        user_id = 1
        subject_id = 2
        
        UserCollectionSubject.objects.create(
            user_id=user_id,
            subject_id=subject_id,
            status=3,
            comment=""
        )

        # Create existing markings
        UserCollectionMarking.objects.create(
            user_id=user_id,
            subject_id=subject_id,
            tag_id=self.tag_heisi.id
        )
        UserCollectionMarking.objects.create(
            user_id=user_id,
            subject_id=subject_id,
            tag_id=self.tag_gaoxiao.id
        )
        
        # Process item with different tags
        item = self.create_user_collection_item(subject_id, user_id, 3, "黑丝 日常 校园")
        self.pipeline.process_item(item, self.spider)
        
        # Verify markings - should have 3 tags now
        markings = UserCollectionMarking.objects.filter(user_id=user_id, subject_id=subject_id)
        self.assertEqual(markings.count(), 3)
        
        tag_names = [marking.tag.name for marking in markings]
        self.assertIn("黑丝", tag_names)
        self.assertIn("日常", tag_names)
        self.assertIn("校园", tag_names)
        self.assertNotIn("搞笑", tag_names)  # Should be removed

    def test_update_user_tags_all_tags_already_marked(self):
        """Test Case 3: All tags already marked - no new markings needed"""
        user_id = 1
        subject_id = 2
        
        UserCollectionSubject.objects.create(
            user_id=user_id,
            subject_id=subject_id,
            status=3,
            comment=""
        )
        
        # Create existing markings for all tags
        UserCollectionMarking.objects.create(
            user_id=user_id,
            subject_id=subject_id,
            tag_id=self.tag_heisi.id
        )
        UserCollectionMarking.objects.create(
            user_id=user_id,
            subject_id=subject_id,
            tag_id=self.tag_gaoxiao.id
        )
        
        # Process item with same tags
        item = self.create_user_collection_item(subject_id, user_id, 3, "黑丝 搞笑")
        self.pipeline.process_item(item, self.spider)
        
        # Verify markings - should still have 2 tags
        markings = UserCollectionMarking.objects.filter(user_id=user_id, subject_id=subject_id)
        self.assertEqual(markings.count(), 2)
        
        tag_names = [marking.tag.name for marking in markings]
        self.assertIn("黑丝", tag_names)
        self.assertIn("搞笑", tag_names)

    def test_process_item_non_user_collection(self):
        """Test that non-UserSubjectCollection items are passed through"""
        from bangumi_scraper.items import SubjectTagRecord
        
        # Create a non-UserSubjectCollection item
        item = SubjectTagRecord(subject_id=1, name="Test")
        
        # Process the item
        result = self.pipeline.process_item(item, self.spider)
        
        # Should be passed through unchanged
        self.assertEqual(result, item)
        
        # No UserCollectionSubject should be created
        self.assertEqual(UserCollectionSubject.objects.count(), 0)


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
        item = UserProfileItem(
            user_id=self.user_id,
            user_name=self.user_name,
            avatar_url=self.avatar_url
        )
        
        self.pipeline.process_user_profile(item)
        
        # Verify profile was created
        profile = UserProfile.objects.get(bgm_user_id=self.user_id)
        self.assertEqual(profile.bgm_username, self.user_name)
        self.assertEqual(profile.avatar_url, self.avatar_url)
    
    def test_process_userprofile_updates_existing_profile(self):
        """Test processing UserProfile item updates existing profile"""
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
        item = UserProfileItem(
            user_id=self.user_id,
            user_name=self.user_name,
            avatar_url=None
        )
        
        self.pipeline.process_user_profile(item)
        
        profile = UserProfile.objects.get(bgm_user_id=self.user_id)
        self.assertEqual(profile.bgm_username, self.user_name)
        self.assertIsNone(profile.avatar_url)
    
    def test_process_item_handles_userprofile(self):
        """Test process_item calls process_user_profile for UserProfile items"""
        item = UserProfileItem(
            user_id=self.user_id,
            user_name=self.user_name,
            avatar_url=self.avatar_url
        )
        
        with patch.object(self.pipeline, 'process_user_profile') as mock_process:
            result = self.pipeline.process_item(item, self.spider)
            mock_process.assert_called_once_with(item)
            self.assertEqual(result, item)
    
    def test_process_userprofile_strips_avatar_url_protocol(self):
        """Test that avatar_url is stored without protocol prefix"""
        # Avatar URL with // prefix
        item = UserProfileItem(
            user_id=self.user_id,
            user_name=self.user_name,
            avatar_url="//lain.bgm.tv/pic/user/c/000/12/34/12345.jpg"
        )
        
        self.pipeline.process_user_profile(item)
        
        profile = UserProfile.objects.get(bgm_user_id=self.user_id)
        # Should be stored without leading //
        self.assertEqual(profile.avatar_url, "lain.bgm.tv/pic/user/c/000/12/34/12345.jpg")
        self.assertFalse(profile.avatar_url.startswith("//"))
        self.assertFalse(profile.avatar_url.startswith("https://"))