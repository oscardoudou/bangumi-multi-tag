import time

from django.db.models import Q, Prefetch, Count
from rest_framework import viewsets
from rest_framework.response import Response

from subjects.api.serializers import SubjectSerializer
from subjects.models import Subject, Marking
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
        t_start = time.time()
        # subjects = self.queryset.filter(cat=cat, tags__name=tags[0]).filter(tags__name=tags[1]).filter(tags__name=tags[2])
        # todo not sure count is a good way, but this require uniq on marking table
        subjects = Subject.objects.filter(cat=cat, tags__name__in=tags).annotate(
            cnt=Count('id')
        ).filter(cnt=len(tags))
        # use prefetch_related and nested selected_related to avoid N+1 query
        page = self.paginate_queryset(subjects.prefetch_related(
            Prefetch(
                'marking_set',
                queryset=Marking.objects.select_related('tag')
            )
        ))
        t_query_end = time.time()
        response = Response({'subjects': SubjectSerializer(page, many=True).data}, 200)
        t_end = time.time()
        print('query took {}, ser took {}, total took {}'.
              format(t_query_end - t_start , t_end - t_query_end, t_end - t_start))
        return response

