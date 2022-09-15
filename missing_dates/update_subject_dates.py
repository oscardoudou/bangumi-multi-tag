import json
import sys
import os
sys.path.append(os.path.dirname(sys.path[0]))
from bangumi_scraper.utils import extractDate

json_path = sys.argv[1]
output_update_sql_path = os.path.splitext(os.path.basename(json_path))[0] + '_update.sql'
with open(json_path, 'r') as f1, open(output_update_sql_path, 'w') as f2:
    for line in f1:
        data = json.loads(line)
        if 'id' not in data:
            continue
        subject_id = data['id']
        canonical_date = data['date']
        # print(canonical_date)
        # print(data['infobox'])
        if not canonical_date:
            # make sure first round focus on 开始
            for kv in data['infobox']:
                if '开始' in kv['key']:
                    if '未' in kv['value']:
                        continue
                    canonical_date = kv['value']
                    break
            # if still 开始, then less popular date field kick in
            if not canonical_date:
                for kv in data['infobox']:
                    if (kv['key'].startswith('发') and '日' in kv['key']) or (kv['key'].startswith('販') and '日' in kv['key']) or (kv['key'].startswith('上') and ('日' in kv['key'] or '时' in kv['key'])):
                        if '未' in kv['value']:
                            continue
                        canonical_date = kv['value']
                        break
        # print(canonical_date is None)
        try:
            extractedDate = extractDate(canonical_date)
            # if not extractedDate:
            #     canonical_date = [kv['key'] for kv in data['infobox']]
            #     print('{}: {}'.format(subject_id, '|'.join(canonical_date)))
            # else:
            #     print('{}: {}'.format(subject_id, extractedDate))
            # print('{}: {}|{}'.format(subject_id, canonical_date, extractedDate))
            if extractedDate:
                update_stmt = "update subjects_subject set release_date = '{}' where id = {};".format(extractedDate, subject_id)
                print('{}: {}'.format(subject_id, update_stmt))
                f2.write(update_stmt)
                f2.write('\n')
            else:
                print('{}: {}'.format(subject_id, canonical_date))
        except:
            print('{}: {}'.format(subject_id, canonical_date))


