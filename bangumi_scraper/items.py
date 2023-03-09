# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class BangumiScraperItem(scrapy.Item):
    # define the fields for your item here like:
    # name = scrapy.Field()
    pass


class Index(scrapy.Item):
    index_id = scrapy.Field()
    title = scrapy.Field()
    author_name = scrapy.Field()
    fav_cnt = scrapy.Field()
    created_at = scrapy.Field()
    description = scrapy.Field()


class IndexSubject(scrapy.Item):
    index_id = scrapy.Field()
    subject_id = scrapy.Field()
    subject_name = scrapy.Field()
    comment = scrapy.Field()


class SubjectTagRecord(scrapy.Item):
    subject_id = scrapy.Field()
    subject_type_id = scrapy.Field()
    name = scrapy.Field()
    name_cn = scrapy.Field()
    date = scrapy.Field()
    tag = scrapy.Field()
    rating = scrapy.Field()
    votes = scrapy.Field()
    ranking = scrapy.Field()
    img_url = scrapy.Field()
    nsfw = scrapy.Field()


class UserSubjectCollection(scrapy.Item):
    subject_id = scrapy.Field()
    user_id = scrapy.Field()
    status = scrapy.Field()
    updated_at = scrapy.Field()
    comment = scrapy.Field()
    tags = scrapy.Field()

class UserIdName(scrapy.Item):
    user_id = scrapy.Field()
    user_name = scrapy.Field()