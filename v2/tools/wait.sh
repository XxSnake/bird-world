#!/bin/bash
# wait.sh <shot> <count> [seconds] - return when film/<shot> holds that many frames, or after the time
cd /home/user/bird-world/v2; T=$((SECONDS+${3:-560})); c(){ ls film/$1 2>/dev/null | grep -c '^[0-9]*\.exr'; }
while [ $SECONDS -lt $T ] && [ $(c $1) -lt $2 ]; do sleep 8; done
echo "$(date -u +%H:%M) $1 $(c $1) | m03b $(c ../making/r/m03b) m03a $(c ../making/r/m03a) m05 $(c ../making/r/m05) | free $(awk '/MemAvail/{print int($2/1e6)}' /proc/meminfo) GB, disk $(df -h /home | awk 'END{print $4}')"
