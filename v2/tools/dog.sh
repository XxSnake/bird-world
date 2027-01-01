#!/bin/bash
# dog.sh [seconds] - returns as soon as the farm writes an error, its batch ends without a frame, or the memory killer struck; otherwise after the time
cd /home/user/bird-world/v2; n=$(wc -l < film/farm.log); T=$((SECONDS+${1:-7000}))
while [ $SECONDS -lt $T ]; do
  e=$(tail -n +$((n+1)) film/farm.log | grep -v "CUEW" | grep -E "Error|Killed|MemoryError" | tail -n 1); [ -n "$e" ] && { echo "$(date -u +%H:%M) FARM ERROR: $e"; tail -n 6 film/farm.log; exit 0; }
  b=$(tail -n +$((n+1)) film/farm.log | grep -E "^(frame|[0-9:]{8} )" | tail -n 2 | grep -cE "^[0-9:]{8} "); [ "$b" = 2 ] && { echo "$(date -u +%H:%M) a batch ended without a frame"; tail -n 4 film/farm.log; exit 0; }
  pgrep -f "farm.sh" >/dev/null || { echo "farm is gone"; exit 0; }
  sleep 15
done; echo "$(date -u +%H:%M) no trouble; $(tail -n 1 film/farm.log); disk $(df -h / | awk 'END{print $4}')"
