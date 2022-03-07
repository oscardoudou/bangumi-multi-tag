# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html

# useful for handling different item types with a single interface
from bangumi_scraper.settings import FIELDS_TO_EXPORT
from itemadapter import ItemAdapter
from scrapy.exporters import CsvItemExporter
from scrapy.utils.defer import maybe_deferred_to_future
from urllib.parse import quote
import csv
import datetime
import hashlib
import scrapy


class BangumiScraperPipeline:
    def open_spider(self, spider):
        self.item_to_exporter = {}

    def close_spider(self, spider):
        for exporter, csv_file in self.item_to_exporter.values():
            exporter.finish_exporting()
            csv_file.close()

    def _exporter_for_item(self, item):
        if item.__class__.__name__ not in self.item_to_exporter:
            csv_file = open('{}_{}.csv'.format(item.__class__.__name__, datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S")), 'wb')
            # quotechar default to " delimiter default to , QUOTE_NONNUMERIC means
            # integer field no quoting, other than that same as QUOTE_ALL
            exporter = CsvItemExporter(csv_file, include_headers_line=True, quoting=csv.QUOTE_NONNUMERIC)
            exporter.fields_to_export = FIELDS_TO_EXPORT[item.__class__.__name__]
            exporter.start_exporting()
            self.item_to_exporter[item.__class__.__name__] = (exporter, csv_file)
        return self.item_to_exporter[item.__class__.__name__][0]

    def process_item(self, item, spider):
        exporter = self._exporter_for_item(item)
        exporter.export_item(item)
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
