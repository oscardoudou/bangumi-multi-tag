# in order to find cron folder, so set dbscripts/..(project root) as path
import sys
import os
from time import sleep

sys.path.append(os.path.dirname(sys.path[0]))
# below 3 line is required bc update task require Tag models
# otherwise you get error:  Apps aren't loaded yet.
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bgm.settings")
django.setup()

from cron.tasks import update_task

subject_ids_txt = sys.argv[1]

with open(subject_ids_txt, 'r') as f1:
    for line in f1:
        subject_id = line.rstrip('\n')
        # require this subject is indeed not nsfw, otherwise you will overwrite
        # the nsfw value of a nsfw subject to True, causing that non-nsfw subject
        # starting to automatically update itself, which is not desirable
        update_task.delay(subject_id, False)
        sleep(10)
