import logging

from tags.models import Tag
from utils.cache import TAG_CAT_PREFIX_PATTERN, TAG_CAT_PATTERN
from utils.redis_helpers import RedisHelper

logger = logging.getLogger(__name__)
class TagService(object):

    @classmethod
    def get_cached_tags(cls, queryset, cat, prefix):
        logger.info('this is get_cached_tags')
        if prefix:
            key = TAG_CAT_PREFIX_PATTERN.format(cat, prefix)
        else:
            key = TAG_CAT_PATTERN.format(cat)
        return RedisHelper.load_objects(key, queryset)

    # @classmethod
    # def push_tag_to_cache(cls, tag):
    #     logger.info('this is start of push_tag_to_cache')
    #     prefix_length_to_cache = min(len(tag.name), 5)
    #     prefixes = [tag.name[:(i+1)] for i in range(prefix_length_to_cache)]
    #     for prefix in prefixes:
    #         key = TAG_CAT_PREFIX_PATTERN.format(tag.get_cat_display(), prefix)
    #         queryset = Tag.objects.filter(cat=tag.get_cat_display(), name__contains=prefix).order_by('-count')
    #         RedisHelper.push_object(key, tag, queryset)
    #     logger.info('this is end of push_tag_to_cache')