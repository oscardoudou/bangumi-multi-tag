import json
from itemadapter import ItemAdapter
import os
import django

from bangumi_scraper.pipelines import BangumiScraperPipeline
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bgm.settings")
django.setup()
from subjects.models import Subject, Marking
from tags.models import Tag

class BangumiUpdateScraperPipeline(BangumiScraperPipeline):
    # def open_spider(self, spider):
    #     self.file = open('items.jl', 'w')
    #
    # def close_spider(self, spider):
    #     self.file.close()
    #
    # def process_item(self, item, spider):
    #     line = json.dumps(ItemAdapter(item).asdict()) + "\n"
    #     self.file.write(line)
    #     return item
    # inherit from BangumiScraperPipeline
    def process_item(self, item, spider):
        exporter = self._exporter_for_item(item)
        exporter.export_item(item)
        # todo update subject
        subject = Subject.objects.filter(id=item['subject_id'])
        print(subject)
        # todo update tag
        # todo update marking
        return item
