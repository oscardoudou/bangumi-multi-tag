from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.contrib.auth import login
import requests
from bangumi_scraper.settings import HEADERS
from oauth.services import OAuthTokenService
from usercollections.models import UserProfile
import logging

logger = logging.getLogger(__name__)
@api_view(['GET'])
def oauth_callback(request):
    '''Exchange code for token and create Django user session'''
    code = request.GET.get('code')
    if not code:
        return Response({'error': 'No code provided'}, status=400)
    # user redirect to bangumi, this address is "@https://bgm.tv/oauth/authorize?client_id=bgm15205ecc1c26e8e09&response_type=code'.  
    # bc we config calladdress for bgm api is /api/oauth/callback, with help of urls.py this method executed
    
    try:
        # Step 1: Exchange code for token
        token = OAuthTokenService.exchange_code_for_token(code)
        
        # Step 2: Create Django user (or get existing)
        user, created = User.objects.get_or_create(username=str(token.bgm_user_id))
        
        # Step 3: Link token to user (if not already linked)
        if not token.user:
            token.user = user
            token.save()
        
        # Step 4: Create or get UserProfile
        profile, profile_created = UserProfile.objects.get_or_create(
            bgm_user_id=token.bgm_user_id,
            defaults={}
        )
        
        # Step 5: Login user (creates session)
        login(request, user)
        
        # Step 5: Auto-trigger collection sync (only Book, Anime, Game)
        from cron.tasks import sync_user_collections_task
        sync_user_collections_task.delay(token.bgm_user_id, subject_types=[1, 2, 4])
        logger.info(f"Auto-triggered collection sync for user {token.bgm_user_id} (Book, Anime, Game only)")
        
        return Response({
            'success': True, 
            'bgm_user_id': token.bgm_user_id,
            'message': 'Authentication successful. Your collection sync has been started automatically.'
        })
    except Exception as e:
        import traceback
        logger.info(f"DEBUG: OAuth callback error: {str(e)}")
        logger.info(f"DEBUG: Traceback: {traceback.format_exc()}")
        return Response({'error': str(e)}, status=400)


@api_view(['GET'])
def test_authentication(request):
    """Test endpoint to verify session authentication"""
    if request.user.is_authenticated:
        return Response({
            'authenticated': True,
            'django_user_id': request.user.id,
            'username': request.user.username,
            'message': 'Session authentication working!'
        })
    else:
        return Response({
            'authenticated': False,
            'message': 'Not authenticated'
        }, status=401)


@api_view(['GET'])
def test_token_access(request):
    """Test endpoint to verify token access"""
    if not request.user.is_authenticated:
        return Response({
            'error': 'Not authenticated'
        }, status=401)
    
    try:
        # Get user's token
        token = OAuthTokenService.get_valid_token(int(request.user.username))
        if token:
            return Response({
                'authenticated': True,
                'user_id': token.bgm_user_id,
                'has_valid_token': True,
                'token_expires_at': token.expires_at.isoformat(),
                'message': 'Token access working!'
            })
        else:
            return Response({
                'authenticated': True,
                'has_valid_token': False,
                'message': 'User authenticated but no valid token found'
            })
    except Exception as e:
        return Response({
            'error': str(e)
        }, status=500)