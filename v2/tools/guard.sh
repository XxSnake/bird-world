#!/bin/bash
# guard.sh shot count [seconds] - returns when film/<shot> holds that many frames, or the farm is in trouble, or the time is up; says which
cd /home/user/bird-world/v2; T=$((SECONDS+${3:-7000}));bash tools/dog.sh ${3:-7000} > film/dog.out 2>&1 & d=$!
while [ $SECONDS -lt $T ]; do
  n=$(ls film/$1 2>/dev/null | grep -cE '^[0-9]{4}\.exr$'); [ "$n" -ge "$2" ] && { kill $d 2>/dev/null; echo "$(date -u +%H:%M) $1 has $n frames"; exit 0; }
  kill -0 $d 2>/dev/null || { cat film/dog.out; echo "$1 has $n frames"; exit 0; }
  sleep 15
done; cat film/dog.out; echo "$(date -u +%H:%M) time is up: $1 has $n frames"
