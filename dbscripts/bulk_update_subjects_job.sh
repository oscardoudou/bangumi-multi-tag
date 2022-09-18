#!/bin/bash
function copyIdToFile(){
    local YEAR_MONTH=$1
    local SUBJECT_IDS_FILE="$2"
    cat <<EOF
\copy (
        select id from subjects_subject
        where not nsfw
        and to_char(release_date, 'YYYY-MM') = '$YEAR_MONTH'
        order by release_date desc nulls last
) to $SUBJECT_IDS_FILE
EOF
}

YEAR_MONTH=$1
TIMESTAMP=$(date "+%F-%T")
SUBJECT_IDS_FILE="subject_from_${YEAR_MONTH}_for_update_task_${TIMESTAMP}.txt"
#echo $(copyIdToFile $YEAR_MONTH $SUBJECT_IDS_FILE)
# copy subject_id to txt file
psql -d bgm -c "$(copyIdToFile $YEAR_MONTH $SUBJECT_IDS_FILE)"
# run update_task in python for all subject_id in txt file
python update_outdated_non_nsfw.py $SUBJECT_IDS_FILE