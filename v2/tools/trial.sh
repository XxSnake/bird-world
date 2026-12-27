#!/bin/bash
# trial.sh round tag shot frames WxHxSPP [VAR=value ...] - a trial render with other settings into round/<round>/<tag>
cd /home/user/bird-world/v2/scene; o=../round/$1/$2; mkdir -p $o; echo "$(date +%H:%M:%S) trial $*"
env "${@:6}" python3 film.py $3 $4 $o $5 2>&1 | grep -E "^frame|Error|line [0-9]" | tail -n 3
echo "TRIAL $1 $2 done $(date +%H:%M)"
