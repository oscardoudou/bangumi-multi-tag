# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html
import datetime
import json
# useful for handling different item types with a single interface
from itemadapter import ItemAdapter

import hashlib
from urllib.parse import quote

import scrapy
from scrapy.utils.defer import maybe_deferred_to_future


class BangumiScraperPipeline:
    def open_spider(self, spider):
        self.file = open('{}_{}.jl'.format(spider.name, datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S")), 'wb')

    def close_spider(self, spider):
        self.file.close()

    def process_item(self, item, spider):
        line = json.dumps(ItemAdapter(item).asdict(), ensure_ascii=False) + "\n"
        # bc ^ file is opened for writing in byte mode, so has to encode,
        # if open in `w` mode, encoding and convert to byte is not needed
        # Honestly I don't know what I am doing
        self.file.write(bytes(line.encode('utf-8')))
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
