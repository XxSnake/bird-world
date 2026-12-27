#!/bin/bash
# keyq.sh - key-frame queue: takes the first line of film/keys.txt ("shot frames [WxHxSPP]"), renders it through turn.sh, goes on until film/stopkeys exists.
# Detached from the shell, so no time limit ends it. Add lines at any time.
cd /home/user/bird-world/v2
while [ ! -e film/stopkeys ]; do
  l=$(head -n 1 film/keys.txt 2>/dev/null)
  if [ -z "$l" ]; then sleep 4; continue; fi
  sed -i 1d film/keys.txt; ./tools/turn.sh ./tools/keys.sh $l >> film/keys.log 2>&1
done
