from rest_framework import serializers
from indexes.models import Index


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