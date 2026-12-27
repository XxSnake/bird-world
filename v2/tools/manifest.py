"""manifest.py - list every asset outside the repository: where it came from, how to get it back, size and (for downloads) checksum -> assets.json, ASSETS.md"""
import os,hashlib,json,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
CL=[(r'^ph/slim/','make','贴图的缩小版，渲染时自动生成','scene/lib.py'),(r'^ph/|^model/','get','Poly Haven，CC0','tools/ph.py'),(r'^obja/glb/','get','Objaverse / Sketchfab，CC BY 4.0，逐件见 CREDITS.md','tools/oget.py'),(r'^obja/(index|paths|meta)','get','Objaverse 目录，只在找模型时用','tools/obja.py'),
(r'^geo/[a-z_]+\.parquet$','get','Overture Maps，ODbL','tools/overture.py'),(r'^geo/cop_','get','Copernicus DEM GLO-30','脚本没有记下载地址，按文件名可从官方公开桶取'),(r'^geo/osm_','get','OpenStreetMap 原始导出，ODbL','现在的脚本不用它；含绘图者用户名，不随仓库分发'),(r'^geo/s2_.*npy$','get','Copernicus Sentinel-2 L2A','tools/s2.py'),
(r'^geo/cloth/','make','布料模拟的缓存','scene/dye.py'),(r'^geo/tex/|^geo/','make','由上面的地理数据算出，或自己画的贴图','tools/dem.py、ground.py、infill.py 等'),(r'^lib/ginkgo\.blend','make','旧版银杏，现在的镜头已不用','scene/ginkgo2.py 的早期版本'),(r'^lib/','make','自己生成的植物','scene/assets.py、ginkgo2.py、trees2.py、trees3.py'),
(r'^people/','make','由 Microsoft Rocketbox（MIT）算出','tools/bake_people.py、bake_more.py'),(r'^sound/rec/','get','Freesound，CC0，编号即文件名','tools/freesound.py'),(r'^sound/music/','get','Scott Buckley，CC BY 4.0，scottbuckley.com.au','手动下载'),(r'^sound/','make','由录音解码、混音得到','tools/sound3.py'),(r'^fonts/','get','Google Fonts，OFL','手动下载')]
def main():
    L=[];T={}
    for top in('ph','model','obja','geo','lib','people','sound','fonts'):
        for d,_,fs in os.walk(R+top):
            for f in sorted(fs):
                p=os.path.join(d,f);r=os.path.relpath(p,R)
                if f.endswith('.log'): continue
                k,src,how=next(c[1:] for c in CL if re.search(c[0],r)) if not r.endswith('credits.json') else ('make','署名清单','tools/oget.py、freesound.py');n=os.path.getsize(p);h=None
                if k!='make' and not r.startswith('obja/meta'):
                    H=hashlib.sha256()
                    with open(p,'rb') as q:
                        while b:=q.read(1<<22): H.update(b)
                    h=H.hexdigest()
                if not r.startswith(('geo/cloth','obja/meta')): L.append([r,n,k,h])
                t=T.setdefault((k,src,how),[0,0]);t[0]+=1;t[1]+=n
    json.dump(L,open(R+'assets.json','w'),ensure_ascii=False,indent=0);o=['# 素材清单','','其中一小部分已经随仓库保存：建筑与道路数据、高程、招牌贴图、用到的录音、配乐、字体。其余没有放进仓库。`assets.json` 逐个列出路径、大小；下载来的还有 sha256 校验值。','**重建步骤没有从零完整走过一遍**，个别环节可能要手动补。','']
    for k,t in(('get','能重新下载'),('make','能用脚本重新生成'),('?','没有找到来源')):
        q=sorted([(v[1],v[0],*a[1:]) for a,v in T.items() if a[0]==k],reverse=True)
        if q: o+=[f'## {t}（{sum(x[0] for x in q)/1e9:.2f} GB）','','| 大小 | 文件数 | 是什么 | 怎么取回 |','|---|---|---|---|']+[f'| {x[0]/1e6:.0f} MB | {x[1]} | {x[2]} | {x[3]} |' for x in q]+['']
    open(R+'ASSETS.md','w').write('\n'.join(o));print('\n'.join(o))
if __name__=='__main__': main()
