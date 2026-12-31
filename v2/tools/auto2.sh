#!/bin/bash
# auto2.sh - when the flight has had its last pass the whole machine belongs to the large scenes
cd /home/user/bird-world/v2; while [ ! -e film/auto.done ]; do sleep 20; done
sed -i 's/^# \(perch\|leaf\|roof\|cloth\|street\|coda\) /\1 /' film/queue.txt
