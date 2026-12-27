"""sheet.py dir out.jpg - lay out a folder of frames in pairs"""
import cv2,numpy as np,glob,sys
I=[cv2.resize(cv2.imread(f),(960,540),interpolation=cv2.INTER_AREA) for f in sorted(glob.glob(sys.argv[1]+'/*.png'))];I+=[I[-1]]*(len(I)%2);cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]),[1,90])
