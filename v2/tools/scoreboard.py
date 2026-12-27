"""scoreboard.py - print the blind-test record as a table (markdown), straight from blind/log.jsonl; nothing is typed by hand.
A name like leaf_late is one stretch of the shot `leaf`; a shot counts as passed only if the newest result of every stretch is below 50 with both judges."""
import json,os
NM=dict(leaf='苏醒 · 叶间',roof='掠过屋顶',feet='落在石板上',cloth='扎染院子',street='玉洱路',crest='苍山云海',lake='洱海',pagoda='三塔单独成镜（已弃用）',tower='三塔，从松枝间看（已弃用）',reed='芦苇荡',weed='墙头的草',coda='归于宁静',shade='檐上俯看（已弃用）')
DROP={'r45a','r45b','r49a'}                                                                      # a revised pagoda that did worse and was thrown away: shown in the history, not counted as the shot in the film
PT=dict(early='前段',late='后段',head='成片开头',mid='成片中段',tail='成片结尾',all='成片整段',film='视频截取',key='关键帧',exam='复试',tower='延长段，三塔对实')
L=[json.loads(l) for l in open(os.path.dirname(os.path.abspath(__file__))+'/../blind/log.jsonl')];S={};R=[]
for r in L:
    for o in r['ours']:
        if isinstance(o[1],str) and isinstance(o[0],list): k,_,p=o[1].partition('_');S.setdefault(k,[]).append((p,o[0],r['round'] in DROP))
    for q in r['real']: R+=(q[0] if isinstance(q,list) else [q])
print('| 镜头 | 历次评分（两位评审给出的「是渲染」概率，%） | 最终 |\n|---|---|---|')
for k in NM:
    if k not in S: continue
    h=S[k];last={}
    for p,v,x in h:                                                                        # a later verdict on the whole shot replaces the earlier ones on its parts
        if p=='all': last.clear()
        if not x: last[p]=v
    if len(last)>1 and '' in last: last.pop('')                                              # whole-shot results are superseded by the later ones made stretch by stretch
    print(f"| {NM[k]} | "+' → '.join(('弃用的改版 ' if x else '')+(PT.get(p,p)+' ' if p else '')+' / '.join(map(str,v)) for p,v,x in h)+f" | {'两位都判为实拍' if max(max(v) for v in last.values())<50 else '未通过'} |")
print(f'\n对照的真实影像共被评 {len(R)} 次，平均 {sum(R)/len(R):.1f}%，最高 {max(R)}%。')
