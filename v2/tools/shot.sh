#!/bin/bash
# shot.sh name frame exposure [WxHxSPP] - one test frame, developed; fails loudly
cd /home/user/bird-world/v2/scene; rm -rf ../test/$1; rm -f ../test/$1.jpg; timeout ${T:-280} python3 film.py $1 $2 ../test/$1 ${4:-960x540x32} > ../test/$1.log 2>&1; grep -E "^frame|^built|Error|line [0-9]|^trees|^shore|^cars|peak|^buildings" ../test/$1.log | tail -n 12; f=../test/$1/$(printf %04d $2).exr; [ -f $f ] && python3 ../tools/devel.py $f ../test/$1.jpg ${3:-1}
