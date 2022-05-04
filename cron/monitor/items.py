import scrapy


class TimelineSnapshot(scrapy.Item):
    timelines = scrapy.Field()
    actions = scrapy.Field()
    timestamps = scrapy.Field()
    platforms = scrapy.Field()


