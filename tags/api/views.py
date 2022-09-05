from rest_framework import viewsets
from rest_framework.response import Response
from tags.api.serializers import TagSerializer
from tags.models import Tag
from utils.decorators import required_params
from utils.paginations import CustomPagination


class TagViewSet(viewsets.GenericViewSet):
    queryset = Tag.objects.all()
    pagination_class = CustomPagination

    @required_params(params=['cat'])
    def list(self, request):
        cat = request.query_params['cat']
        instances = self.queryset.filter(cat=cat).order_by('-count')
        if 'prefix' in request.query_params:
            prefix = request.query_params['prefix']
            instances = instances.filter(name__contains=prefix)
        page = self.paginate_queryset(instances)
        response = self.get_paginated_response(TagSerializer(page, many=True).data)
        return response
