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
        tags = [] if 'tags' not in request.query_params else request.query_params['tags'].split()
        if not tags:
            instances = self.queryset.filter(cat=cat).order_by('-count')
        else:
            instances = self.queryset.filter(name__in=tags, cat=cat).order_by('-count')
        page = self.paginate_queryset(instances)
        return Response({'tags': TagSerializer(page, many=True).data}, 200)
