"""contact sheet of rendered frames: contact.py out.jpg cols width dir [first last]"""
import sys,glob,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from view import *
from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor
out,c,W,d=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
fs=sorted(glob.glob(d+'/*.rgb16f'))
if len(sys.argv)>6: fs=[f for f in fs if int(sys.argv[5])<=int(os.path.basename(f)[:5])<=int(sys.argv[6])]
def one(f):
    a=(tm(load(f))*255+.5).astype('u1'); im=Image.fromarray(a); im=im.resize((W,W*im.height//im.width),Image.LANCZOS)
    ImageDraw.Draw(im).text((5,3),f'{int(os.path.basename(f)[:5])/24:.2f}',fill=(255,60,60)); return im
with ThreadPoolExecutor(4) as e: ims=list(e.map(one,fs))
H=ims[0].height; S=Image.new('RGB',(c*W,H*((len(ims)+c-1)//c)))
for i,m in enumerate(ims): S.paste(m,(i%c*W,i//c*H))
S.save(out,quality=90)
