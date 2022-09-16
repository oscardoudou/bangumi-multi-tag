import logging
import time

from rest_framework import viewsets
from rest_framework.response import Response
from tags.api.serializers import TagSerializer
from tags.models import Tag
from tags.services import TagService
from utils.decorators import required_params
from utils.paginations import CustomPagination


logger = logging.getLogger(__name__)
class TagViewSet(viewsets.GenericViewSet):
    queryset = Tag.objects.all()
    pagination_class = CustomPagination

    @required_params(params=['cat'])
    def list(self, request):
        t_start = time.time()
        cat = request.query_params['cat']
        prefix = request.query_params['prefix'] if 'prefix' in request.query_params else None
        queryset = Tag.objects.filter(cat=cat).order_by('-count')
        if 'prefix' in request.query_params:
            queryset = queryset.filter(name__contains=prefix)
        tags = TagService.get_cached_tags(queryset, cat, prefix)
        page = self.paginate_queryset(tags)
        response = self.get_paginated_response(TagSerializer(page, many=True).data)
        t_end = time.time()
        logger.info('/tag for prefix: {} took {}'.format(prefix, t_end-t_start))
        return response
