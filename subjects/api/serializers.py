from rest_framework import serializers
from subjects.models import Subject, Marking


class MarkingSerializer(serializers.ModelSerializer):
    tag_name = serializers.ReadOnlyField(source='tag.name')

    class Meta:
        model = Marking
        fields = (
            'tag_name',
            'count',
        )


class SubjectSerializer(serializers.ModelSerializer):
    # source='marking_set' is important, otherwise it get tag.count
    tags = MarkingSerializer(source='marking_set', many=True)
    url = serializers.SerializerMethodField()
    release_date = serializers.DateTimeField(format='%Y-%m-%d')

    class Meta:
        model = Subject
        fields = (
            'url',
            'name',
            'release_date',
            'ranking',
            'votes',
            'rating',
            'tags',
        )

    def get_url(self, obj):
        return 'https://bangumi.tv/subject/{}'.format(obj.id)