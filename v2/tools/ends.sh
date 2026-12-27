#!/bin/bash
# ends.sh round shot out.jpg - develop a shot's preview frames and lay them out in pairs
cd /home/user/bird-world/v2; python3 tools/rounddev.py $1 $2; python3 - $1 $2 $3 <<'P'
import cv2,numpy as np,glob,sys
F=sorted(glob.glob(f'round/{sys.argv[1]}/dev/{sys.argv[2]}/*.png'));I=[cv2.resize(cv2.imread(f),(960,540),interpolation=cv2.INTER_AREA) for f in F];I+=[I[-1]]*(len(I)%2)
cv2.imwrite(sys.argv[3],np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]),[1,90]);print(F)
P
