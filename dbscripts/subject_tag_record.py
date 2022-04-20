import django, os, sys, csv
# todo require vagrant env
sys.path.append(os.path.dirname(sys.path[0]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bgm.settings")
django.setup()
from record2db import convert

# todo rename spider pipeline generated file to import.csv
with open('../import.csv', 'r') as f:
    # quoting param means only non-numeric values in csv are treated as string
    # ,which prevent DictReader interpret numeric as string, unfortunately as
    # it supports float, even int value would be treated as float temporarily
    reader = csv.DictReader(f, quoting=csv.QUOTE_NONNUMERIC, delimiter=',')
    for line in reader:
        convert(line)


