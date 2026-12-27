import sys
from PIL import Image
out=sys.argv[1]; c=int(sys.argv[2]); fs=sys.argv[3:]; ims=[Image.open(f).convert('RGB') for f in fs]; w,h=ims[0].size
W=min(w,1900//c); H=h*W//w; S=Image.new('RGB',(W*c+4*(c-1),(H+4)*((len(ims)+c-1)//c)))
for i,m in enumerate(ims): S.paste(m.resize((W,H),Image.LANCZOS),(i%c*(W+4),i//c*(H+4)))
S.save(out,quality=92)
