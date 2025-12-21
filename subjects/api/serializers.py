from rest_framework import serializers
from subjects.models import Subject, Marking
from usercollections.models import UserCollectionMarking, UserCollectionSubject


class MarkingSerializer(serializers.ModelSerializer):
    tag_name = serializers.ReadOnlyField(source='tag.name')

    class Meta:
        model = Marking
        fields = (
            'tag_name',
            'count',
        )

class UserCollectionMarkingSerializer(serializers.ModelSerializer):
    tag_name = serializers.ReadOnlyField(source='tag.name')
    count = serializers.SerializerMethodField()

    class Meta:
        model = UserCollectionMarking
        fields = (
            'tag_name',
            'count',
        )
    
    def get_count(self, obj):
        # User collection markings always have count=1
        return 1
        

class UserCollectionSubjectSerializer(serializers.ModelSerializer):
    collect_date = serializers.DateTimeField(format='%Y-%m-%d')

    class Meta:
        model = UserCollectionSubject
        fields = (
            'status',
            'user_rating',
            'comment',
            'collect_date',
        )

class SubjectSerializer(serializers.ModelSerializer):
    # source='marking_set' is important, otherwise it get tag.count
    tags = MarkingSerializer(source='marking_set', many=True)
    release_date = serializers.DateTimeField(format='%Y-%m-%d')

    class Meta:
        model = Subject
        fields = (
            'id',
            'name',
            'name_cn',
            'img_url',
            'release_date',
            'ranking',
            'votes',
            'rating',
            'tags',
        )

    def __init__(self, *args, **kwargs):
        # Allow dynamic tags source for user collection mode
        user_collection_mode = kwargs.pop('user_collection_mode', False)
        super().__init__(*args, **kwargs)
        
        if user_collection_mode:
            # In user collection mode,  we add 'private_tags' for user-specific tags (user_tags) source from UserCollectionMarking
            # frontend currently only use private_tags, ignore original 'tags' field
            # but we keep 'tags' as public tags (marking_set) for future use, eg highlight overlapped tags
            self.fields['private_tags'] = UserCollectionMarkingSerializer(
                source='user_tags', many=True
            )
            # there should be only one user collection , use many=true for now, but these doesn't seem to be the best way to serialize collection data
            self.fields['user_collection'] = UserCollectionSubjectSerializer(
                source='user_collection_data', many=True
            )
            # self.Meta.fields = self.Meta.fields + ('private_tags',)