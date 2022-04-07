from functools import wraps

from rest_framework import status
from rest_framework.response import Response
import logging

logger = logging.getLogger(__name__)

def required_params(method='GET', params=None):
    """
    usage: @required_params(params=['some_param'])
    required_params wraps the actual decorator in order to support params
    """
    if params is None:
        params = []

    def decorator(view_func):
        """
        decorator func use @wraps(another decorator) to get all parameters and
        pass them to _wrapped_view_func, instance is self of view_func(self,)
        """
        @wraps(view_func)
        def _wrapped_view_func(instance, request, *args, **kwargs):
            logger.debug('preprocessing')
            data = request.query_params if method.upper() == 'GET' else request.data
            missing_params = [
                required_param
                for required_param in params
                if required_param not in data
            ]

            logger.debug('provided_params: {}'.format(list(data.keys())))
            logger.debug('missing_params: {}'.format(missing_params))

            if missing_params:
                params_str = ','.join(missing_params)
                response = Response({
                    'message': 'missing {} in request'.format(params_str),
                    'success': False,
                }, status=status.HTTP_400_BAD_REQUEST)
            else:
                response = view_func(instance, request, *args, **kwargs)

            logger.debug('postprocessing')

            return response
        return _wrapped_view_func
    return decorator
