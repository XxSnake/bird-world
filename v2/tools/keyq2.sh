#!/bin/bash
# keyq2.sh - job queue for one heavy scene at a time: takes the first line of film/keys.txt, runs it through turn.sh, goes on until film/stopkeys exists.
#   shot frames [WxHxSPP]            final-quality key frames into film/<shot>
#   test round tag shot frames WxHxSPP [VAR=value ...]   a trial into round/<round>/<tag>
# Detached from the shell, so no time limit ends it. Add lines at any time.
cd /home/user/bird-world/v2
while [ ! -e film/stopkeys ]; do
  l=$(head -n 1 film/keys.txt 2>/dev/null)
  if [ -z "$l" ]; then sleep 4; continue; fi
  sed -i 1d film/keys.txt; set -- $l
  if [ "$1" = test ]; then ./tools/turn.sh ./tools/trial.sh "${@:2}" >> film/keys.log 2>&1
  else ./tools/turn.sh ./tools/keys.sh $l >> film/keys.log 2>&1; fi
done
