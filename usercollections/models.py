from django.db import models
from subjects.models import Subject
from tags.models import Tag


class UserCollectionSubject(models.Model):
    user_id = models.IntegerField()  # Bangumi user ID
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True)
    status = models.IntegerField()  # Collection status (watching, completed, etc.)
    comment = models.TextField(null=True, blank=True)
    collect_date = models.DateTimeField(null=True, blank=True)  # When first collected use updated_at from api response to set 
    user_rating = models.IntegerField(null=True, blank=True)  # User's personal rating
    updated_at = models.DateTimeField(auto_now=True)  
    
    class Meta:
        unique_together = ('user_id', 'subject')
        indexes = [
            models.Index(fields=['user_id', 'status']),
            models.Index(fields=['user_id', 'updated_at']),
        ]

    def __str__(self):
        return f'User {self.user_id} collection: {self.subject} (status: {self.status})'


class UserCollectionMarking(models.Model):
    user_id = models.IntegerField()
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True)
    tag = models.ForeignKey(Tag, on_delete=models.SET_NULL, null=True)
    # No count field - always 1 for user markings
    
    class Meta:
        unique_together = ('user_id', 'subject', 'tag')
        indexes = [
            models.Index(fields=['user_id', 'subject']),
            models.Index(fields=['user_id', 'tag']),
        ]

    def __str__(self):
        return f'User {self.user_id} marked {self.subject} with {self.tag}'

class UserProfile(models.Model):
    """Profile information for BGM users"""
    bgm_user_id = models.IntegerField(unique=True, db_index=True, primary_key=True)
    bgm_username = models.CharField(max_length=255, null=True, blank=True, db_index=True)
    avatar_url = models.URLField(max_length=500, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'userprofile'
    
    def __str__(self):
        username_display = self.bgm_username if self.bgm_username else "N/A (uses user_id)"
        return f'Profile for user {self.bgm_user_id} (username: {username_display})'