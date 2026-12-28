#!/bin/bash
# farm.sh - renders the finished shots in film/queue.txt (shot first last WxHxSPP), a dozen frames at a time, wherever frames are missing.
# A line may end in VAR=value words, which that shot's render gets as environment.
# While film/hold exists it waits, so a test can have the machine. Stop: touch film/stop
cd /home/user/bird-world/v2
while [ ! -e film/stop ]; do
  if [ -e film/hold ]; then rm -f film/busy; sleep 3; continue; fi
  job=$(python3 -I - <<'P'
import os
for l in open('/home/user/bird-world/v2/film/queue.txt'):
    q=l.split()
    if len(q)<4 or q[0][0]=='#': continue
    s,a,b,r=q[0],int(q[1]),int(q[2]),q[3];n=80 if s in('flya','fly','rise') else 24;g='GATHER=1' in q;m=[f for f in range(a,b+1) if not os.path.exists(f'/home/user/bird-world/v2/film/{s}/{f:04d}.exr') and not(g and os.path.exists(f'/home/user/bird-world/v2/film/{s}/raw/{f:04d}.exr'))]
    if m: print(s,','.join(str(f) for f in m[:n] if f<m[0]+n)+',',r,*q[4:],f'FIRST={a}',f'LAST={b}');break
    if g and any(not os.path.exists(f'/home/user/bird-world/v2/film/{s}/{f:04d}.exr') for f in range(a,b+1)): print('FIN',s,a,b);break
P
)
  if [ -z "$job" ]; then rm -f film/busy; sleep 20; continue; fi
  set -- $job; if [ $1 = FIN ]; then nice -n 5 python3 tools/finish.py $2 $3 $4 >> film/farm.log 2>&1; sleep 5; continue; fi
  touch film/busy; echo "$(date +%H:%M:%S) $1 $2" >> film/farm.log
  # each long shot is drawn from one frozen copy of the scene code, so that work on other shots cannot shift anything between two batches; the three parts of the finale share theirs
  C=$1; case $1 in fly|flya|rise) C=fin;; esac
  [ -d code/$C ] || { mkdir -p code/$C; cp scene/*.py code/$C/; sed -i "s#/home/user/bird-world/v2/scene#/home/user/bird-world/v2/code/$C#" code/$C/*.py; }
  if [[ " ${@:4} " == *" GATHER=1 "* ]]; then                                                       # few samples a frame, laid together over nine frames afterwards (tools/finish.py)
    (cd code/$C; echo 100 > /proc/self/oom_score_adj; nice -n 3 env ${@:4} SPACE=1 python3 film.py $1 $2 ../../film/$1/raw $3 2>&1 | grep -E "^frame|Error|line [0-9]" >> ../../film/farm.log)
    F0=$(echo ${@:4} | tr ' ' '\n' | sed -n 's/^FIRST=//p'); L0=$(echo ${@:4} | tr ' ' '\n' | sed -n 's/^LAST=//p')
    nice -n 5 python3 tools/finish.py $1 $F0 $L0 >> film/farm.log 2>&1; rm -f film/busy; continue
  fi
  (cd code/$C; echo 100 > /proc/self/oom_score_adj; nice -n 3 env ${@:4} python3 film.py $1 $2 ../../film/$1 $3 2>&1 | grep -E "^frame|Error|line [0-9]" >> ../../film/farm.log)
  L=$(cd film; for f in $(echo $2 | tr "," " "); do echo $1/$(printf %04d $f).exr; done | xargs -r ls 2>/dev/null)
  if grep -q '"town"' film/$1/fog.json 2>/dev/null; then (cd film; echo $L | xargs -r nice -n 10 python3 ../tools/settle.py) >> film/farm.log 2>&1       # the mist goes in for good, the positions go
  else
    (cd film; echo $L | xargs -r python3 ../tools/pack.py) >> film/farm.log 2>&1
    [ -e film/$1/fog.json ] && (cd film; echo $L | xargs -r python3 ../tools/fogbake.py) >> film/farm.log 2>&1
  fi
  rm -f film/busy
done
