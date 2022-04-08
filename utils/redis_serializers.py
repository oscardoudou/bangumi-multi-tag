from django.core import serializers
from django.core.serializers.json import DjangoJSONEncoder


class DjangoModelSerializer:
    @classmethod
    def serialize(cls, instance):
        return serializers.serialize('json', [instance], cls=DjangoJSONEncoder)

    @classmethod
    def deserialize(cls, serialized_data):
        return list(serializers.deserialize('json', serialized_data))[0].object
