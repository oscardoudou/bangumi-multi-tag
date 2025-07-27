from rest_framework.decorators import api_view
from rest_framework.response import Response
import requests
from bangumi_scraper.settings import HEADERS
from oauth.services import OAuthTokenService


@api_view(['GET'])
def oauth_callback(request):
    '''Exchange code for token'''
    code = request.GET.get('code')
    if not code:
        return Response({'error': 'No code provided'}, status=400)
    # user redirect to bangumi, this address is "@https://bgm.tv/oauth/authorize?client_id=bgm15205ecc1c26e8e09&response_type=code'.  
    # bc we config calladdress for bgm api is /api/oauth/callback, with help of urls.py this method executed
    
    try:
        token = OAuthTokenService.exchange_code_for_token(code)
        
        return Response({
            'success': True, 
            'user_id': token.user_id,
            'message': 'Token saved successfully'
        })
    except Exception as e:
        return Response({'error': str(e)}, status=400)