#!/bin/bash
# keys.sh shot frames [WxHxSPP] - final-quality key frames of a shot, straight into film/<shot> (use through turn.sh)
cd /home/user/bird-world/v2; R=${3:-1280x720x24}; echo "$(date +%H:%M:%S) keys $1 $2"
(cd scene; python3 film.py $1 $2 ../film/$1 $R 2>&1 | grep -E "^frame|Error|line [0-9]" | tail -n 2)
(cd film; for f in ${2//,/ }; do echo $1/$(printf %04d $((10#$f))).exr; done | xargs -r ls 2>/dev/null | xargs -r python3 ../tools/pack.py) > /dev/null 2>&1
[ -e film/$1/fog.json ] && (cd film; for f in ${2//,/ }; do echo $1/$(printf %04d $((10#$f))).exr; done | xargs -r ls 2>/dev/null | xargs -r python3 ../tools/fogbake.py)
echo "KEYS $1 done $(date +%H:%M)"
