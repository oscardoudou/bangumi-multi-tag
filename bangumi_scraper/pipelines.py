# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html
import csv
import datetime
# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
from scrapy.exporters import CsvItemExporter
import hashlib
from urllib.parse import quote

import scrapy
from scrapy.utils.defer import maybe_deferred_to_future


class BangumiScraperPipeline:
    def open_spider(self, spider):
        self.file = open('{}_{}.csv'.format(spider.name,
                                            datetime.datetime.utcnow().strftime(
                                                "%Y-%m-%dT%H:%M:%S")), 'wb')
        # quotechar default to " delimiter default to , QUOTE_NONNUMERIC means
        # integer field no quoting, other than that same as QUOTE_ALL
        self.exporter = CsvItemExporter(self.file, include_headers_line=True, quoting=csv.QUOTE_NONNUMERIC)
        self.exporter.fields_to_export = [
            # 'index_id', 'title', 'author_name', 'fav_cnt', 'created_at', 'description',
            'index_id', 'subject_id', 'subject_name', 'comment',
        ]
        self.exporter.start_exporting()

    def close_spider(self, spider):
        self.exporter.finish_exporting()
        self.file.close()

    def process_item(self, item, spider):
        self.exporter.export_item(item)
        return item



class ScreenshotPipeline:
    """Pipeline that uses Splash to render screenshot of
    every Scrapy item."""

    SPLASH_URL = "http://localhost:8050/render.png?url={}"

    async def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        url = 'https://bangumi.tv/index/{}'.format(adapter["index_id"])
        encoded_item_url = quote(url)
        screenshot_url = self.SPLASH_URL.format(encoded_item_url)
        request = scrapy.Request(screenshot_url)
        response = await maybe_deferred_to_future(spider.crawler.engine.download(request, spider))

        if response.status != 200:
            # Error happened, return item.
            return item

        # Save screenshot to file, filename will be hash of url.
        url_hash = hashlib.md5(url.encode("utf8")).hexdigest()
        filename = f"{url_hash}.png"
        with open(filename, "wb") as f:
            f.write(response.body)

        # Store filename in item.
        adapter["screenshot_filename"] = filename
        return item
