function generateQueryPayload(){
    local bgmid=$1
    cat <<EOF
    {
      "query": {
        "match": {
          "bgmid": $bgmid
        }
      }
    }
EOF
}
function search(){
    local cnt_expected=$1
    local bgmid=$2
    curl -XGET -sS "localhost:9200/_search?pretty&size=$cnt_expected" -H 'Content-Type: application/json' \
    -d "$(generateQueryPayload $bgmid)" |
    jq '.hits.hits[]._source' |
    # get separated json into an array(valid json format)
    jq -s .
}

function findDiscrepancy(){
    local cnt_expected=$1
    local bgmid=$2
    local sub_json_path="$3"
    diff -by  \
    <(search $cnt_expected $bgmid) \
    <(jq '.dialogues[] += {bgmid: .bgmid} | .dialogues[]' "$sub_json_path"/* |
    # notice we provide a folder_path/*, it will expand to all jsons with respect to the order they have been iterated, which happens to match the documents returned order from es(insert order I assume)
    # to avoid unnecessary [] in between, we change to extract the array elements with .dialogues[] then regroup them into an single json array using jq -s .
     jq -s .) |
    grep -E '[<>|]'
}

prefix_folder="$1"
target_folder="$2"
count=0
log_file="load_sub_json_to_es_$(date "+%F-%T").log"
# delete index
curl -XDELETE -H 'Content-Type: application/json' localhost:9200/test1
# create empty index
curl -XPUT -H 'Content-Type: application/json' localhost:9200/test1
echo

for f in "${prefix_folder}/${target_folder}"/* ; do
    total_cnt_expected_insert=0
    bgmid=0
    dialogue_in_this_folder_failed_to_insert=false
    # delete any remaining _bulk.json that won't be deleted if process interrupted
    [ -e "$f"/json/*_bulk.json ] && rm "$f"/json/*_bulk.json

    for j in "$f"/json/*; do
        echo "$j" | tee -a "$log_file"
        bulk_json="${j%.*}_bulk.json"
        bgmid=$(jq -r '.bgmid' "$j")
        echo $bgmid | tee -a "$log_file"

        # add key/value from parent to array using += and output in compact mode
        jq -c -r ".dialogues[] += {bgmid: .bgmid} | .dialogues[]" "$j" |
        # remove double quote inside double qutoes
        sed 's/\\\"/ /g' |
        # remove occurrences of \\N \N \, case insensitive
        sed 's/\\\\N/ /gI'| sed 's/\\N/ /gI' | sed 's/\\/ /g' |
        # add index header to make json able to be ingest by es
        while read line; do
            echo '{"index":{}}' >> "$bulk_json"
            echo "$line" >> "$bulk_json"
        done

        cnt_before=$(curl -XGET -sS 'http://localhost:9200/test1/_doc/_count' | jq '.count')
        cnt_expected_insert=$(cat "$j" | jq '.dialogues | length')
        total_cnt_expected_insert=$((total_cnt_expected_insert+cnt_expected_insert))
        cnt_expected=$((cnt_before + cnt_expected_insert))

        # bulk load all dialogues' json to es
        curl -XPOST -sS -H 'Content-Type: application/json' localhost:9200/test1/_doc/_bulk --data-binary @"${bulk_json}" > /dev/null
        # give es some time, otherwise count api won't return correct number
        sleep 1
        cnt_after=$(curl -XGET -sS 'http://localhost:9200/test1/_doc/_count' | jq '.count')

        if [ $cnt_after -ne $cnt_expected ]; then
            echo "$((cnt_expected-cnt_after)) failed to insert" | tee -a "$log_file"
            dialogue_in_this_folder_failed_to_insert=true
        fi
        # remove bulk json avoid it presents in for loop next time
        rm "$bulk_json"
    done

    # show discrepancy only count not match
    if [ $dialogue_in_this_folder_failed_to_insert == 'true' ]; then
        #visualize the dialogues fail to insert
        findDiscrepancy $total_cnt_expected_insert $bgmid "$f"/json | tee -a "$log_file"
    fi

#    count=$((count+1))
#    if [ $count -eq 5 ]; then
#        exit
#    fi
done

