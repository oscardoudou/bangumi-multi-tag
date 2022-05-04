#!/bin/bash
# get timeline html in a way coud display actual timeline part on top, 
# so that using preview I can quickly see the difference by switch the file
for i in {1..3}; do 
    curl -sS 'https://bangumi.tv/timeline?type=subject' | sed -n '/.*Header.*今天.*/,$p' > timeline_${i}.html
    sleep 60
done


