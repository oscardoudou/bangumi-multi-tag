from django.db.models import Prefetch, Count, F
from rest_framework import viewsets, status
from rest_framework.response import Response
from subjects.api.serializers import SubjectSerializer
from subjects.models import Subject, Marking
from tags.models import Category
from usercollections.models import UserCollectionMarking, UserCollectionSubject
from utils.decorators import required_params
from utils.paginations import CustomPagination
import logging
import time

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
        user_collection = request.query_params.get('user_collection', 'false').lower() == 'true'
        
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

                # For user collection mode, user_id is required
        if user_collection:
            if not request.user.is_authenticated:
                return Response({
                    'message': 'Authentication required for user collection search',
                    'success': False,
                }, status=status.HTTP_401_UNAUTHORIZED)

            user_id = int(request.user.username)  # username contains bgm_user_id
            logger.info(f"DEBUG: user_id from request: {user_id}")

            if not user_id:
                return Response({
                    'message': 'user_id is required for user collection search',
                    'success': False,
                }, status=status.HTTP_400_BAD_REQUEST)
            user_id = int(user_id)

        if 'year' in request.query_params and request.query_params['year'].isdigit():
            self.queryset = self.queryset.filter(release_date__year=request.query_params['year'])

        t_start = time.time()
        if user_collection:
            # User collection mode: query based on UserCollectionMarking
            subjects = self._get_user_collection_subjects(tags, cat, user_id)
        else:
            # Regular mode: query based on Marking
            subjects = self._get_regular_subjects(tags, cat)
            
        ordered_subjects = self._get_ordered_queryset(subjects,
                                                      request,
                                                      'order',
                                                      '-votes',
                                                      order_options)
        
        if user_collection:
            # For user collections, prefetch both public tags and user-specific markings
            # 'tags' field uses marking_set (public tags)
            # 'private_tags' field uses user_tags (user-specific tags)
            # Prefetch marking_set to avoid N+1 queries when serializer accesses tags field from SubjectSerializer,
            # select_related('tag') avoids N+1 queries when accessing tag.name from MarkingSerializer

            page = self.paginate_queryset(ordered_subjects.prefetch_related(
                Prefetch(
                    'marking_set',
                    queryset=Marking.objects.select_related('tag')
                ),
                Prefetch(
                    'usercollectionmarking_set',
                    queryset=UserCollectionMarking.objects.filter(user_id=user_id).select_related('tag'),
                    to_attr='user_tags'
                ),
                Prefetch(
                    'usercollectionsubject_set',
                    queryset=UserCollectionSubject.objects.filter(user_id=user_id),
                    to_attr='user_collection_data'
                )
            ))
        else:
            # Regular prefetch for subject markings
            page = self.paginate_queryset(ordered_subjects.prefetch_related(
                Prefetch(
                    'marking_set',
                    queryset=Marking.objects.select_related('tag')
                )
            ))

        t_query_end = time.time()

        subjects = SubjectSerializer(page, many=True, user_collection_mode=user_collection).data
        t_ser_end = time.time()

        sorted_tag_cloud = self._get_tag_cloud(subjects, tags, user_collection)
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


    def _get_regular_subjects(self, tags, cat):
        """Original subject query logic"""
        return self.queryset.filter(cat=cat, tags__name__in=tags).annotate(
            cnt=Count('id')
        ).filter(cnt=len(tags))

    def _get_user_collection_subjects(self, tags, cat, user_id):
        """User collection query logic"""
        # Find subjects that:
        # 1. Are in the user's collection
        # 2. Have all the specified tags marked by the user
        # 3. Match the category
        
        # Get subject IDs that have all specified tags marked by the user
        subject_ids_with_all_tags = (
            UserCollectionMarking.objects
            .filter(user_id=user_id, tag__name__in=tags)
            .values('subject_id')
            .annotate(tag_count=Count('tag_id'))
            .filter(tag_count=len(tags))
            .values_list('subject_id', flat=True)
        )
        # Convert to set for faster lookup and ensure uniqueness
        subject_ids_set = set(subject_ids_with_all_tags)
        # Filter subjects by category and the collected subject IDs
        return self.queryset.filter(
            cat=cat,
            id__in=subject_ids_set,
            usercollectionsubject__user_id=user_id
        )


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

    def _get_tag_cloud(self, subjects, tags, user_collection_mode):
        tag_cloud = {}
        tag_field = 'private_tags' if user_collection_mode else 'tags'
        for subject in subjects:
            for tag in subject[tag_field]:
                # tag_cloud[tag['tag_name']] += 1
                if tag['tag_name'] in tag_cloud:
                    tag_cloud[tag['tag_name']] += 1
                else:
                    tag_cloud[tag['tag_name']] = 1
        sorted_cloud = sorted(tag_cloud.items(), key=lambda t: t[1], reverse=True)
        return [tag_info for tag_info in sorted_cloud if tag_info[0] not in tags][:20]
