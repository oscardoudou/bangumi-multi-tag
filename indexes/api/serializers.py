from indexes.models import Index
from rest_framework import serializers


class IndexSerializer(serializers.ModelSerializer):

    class Meta:
        model = Index
        fields = (
            'id',
            'title',
            'author_name',
            'fav_cnt',
            'created_at',
            'description',
        )