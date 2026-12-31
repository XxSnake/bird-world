"""m08.py frames - part 08: every blind review so far, the picture that was judged beside the scores it got. Read from blind/log.jsonl, nothing added, nothing left out"""
import sys,json;sys.path.insert(0,'/home/user/bird-world/v2/making')
from kit import *
F=sys.argv[1];F=list(range(int(F.split('-')[0]),int(F.split('-')[1])+1)) if '-' in F else [int(q) for q in F.split(',')]
DUR=8.;N=int(DUR*FPS);OURS=(201,133,0);REAL=(57,135,229);SUR=np.array([16,18,22],'f4')/255;SOFT=(170,167,160);INKT=(238,232,220)
L=[json.loads(l) for l in open(R+'blind/log.jsonl')];T=json.load(open(M+'rounds/index.json'));v=lambda a:a if isinstance(a,list) else [a];NR=len(L)
NAME=dict(town='古城俯瞰',pagoda='三塔',tower='三塔',lake='洱海',street='玉洱路',roof='屋脊',cloth='扎染',leaf='银杏叶',crest='翻过山脊',shade='树荫',feet='石板路',coda='收尾',weed='三塔',reed='芦苇',flyk='沿街飞行',risek='结尾',risek2='结尾',risek3='结尾',sip='倒影',perch='开场',mere='洱海',flya='沿街飞行',fly='穿过苍山门',rise='结尾')
nm=lambda s:next((v_ for k,v_ in ((k,NAME[k]) for k in (s,s.split('_')[0]) if k in NAME)),next((v_ for k,v_ in (('fly','沿街飞行'),('rise','结尾'),('yup','结尾'),('weed','三塔'),('yweed','三塔')) if s.lstrip('y').startswith(k.lstrip('y'))),s))
P=[t for t in T if t['img']]
# the pictures shown: spread over all rounds, never two of the same round, slow at both ends
last={};[last.setdefault(t['i'],t) for t in P];K=sorted(last);n=24;pick=sorted({K[int(round(q))] for q in np.linspace(0,len(K)-1,n)});SEQ=[last[i] for i in pick];w=np.interp(np.linspace(0,1,len(SEQ)),[0,.12,.35,.8,1],[2.6,1.5,.75,.8,2.6]);cut=.55+np.concatenate([[0],np.cumsum(w)/w.sum()])*(DUR-1.5)
IM=[cv2.resize(cv2.imread(M+'rounds/'+t['img']),(880,495),interpolation=cv2.INTER_AREA)[...,::-1].astype('f4')/255 for t in SEQ]
PX,PY,PW,PH=96,84,880,495;CX,CY,CW,CH=1096,150,728,429
X=lambda i:CX+12+(CW-24)*i/(NR-1);Y=lambda p:CY+CH*(1-p/100.)
def dot(img,x,y,r,col,al=1.,ring=0):
    a=int(r+ring+2);xi,yi=int(x),int(y);yy,xx=np.mgrid[yi-a:yi+a+1,xi-a:xi+a+1];d=np.hypot(xx-x,yy-y);s=(slice(yi-a,yi+a+1),slice(xi-a,xi+a+1))
    if ring: m=cl(r+ring+.5-d)[...,None]*al;img[s]=img[s]*(1-m)+SUR*m
    m=cl(r+.5-d)[...,None]*al;img[s]=img[s]*(1-m)+np.array(col,'f4')/255*m
def right(img,s,kind,size,x,y,col,al): a=text(s,kind,size);put(img,a,x-font(kind,size).getlength(s),y,col,al)
def frame(f):
    t=f/FPS;img=np.broadcast_to(SUR,(H,W,3)).astype('f4').copy();k=ease(t,.1,.6)*(1-ease(t,DUR-.4,DUR));j=int(np.searchsorted(cut,t,'right')-1);j=min(max(j,0),len(SEQ)-1);q=SEQ[j];u=cl((t-cut[j])/(cut[j+1]-cut[j]));ri=q['i'] if t>=cut[0] else -1
    nxt=SEQ[j+1]['i'] if j+1<len(SEQ) else NR-1;cur=ri+(nxt-ri)*u if ri>=0 else -1.
    img[PY:PY+PH,PX:PX+PW]=SUR*(1-k)+IM[j]*k*(.90+.10*ease(t,cut[j],cut[j]+.12))
    # which round, and what the two judges said
    y=PY+PH+22;put(img,text(f'第 {q["i"]+1} 轮','sans',30),PX,y,INKT,k);put(img,text(nm(q['shot']),'sans',30),PX+170,y,SOFT,k)
    s=q['score'];z=ease(t,cut[j],cut[j]+min(.30,(cut[j+1]-cut[j])*.6));x=PX+PW
    for a in s[::-1]: o=f'{a:.0f}%';g=font('sans',58);x-=g.getlength('99%')+34;put(img,text(o,'sans',58),x+34+g.getlength('99%')-g.getlength(o),y-6,INKT,k*(.25+.75*z))
    right(img,'判为电脑生成的概率','sans',24,x+12,y+6,SOFT,k)
    # the chart
    put(img,text('每一轮、每一位评审的打分','sans',28),CX,PY-6,INKT,k)
    for p in (0,50,100):
        yy=int(Y(p));right(img,f'{p}%','sans',20,CX-14,yy-16,SOFT,k)
        if p!=50: img[yy:yy+1,CX:CX+CW]=img[yy:yy+1,CX:CX+CW]*(1-k)+np.array([.21,.22,.24],'f4')*k
    yy=int(Y(50))
    for a in range(CX,CX+CW,10): img[yy:yy+2,a:a+6]=img[yy:yy+2,a:a+6]*(1-.7*k)+np.array(SOFT,'f4')/255*.7*k
    right(img,'50% 分不清','sans',20,CX+CW,yy-32,SOFT,k)
    for ours in (0,1):
        for i,r in enumerate(L):
            if i>cur: break
            al=k*cl((cur-i)/2.+.35);S_=[v(e[0] if isinstance(e,list) else e) for e in (r['ours'] if ours else r['real'])];S_=[a for e in S_ for a in e]
            for h,p in enumerate(S_): dx=(h-(len(S_)-1)/2.)*(1.6 if ours else .8);dot(img,X(i)+dx,Y(p),4.2 if ours else 2.2,OURS if ours else REAL,al if ours else al*.75,1.4 if ours else 0)
    if cur>=0: xx=int(X(min(cur,NR-1)));img[CY:CY+CH,xx:xx+1]=img[CY:CY+CH,xx:xx+1]*(1-.35*k)+.35*k*np.array(INKT,'f4')/255
    y=CY+CH+14;put(img,text('第 1 轮','sans',20),CX,y,SOFT,k);right(img,f'第 {NR} 轮','sans',20,CX+CW,y,SOFT,k);x=CX+CW/2-150
    for c,s_ in ((OURS,'我的画面'),(REAL,'真实拍摄')): dot(img,x,y+17,5,c,k);put(img,text(s_,'sans',22),x+16,y,INKT,k);x+=170
    nq=sum(len(v(e[0])) for r in L for e in r['ours']);return caption(img,'09','盲审',[('把片段混进实拍素材里，请独立的评审只看静帧来分辨',.6,3.9),(f'{NR} 轮，{nq//10*10} 多次打分；没骗过去的，就改、重渲、再送审',4.2,DUR)],t,DUR,'评审为独立的 AI 子代理 · 分数全部来自审查记录')
if __name__=='__main__':
    for f in F: save('m08',f,frame(f))
