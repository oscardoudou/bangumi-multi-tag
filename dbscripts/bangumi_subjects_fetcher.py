import requests
import time
from bangumi_scraper.settings import HEADERS 
# deal with  Apps aren't loaded yet. Error
import os
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bgm.settings")
django.setup()

from cron.tasks import update_task

API_URL = "https://api.bgm.tv/v0/subjects"
# Type order: anime(2), game(4), book(1), real(6), music(3)
TYPE_ORDER = [2, 4, 1, 6, 3]
START_YEAR = 2023
END_YEAR = 2025
START_MONTH = 1
END_MONTH = 12
PAGE_SIZE = 30

# Set to True for dry run (only print first subject id per call), False to actually call update_task
DRY_RUN = False

headers = HEADERS

def fetch_first_page(subject_type, year, month):
    params = {
        "type": subject_type,
        "sort": "date",
        "year": year,
        "month": month,
        "limit": PAGE_SIZE,
        "offset": 0
    }
    resp = requests.get(API_URL, params=params, headers=headers)
    if resp.status_code != 200:
        print(f"Failed to fetch: {resp.status_code} for type={subject_type}, year={year}, month={month}, offset=0")
        return None
    data = resp.json()
    subjects = data.get("data", [])
    if not subjects:
        print(f"No subjects for type={subject_type}, year={year}, month={month}")
        return None
    # Find first non-nsfw subject
    for subject in subjects:
        if not subject.get("nsfw", False):
            sid = subject.get("id")
            if sid is not None:
                print(f"First subject id for type={subject_type}, year={year}, month={month}: {sid}")
                update_task.delay(sid, False)
                return sid
    print(f"No non-nsfw subjects for type={subject_type}, year={year}, month={month}")
    return None

def fetch_all_subject_ids(subject_type, year, month):
    total = None
    retrieved = 0
    ids = []
    offset = 0
    while total is None or retrieved < total:
        params = {
            "type": subject_type,
            "sort": "date",
            "year": year,
            "month": month,
            "limit": PAGE_SIZE,
            "offset": offset
        }
        resp = requests.get(API_URL, params=params, headers=headers)
        if resp.status_code != 200:
            print(f"Failed to fetch: {resp.status_code} for type={subject_type}, year={year}, month={month}, offset={offset}")
            break
        data = resp.json()
        if total is None:
            total = data.get("total", 0)
        subjects = data.get("data", [])
        for subject in subjects:
            # Sanity check for nsfw
            if not subject.get("nsfw", False):
                sid = subject.get("id")
                if sid is not None:
                    update_task.delay(sid, False)
                    ids.append(sid)
        retrieved += len(subjects)
        print(f"Fetched {retrieved}/{total} for type={subject_type}, year={year}, month={month}")
        if len(subjects) < PAGE_SIZE:
            break  # No more data
        offset += PAGE_SIZE
        time.sleep(0.5)  # Be nice to the API
    return ids

if __name__ == "__main__":
    print("Headers: ", headers)
    for subject_type in TYPE_ORDER:
        for year in range(START_YEAR, END_YEAR + 1):
            for month in range(1, END_MONTH + 1):
                # Only process up to 2025-12
                if year == END_YEAR and month > END_MONTH:
                    break
                print(f"Processing type={subject_type}, year={year}, month={month}")
                if DRY_RUN:
                    fetch_first_page(subject_type, year, month)
                else:
                    fetch_all_subject_ids(subject_type, year, month) 