#!/bin/bash
# bg.sh name frame exposure WxHxSPP - test frame that yields to the main job: low priority, first to go if memory runs out
echo 1000 > /proc/$$/oom_score_adj; T=${T:-1500} nice -n 8 /home/user/bird-world/v2/tools/shot.sh "$@"; grep -E "Error|Killed|line [0-9]+, in" /home/user/bird-world/v2/test/$1.log | grep -v CUEW | tail -n 6; free -m | sed -n 2p
