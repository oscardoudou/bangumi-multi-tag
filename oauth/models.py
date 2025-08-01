from django.db import models
from django.utils import timezone

# Create your models here.
class UserOauthToken(models.Model):
    user_id = models.IntegerField(unique=True)  # Bangumi user ID
    access_token = models.CharField(max_length=255)
    refresh_token = models.CharField(max_length=255)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'oauth_user_oauth_token'

    def is_expired(self):
        """Check if the access token is expired"""
        return timezone.now() >= self.expires_at

    def needs_refresh(self):
        """Check if token needs refresh (expires within 5 minutes)"""
        return timezone.now() >= (self.expires_at - timezone.timedelta(minutes=5))
    
    def __str__(self):
        return f'User Oauth {self.user_id}'