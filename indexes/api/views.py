from rest_framework import viewsets
from rest_framework.response import Response
from indexes.api.serializers import IndexSerializer
from indexes.models import Index


class IndexViewSet(viewsets.GenericViewSet):
    queryset = Index.objects.all()

    def retrieve(self, request, *args, **kwargs):
        index = self.get_object()
        serializer = IndexSerializer(index)
        return Response(serializer.data, 200)