import django, os, sys, csv
# todo require vagrant env
from subjects.models import Subject, Marking
from tags.models import Tag
from testing.testcases import TestCase

sys.path.append(os.path.dirname(sys.path[0]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bgm.settings")
django.setup()
from record2db import convert

# todo rename spider pipeline generated file to import.csv
class DbscriptsTest(TestCase):
    def test_record2db(self):
        with open('test-import.csv', 'r') as f:
            # quoting param means only non-numeric values in csv are treated as string
            # ,which prevent DictReader interpret numeric as string, unfortunately as
            # it supports float, even int value would be treated as float temporarily
            reader = csv.DictReader(f, quoting=csv.QUOTE_NONNUMERIC, delimiter=',')
            for line in reader:
                convert(line)

        subjects = Subject.objects.all().order_by('id')
        for i in range(len(subjects)):
            self.assertEqual(subjects[i].name, 'subject{}'.format(i))
            self.assertEqual(subjects[i].name_cn, '条目{}'.format(i))
            self.assertEqual(subjects[i].img_url,
                             'https://img_url.{}'.format(i))

        tags = Tag.objects.all().order_by('id')
        for i in range(len(tags)):
            self.assertEqual(tags[i].name, 'tag{}'.format(i))
            self.assertEqual(tags[i].count, len(tags) - i)
            self.assertEqual(Marking.objects.get(subject=subjects[len(subjects)-1], tag=tags[i]).count, len(subjects) * (len(subjects)-i))





