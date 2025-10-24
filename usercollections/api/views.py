from rest_framework.decorators import api_view
from rest_framework.response import Response
from ratelimit.decorators import ratelimit
from rest_framework.decorators import permission_classes
from rest_framework.permissions import AllowAny
import logging

logger = logging.getLogger(__name__)

@api_view(['GET'])
@permission_classes([AllowAny])  # This also exempts from CSRF
@ratelimit(key='user', rate='1/h', method='GET', block=True)
def sync_collections(request):
    """Manually trigger user collection sync with rate limiting"""
    if not request.user.is_authenticated:
        return Response({
            'error': 'Authentication required'
        }, status=401)
    
    user_id = int(request.user.username)  # username contains bgm_user_id
    
    # Trigger sync task
    from cron.tasks import sync_user_collections_task
    task = sync_user_collections_task.delay(user_id)
    
    return Response({
        'success': True,
        'message': 'Collection sync started. This will take a few minutes.',
        'user_id': user_id,
        'task_id': task.id
    })
