from django.db.models import Q
from rest_framework import viewsets
from rest_framework.response import Response

from subjects.api.serializers import SubjectSerializer
from subjects.models import Subject
from utils.decorators import required_params
from utils.paginations import CustomPagination


class SubjectViewSet(viewsets.GenericViewSet):
    queryset = Subject.objects.all()
    pagination_class = CustomPagination

    @required_params(params=['tags', 'cat'])
    def list(self, request):
        tags = request.query_params['tags'].split()
        cat = request.query_params['cat']
        # instances = self.queryset.filter(Q(tags__name=tags[0]) & Q(tags__name=tags[1]))
        instances = self.queryset.filter(cat=cat, tags__name=tags[0]).filter(tags__name=tags[1])
        page = self.paginate_queryset(instances)
        return Response({'subjects': SubjectSerializer(page, many=True).data}, 200)

