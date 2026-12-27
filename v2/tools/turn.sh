#!/bin/bash
# turn.sh command... - hold the farm, wait until its current dozen is done, run the command, let the farm go on
cd /home/user/bird-world/v2; touch film/hold; while [ -e film/busy ]; do sleep 2; done; "$@"; rm -f film/hold
