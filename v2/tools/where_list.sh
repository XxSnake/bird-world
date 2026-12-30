#!/bin/bash
# where_list.sh shot code "f,f,f," - like where.sh, for the frames named
cd /home/user/bird-world/v2; s=$1; O=film/${s}_where; mkdir -p $O film/$s/pos; L=$(for f in $(echo $3 | tr , ' '); do [ -f film/$s/pos/$(printf %04d $f).npz ] || printf "$f,"; done); [ -z "$L" ] && exit 0
eval "$(sed -n "/^( cd code/,\$p" tools/where.sh)"
