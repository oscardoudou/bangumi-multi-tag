from django.db.models import Prefetch, Count, F
from rest_framework import viewsets, status
from rest_framework.response import Response
from subjects.api.serializers import SubjectSerializer
from subjects.models import Subject, Marking
from tags.models import Category
from utils.decorators import required_params
from utils.paginations import CustomPagination
import logging
import time
import requests
from rest_framework.decorators import api_view
from bangumi_scraper.settings import HEADERS

logger = logging.getLogger(__name__)
order_options = ['-release_date', 'ranking', '-votes', '-rating',
                 'release_date', '-ranking', 'votes', 'rating', ]
cat_choices = [t[0] for t in Category.choices]


class SubjectViewSet(viewsets.GenericViewSet):
    queryset = Subject.objects.all()
    pagination_class = CustomPagination

    @required_params(params=['tags', 'cat'])
    def list(self, request):
        tags = request.query_params['tags'].split()
        cat = request.query_params['cat']
        if len(tags) == 0:
            return Response({
                'message': 'tags can not be empty',
                'success': False,
            }, status=status.HTTP_400_BAD_REQUEST)
        if int(cat) not in cat_choices:
            return Response({
                'message': 'cat is not one of valid cat: {}'.format(cat_choices),
                'success': False,
            }, status=status.HTTP_400_BAD_REQUEST)

        if 'year' in request.query_params and request.query_params['year'].isdigit():
            self.queryset = self.queryset.filter(release_date__year=request.query_params['year'])

        t_start = time.time()
        # todo not sure count is a good way, but this require uniq on marking table
        subjects = self.queryset.filter(cat=cat, tags__name__in=tags).annotate(
            cnt=Count('id')
        ).filter(cnt=len(tags))
        ordered_subjects = self._get_ordered_queryset(subjects,
                                                      request,
                                                      'order',
                                                      '-votes',
                                                      order_options)
        # use prefetch_related and nested selected_related to avoid N+1 query
        page = self.paginate_queryset(ordered_subjects.prefetch_related(
            Prefetch(
                'marking_set',
                queryset=Marking.objects.select_related('tag')
            )
        ))
        t_query_end = time.time()

        subjects = SubjectSerializer(page, many=True).data
        t_ser_end = time.time()

        sorted_tag_cloud = self._get_tag_cloud(subjects, tags)
        response = self.get_paginated_response({
            'subjects': subjects,
            'tag_cloud': sorted_tag_cloud,
        })
        t_end = time.time()

        logger.info(
            'query for tags {} took {}, ser took {}, tag_cloud took {}, total {}'.format(
                tags,
                t_query_end - t_start, t_ser_end - t_query_end,
                t_end - t_ser_end,
                t_end - t_start)
        )
        return response

    def _get_ordered_queryset(self, queryset, request, order_key, default_key, order_options):
        order = request.query_params.get(order_key)
        if order is None or order not in order_options:
            if default_key[0] == '-':
                ordered_queryset = queryset.order_by(F(default_key[1:]).desc(nulls_last=True))
            else:
                ordered_queryset = queryset.order_by(F(default_key).asc(nulls_last=True))
        else:
            if order[0] == '-':
                ordered_queryset = queryset.order_by(F(order[1:]).desc(nulls_last=True))
            else:
                ordered_queryset = queryset.order_by(F(order).asc(nulls_last=True))
        return ordered_queryset

    def _get_tag_cloud(self, subjects, tags):
        tag_cloud = {}
        for subject in subjects:
            for tag in subject['tags']:
                # tag_cloud[tag['tag_name']] += 1
                if tag['tag_name'] in tag_cloud:
                    tag_cloud[tag['tag_name']] += 1
                else:
                    tag_cloud[tag['tag_name']] = 1
        sorted_cloud = sorted(tag_cloud.items(), key=lambda t: t[1], reverse=True)
        return [tag_info for tag_info in sorted_cloud if tag_info[0] not in tags][:20]

@api_view(['GET'])
def oauth_callback(request):
    code = request.GET.get('code')
    if not code:
        return Response({'error': 'No code provided'}, status=400)
    # Exchange code for token
    # step 2 user redirect to bangumi, this address is "@https://bgm.tv/oauth/authorize?client_id=bgm15205ecc1c26e8e09&response_type=code'.  " right?
    data = {
        'grant_type': 'authorization_code',
        'client_id': 'bgm15205ecc1c26e8e09',
        'client_secret': 'f3bcac286f0d843d6f7451f935af313d',
        'code': code,
        'redirect_uri': 'https://b6bf83d155c0.ngrok-free.app/api/oauth/callback/',
    }
    resp = requests.post('https://bgm.tv/oauth/access_token', data=data, headers=HEADERS)
    if resp.status_code != 200:
        return Response({'error': 'Token exchange failed', 'details': resp.text}, status=400)
    token_data = resp.json()
    # Store token_data['access_token'], token_data['refresh_token'], token_data['user_id'], etc.
    # ... (your storage logic here)
    return Response({'success': True, 'user_id': token_data['user_id']})