#!/bin/bash
# auto.sh - when the positions of the last flight are there: open the queue for the lake shots, and beside them give the flight its final pass
cd /home/user/bird-world/v2; echo 1000 > /proc/self/oom_score_adj
while pgrep -f "where_list.sh rise" >/dev/null; do sleep 15; done
sed -i 's/^# \(mere\|reed\|weed\) /\1 /' film/queue.txt
nice python3 tools/between.py rise 205 887 > film/between.log 2>&1
nice python3 tools/flight.py fly 200 204 > film/flight_fly2.log 2>&1
for a in 205 375 545 715; do b=$((a+169)); [ $a = 715 ] && b=887; nice python3 tools/flight.py rise $a $b > film/flight_rise_$a.log 2>&1; done
echo done > film/auto.done
