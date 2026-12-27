"""Paint the Bai wall panels, gable flowers and shop signs (all original, procedural brushwork)."""
import numpy as np,struct,os,sys,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); F=os.environ.get('FONTS','/tmp/claude-0/s/765087100334/scratchpad/dl/fonts')
from fontTools.ttLib import TTFont
def font(n,size):
    out=f'{R}/assets/fonts/{n}.ttf'
    if not os.path.exists(out):
        t=TTFont(f'{F}/{n}/package/files/{n}-chinese-simplified-400-normal.woff'); t.flavor=None; t.save(out)
    return ImageFont.truetype(out,size)
rng=np.random.default_rng(11)
PW,PH=448,336; WALL=(228,226,220); INK=(46,48,54); BLUE=(58,86,132)
def noise(w,h,s):
    a=rng.random((max(2,h//s+2),max(2,w//s+2))).astype('f4'); return np.asarray(Image.fromarray(a).resize((w,h),Image.BICUBIC))
def paper():
    n=noise(PW,PH,40)*.5+noise(PW,PH,9)*.3+noise(PW,PH,3)*.2; a=np.array(WALL,'f4')*(0.955+.07*n[...,None]); return Image.fromarray(a.clip(0,255).astype('u1'))
def stroke(d,p,w,c):
    p=[tuple(q) for q in p]
    for i in range(len(p)-1):
        ww=max(1,int(w(i/(len(p)-1)))) if callable(w) else w; d.line([p[i],p[i+1]],fill=c,width=ww); r=ww/2; d.ellipse([p[i+1][0]-r,p[i+1][1]-r,p[i+1][0]+r,p[i+1][1]+r],fill=c)
def frame(im,style=0):
    d=ImageDraw.Draw(im); m=16
    d.rectangle([4,4,PW-5,PH-5],outline=(96,102,112),width=5); d.rectangle([m,m,PW-m-1,PH-m-1],outline=BLUE,width=5); d.rectangle([m+9,m+9,PW-m-10,PH-m-10],outline=INK,width=2)
    for (x,y,sx,sy) in [(m,m,1,1),(PW-m,m,-1,1),(m,PH-m,1,-1),(PW-m,PH-m,-1,-1)]:
        for k in range(3):
            o=12+k*11; stroke(d,[(x+sx*o,y+sy*(12+0)),(x+sx*o,y+sy*o),(x+sx*12,y+sy*o)],3,BLUE if k%2 else INK)
def landscape(seed):
    r=np.random.default_rng(seed); im=paper(); a=np.asarray(im).astype('f4')
    for L in range(4):
        x=np.arange(PW); base=PH*(.40+.13*L); y=base+sum(r.uniform(8,34)/(k+1)*np.sin(x/PW*2*math.pi*(k*.9+r.uniform(.5,1.1))+r.uniform(0,7)) for k in range(6))-r.uniform(20,70)*np.exp(-((x-r.uniform(.2,.8)*PW)/r.uniform(30,80))**2)
        yy=np.arange(PH)[:,None]; depth=(yy-y[None]); k=np.where(depth>0,np.exp(-depth/r.uniform(26,60)),0)*(.32+.17*L)*(.65+.5*noise(PW,PH,7)); a=a*(1-k[...,None])+np.array(INK,'f4')*k[...,None]
    im=Image.fromarray(a.clip(0,255).astype('u1')); d=ImageDraw.Draw(im)
    x=r.uniform(.15,.8)*PW; y0=PH*.8
    for t in range(3):
        bx=x+r.uniform(-30,60); stroke(d,[(bx,y0),(bx+r.uniform(-6,6),y0-34),(bx+r.uniform(-14,14),y0-62)],lambda s:5-3*s,INK)
        for k in range(16): cx,cy=bx+r.normal(0,20),y0-55+r.normal(0,11); d.ellipse([cx-8,cy-3,cx+8,cy+3],fill=(60,66,70))
    px=r.uniform(.3,.7)*PW; d.arc([px-22,PH*.62,px+22,PH*.62+14],10,170,fill=INK,width=3); frame(im); return im
def plum(seed,kind):
    r=np.random.default_rng(seed); im=paper(); d=ImageDraw.Draw(im)
    def branch(x,y,a,l,w,dep):
        p=[(x,y)]
        for i in range(8): a+=r.normal(0,.2); x+=math.cos(a)*l/8; y-=math.sin(a)*l/8; p.append((x,y))
        stroke(d,p,lambda s:w*(1-.6*s),INK)
        if dep:
            for k in range(3): q=p[2+2*k]; branch(q[0],q[1],a+r.choice([-1,1])*r.uniform(.5,1.1),l*.55,w*.55,dep-1)
        elif kind==0:
            for q in p[2:]:
                if r.random()<.75:
                    cx,cy=q[0]+r.normal(0,5),q[1]+r.normal(0,5); c=(168,62,58) if r.random()<.75 else (205,120,112)
                    for b in range(5): an=b*1.2566+r.random(); d.ellipse([cx+5*math.cos(an)-4,cy+5*math.sin(an)-4,cx+5*math.cos(an)+4,cy+5*math.sin(an)+4],fill=c)
                    d.ellipse([cx-2,cy-2,cx+2,cy+2],fill=(214,178,80))
        else:
            for q in p[1:]:
                an=r.uniform(-1.2,1.2)-.6; L=r.uniform(24,46); e=(q[0]+math.cos(an)*L,q[1]-math.sin(an)*L*.8); m=((q[0]+e[0])/2-4,(q[1]+e[1])/2-5); d.polygon([q,m,e,(m[0]+8,m[1]+9)],fill=(52,64,58))
    if kind==0: branch(60,PH-40,.75,260,13,2); branch(PW-70,PH-50,2.2,150,8,1)
    else:
        for k in range(4): x=90+k*75+r.uniform(-15,15); branch(x,PH-35,1.5+r.uniform(-.12,.12),250,7,1)
    frame(im); return im
def calli(t,seed,vert=False):
    im=paper(); d=ImageDraw.Draw(im); n=len(t); s=int(min((PW-90)/n*1.02,PH*.62)); f=font('ma-shan-zheng',s); w=(PW-90)/n
    for i,c in enumerate(t): d.text((45+w*(i+.5),PH*.5),c,font=f,fill=(34,35,40),anchor='mm')
    d.rectangle([PW-62,PH-70,PW-42,PH-46],fill=(158,44,36)); frame(im); return im
def gable(seed):
    r=np.random.default_rng(seed); im=paper(); d=ImageDraw.Draw(im); cx=PW/2
    # mirrored scrolling cloud-flower, grey ink on lime, the signature of Dali gables
    def scroll(x,y,a,R0,turn,w,c):
        p=[]
        for i in range(60):
            t=i/59; rr=R0*(1-t)**.85; an=a+turn*t*5.2; p.append((x+rr*math.cos(an),y+rr*math.sin(an)))
        for sx in (1,-1): stroke(d,[(cx+sx*(q[0]),q[1]) for q in p],lambda s:w*(1-.55*s),c)
    d.ellipse([cx-40,96,cx+40,176],outline=INK,width=6); d.ellipse([cx-28,108,cx+28,164],fill=(74,78,86)); 
    for k in range(8): an=k*math.pi/4; d.ellipse([cx+30*math.cos(an)-10,136+30*math.sin(an)-10,cx+30*math.cos(an)+10,136+30*math.sin(an)+10],fill=(96,102,112))
    d.ellipse([cx-13,123,cx+13,149],fill=(206,204,198))
    for (x,y,a,R0,tn,w) in [(74,120,2.6,42,1,11),(130,176,3.4,40,1,11),(70,206,4.2,40,-1,11),(150,238,2.9,34,1,9),(40,262,3.6,34,-1,9),(100,284,2.4,26,1,8),(186,276,3.2,26,1,8),(26,62,3.9,26,-1,8)]: scroll(x,y,a,R0,tn,w,(66,70,78)); scroll(x,y,a+.25,R0*.62,tn,w*.55,BLUE)
    for sx in (1,-1):
        for k in range(5): x=cx+sx*(16+k*30); y=300+k*4; d.ellipse([x-12,y-9,x+12,y+9],outline=(66,70,78),width=4)
    return im
def marble(seed):
    im=landscape(seed); base=paper(); m=Image.new('L',(PW,PH),0); ImageDraw.Draw(m).ellipse([PW/2-130,PH/2-130,PW/2+130,PH/2+130],fill=255); base.paste(im,(0,0),m); d=ImageDraw.Draw(base)
    for k,c in ((132,INK),(142,BLUE),(152,INK)): d.ellipse([PW/2-k,PH/2-k,PW/2+k,PH/2+k],outline=c,width=5)
    return base
def band(k):
    im=paper(); d=ImageDraw.Draw(im); d.rectangle([0,0,PW,40],fill=(84,92,106)); d.rectangle([0,PH-40,PW,PH],fill=(84,92,106)); w=PW/8
    for i in range(8):
        x=i*w; c=BLUE if (i+k)%2 else (70,74,82); p=[(x+6,PH*.5),(x+w/2,PH*.5-88),(x+w-6,PH*.5),(x+w/2,PH*.5+88)]; d.line(p+[p[0]],fill=c,width=7); d.ellipse([x+w/2-15,PH*.5-15,x+w/2+15,PH*.5+15],outline=c,width=6)
    return im
cells=[landscape(i) for i in range(8)]+[calli(t,0) for t in ('清白传家','苍洱毓秀','紫气东来','风花雪月','玉洱银苍','耕读')]+[plum(30+i,i%2) for i in range(6)]+[gable(1),gable(2),calli('福',0),marble(3),band(0),band(1),marble(5),landscape(12),calli('上善若水',0),plum(44,0),landscape(14),plum(47,1)]
A=Image.new('RGB',(PW*8,PH*4))
for i,c in enumerate(cells[:32]): A.paste(c,(i%8*PW,i//8*PH))
def save(im,n): a=np.asarray(im.convert('RGB')); open(f'{R}/assets/tex/{n}.rtx','wb').write(struct.pack('iii',im.width,im.height,3)+a.tobytes())
save(A,'panels'); A.resize((1344,504)).save(f'{R}/out/panels.png')
SW,SH=512,176
S=Image.new('RGB',(SW*4,SH*8)); names=['大理扎染','喜洲粑粑','鲜花饼','烤乳扇','雕梅酒','普洱茶','白族银器','苍山雪茶','洱海月客栈','玉洱书屋','风花雪月','木瓜鸡','过桥米线','石板烧','三道茶','古城咖啡','草木染','甲马年画','米香茶','银杏里','苍洱食府','玉洱小院','手工银','见山','苍山门','五华楼','洱丝','云上花房','酸辣鱼','蝴蝶泉茶','大理石画','乳扇']
for i,t in enumerate(names):
    k=i%5; bg,fg=[((58,36,26),(214,170,84)),((40,28,24),(232,226,210)),((104,34,26),(228,190,104)),((30,48,86),(236,234,226)),((206,196,170),(52,40,34))][k]
    im=Image.new('RGB',(SW,SH),bg); a=np.asarray(im).astype('f4')*(.82+.36*np.repeat(noise(SW,SH,5)[:,:1]*0+noise(SW,SH,4)[:, :1],SW,1)[...,None]); im=Image.fromarray(a.clip(0,255).astype('u1')); d=ImageDraw.Draw(im); d.rectangle([7,7,SW-8,SH-8],outline=fg,width=4)
    fn=('ma-shan-zheng','zhi-mang-xing','zcool-xiaowei')[i%3]; s=int(min((SW-60)/len(t)*1.04,SH*.78)); f=font(fn,s); w=(SW-60)/len(t)
    for j,c in enumerate(t): d.text((30+w*(j+.5),SH*.5),c,font=f,fill=fg,anchor='mm')
    S.paste(im,(i%4*SW,i//4*SH))
save(S,'signs'); S.resize((1024,704)).save(f'{R}/out/signs.png')
