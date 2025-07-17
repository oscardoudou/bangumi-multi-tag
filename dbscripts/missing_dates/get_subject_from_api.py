import csv
import json
import os
import sys

import requests

headers = {
    'accept': 'application/json',
    # 'Authorization': 'Bearer EyIrfBlTExG6NiEw06wVmBgPlYx8k1HLI6aAntCi',
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/98.0.4758.102 Safari/537.36",
}


def get_api_response(id):
    response = requests.get('https://api.bgm.tv/v0/subjects/{}'.format(id),
                            headers=headers)
    print(response.text)
    resp_json = json.loads(response.text)
    return resp_json

id_missing_date_csv_path = sys.argv[1]
output_json_path = 'api_subjects_' + os.path.splitext(os.path.basename(id_missing_date_csv_path))[0] + '.json'
with open(id_missing_date_csv_path, 'r') as f1, open(output_json_path, 'w') as f2:
    for line in f1:
        subject_id = line.rstrip('\n')
        json.dump(get_api_response(subject_id), f2, ensure_ascii=False)
        f2.write('\n')