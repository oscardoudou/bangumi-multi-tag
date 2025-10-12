import scrapy

class UserSubjectCollection(scrapy.Item):
    subject_id = scrapy.Field()
    user_id = scrapy.Field()
    status = scrapy.Field()
    updated_at = scrapy.Field()
    rating = scrapy.Field()
    comment = scrapy.Field()
    tags = scrapy.Field()

class UserIdName(scrapy.Item):
    user_id = scrapy.Field()
    user_name = scrapy.Field()