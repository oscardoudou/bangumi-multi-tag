from rest_framework import viewsets
from rest_framework.response import Response
from indexes.api.serializers import IndexSerializer
from indexes.models import Index
from utils.paginations import CustomPagination


class IndexViewSet(viewsets.GenericViewSet):
    queryset = Index.objects.all()
    pagination_class = CustomPagination

    def retrieve(self, request, *args, **kwargs):
        index = self.get_object()
        serializer = IndexSerializer(index)
        return Response(serializer.data, 200)

    def list(self, request):
        if not request.query_params or request.query_params['order_by'] not in ['created_at', 'fav_cnt']:
            order_by = '-created_at'
        else:
            order_by = '-{}'.format(request.query_params['order_by'])
        indexes = Index.objects.all().order_by(order_by)
        # this method will pass self.request implicitly
        page = self.paginate_queryset(indexes)
        serializer = IndexSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)
