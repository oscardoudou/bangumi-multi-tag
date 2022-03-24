from rest_framework import serializers
from tags.models import Tag


class TagSerializer(serializers.ModelSerializer):
    cat = serializers.SerializerMethodField()

    class Meta:
        model = Tag
        fields = (
            'cat',
            'name',
            'count',
        )

    def get_cat(self, obj):
        return obj.get_cat_display()
