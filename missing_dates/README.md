update missing dates of subject
========
1. get nsfw and normal subject id into csv
```sql
bgm=> \copy (select id from subjects_subject where release_date is null) to 'subject_ids_missing_date.csv';
```
for some reason \copy works, COPY doesn’t work

```
\COPY (select * from some_table) TO '/tmp/some_file.csv' (format CSV);
```

2. get subject's json from bangumi api by `python get_subject_from_api.py csv_path`
3. get update sql based on json from step `python update_subject_dates.py api_subjects_normal_p1.json`
4. run the update sql file one by one
```sql
bgm=> begin;
bgm=> select count(*) verify
bgm=> \i missing_dates/nsfw_update.sql
bgm=> select count(*) verify, make sure the difference reflect the update stmt number in sql file
bgm=> commit;
check out the web app to verify the front end result update
```
for p1_update.sql

only 6721 get updated, while there are 6730 subjects

export the ids that get updated to `p1_updated_subject_ids.txt`(similar as step 1) 

then compare with the id present in update.sql

```bash
YZs-MacBook-Pro:missing_dates yz(master *)$ diff -by <(cat api_subjects_normal_p1_update.sql| sed -E 's/^.*=\ (.*);$/\1/g' | sort ) <(cat ../p1_updated_subject_ids.txt | sort) | grep -E '[<>|]'
129985							      <
137302							      <
162265							      <
175728							      <
175729							      <
267744							      <
301383							      <
303386							      <
322862							      <
```

for some reason, I can control which one of the 6730 will be untouched