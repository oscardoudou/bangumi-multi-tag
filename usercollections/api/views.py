from rest_framework.decorators import api_view
from rest_framework.response import Response
from ratelimit.decorators import ratelimit
from rest_framework.decorators import permission_classes
from rest_framework.permissions import AllowAny
import logging

logger = logging.getLogger(__name__)

def get_rate_limit_key(group, request):
    """
    Generate rate limit key based on user and subject_type for per-type rate limiting.
    Returns None to skip rate limiting if user is not authenticated or subject_type is missing.
    
    Args:
        group: Rate limit group name (from django-ratelimit, can be ignored)
        request: Django request object
    """
    if not request.user.is_authenticated:
        return None  # Skip rate limiting for unauthenticated
    subject_type = request.query_params.get('subject_type')
    if not subject_type:
        return None  # Skip rate limiting if subject_type is missing
    user_id = int(request.user.username)
    # Rate limit per user:subject_type combination
    return f'sync:{user_id}:{subject_type}'


@api_view(['GET'])
@permission_classes([AllowAny])  # This also exempts from CSRF
@ratelimit(key=get_rate_limit_key, rate='1/h', method='GET', block=True)
def sync_collections(request):
    """
    Manually trigger user collection sync for a single subject type.
    
    Query parameters:
        subject_type (int, required): Subject type to sync. Must be one of: 1, 2, 3, 4, 6
            (1=Book, 2=Anime, 3=Music, 4=Game, 6=Real)
    """
    if not request.user.is_authenticated:
        return Response({
            'error': 'Authentication required'
        }, status=401)
    
    subject_type_param = request.query_params.get('subject_type')
    if not subject_type_param:
        return Response({
            'error': 'subject_type parameter is required'
        }, status=400)
    
    try:
        subject_type = int(subject_type_param)
    except ValueError:
        return Response({
            'error': 'subject_type must be a valid integer'
        }, status=400)
    
    user_id = int(request.user.username)  # username contains bgm_user_id
    
    # Trigger sync task for single subject type only
    from cron.tasks import sync_user_collections_task
    task = sync_user_collections_task.delay(user_id, subject_types=[subject_type])
    
    return Response({
        'success': True,
        'message': f'Collection sync started for subject type {subject_type}. This will take a few minutes.',
        'user_id': user_id,
        'subject_type': subject_type,
        'task_id': task.id
    })
