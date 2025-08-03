from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.contrib.auth import login
import requests
from bangumi_scraper.settings import HEADERS
from oauth.services import OAuthTokenService


@api_view(['GET'])
def oauth_callback(request):
    '''Exchange code for token and create Django user session'''
    code = request.GET.get('code')
    if not code:
        return Response({'error': 'No code provided'}, status=400)
    # user redirect to bangumi, this address is "@https://bgm.tv/oauth/authorize?client_id=bgm15205ecc1c26e8e09&response_type=code'.  
    # bc we config calladdress for bgm api is /api/oauth/callback, with help of urls.py this method executed
    
    try:
        token = OAuthTokenService.exchange_code_for_token(code)
        
        # Step 2: Create Django user (or get existing)
        user, created = User.objects.get_or_create(username=str(token.bgm_user_id))
        
        # Step 3: Link token to user (if not already linked)
        if not token.user:
            token.user = user
            token.save()
        
        # Step 4: Login user (creates session)
        login(request, user)
        
        return Response({
            'success': True, 
            'user_id': token.bgm_user_id,
            'message': 'Token saved and user & session created successful'
        })
    except Exception as e:
        return Response({'error': str(e)}, status=400)