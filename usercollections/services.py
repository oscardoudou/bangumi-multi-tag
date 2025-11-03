# usercollections/services.py
import logging
from usercollections.models import UserProfile

logger = logging.getLogger(__name__)

class UserProfileService:
    @staticmethod
    def get_user_identifier(bgm_user_id):
        """
        Get user identifier (username if available, otherwise bgm_user_id as string) for API requests.
        
        Args:
            bgm_user_id (int): Bangumi user ID
            
        Returns:
            str: Username if available, otherwise bgm_user_id as string
        """
        try:
            profile = UserProfile.objects.get(bgm_user_id=bgm_user_id)
            return profile.bgm_username if profile.bgm_username else str(profile.bgm_user_id)
        except UserProfile.DoesNotExist:
            logger.warning(f"UserProfile not found for user_id {bgm_user_id}, using user_id")
            return str(bgm_user_id)

