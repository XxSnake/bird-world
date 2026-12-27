#!/bin/bash
# multi.sh WxHxSPP shot:frames:exposure ... - test frames of several shots one after another, through the digital camera
q=$1; shift; for a in "$@"; do IFS=: read s f e <<< "$a"; echo "== $s"; /home/user/bird-world/v2/tools/bg2.sh $s $f $q $e; done; echo ALLDONE
