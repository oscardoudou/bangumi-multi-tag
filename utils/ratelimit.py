from rest_framework.views import exception_handler as drf_exception_handler
from ratelimit.exceptions import Ratelimited


def exception_handler(exc, context):
    # call original drf exception_handler to get standard error response
    response = drf_exception_handler(exc, context)

    if isinstance(exc, Ratelimited):
        response.status_code = 429
        response.data['detail'] = 'Too many requests, try again later.'

    return response
