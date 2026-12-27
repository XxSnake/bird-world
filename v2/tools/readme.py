"""readme.py - refresh the cut list and the blind-test table inside README.md from film/edit3.json and blind/log.jsonl"""
import json,re,subprocess,sys,os
R=os.path.dirname(os.path.abspath(__file__))+'/../';D=dict(leaf='在银杏枝叶间醒来，太阳就在旁边；一转头，苍山门在焦点外慢慢清楚',roof='贴着古城的青瓦掠过，早晨的烟还没散',feet='落在石板上，面前是一根刚掉下来的银杏小枝，行人从旁边走过',cloth='停在扎染院子里，逆光的靛蓝布在呼吸',street='玉洱路的银杏深处，一阵风来，冲进太阳里',crest='从苍山腰上的云里钻出来：云海、古城、洱海',lake='低低地掠过洱海，迎着苍山的影子',pagoda='晨雾里的三塔',reed='一头钻进湖边的芦苇，抓住一根苇秆，跟着它晃；苇穗里全是太阳',weed='落在寺后的老墙头，狗尾草还在晃；歪过头，让开草穗，三塔慢慢清楚',coda='回到那根树枝，喘一口气，然后松开爪子',fly='贴着玉洱路的金色往前冲，从行人中间穿过去，苍山门越来越大',rise='穿过门洞，迎面撞上从苍山下来的风；被它托住、抬起来，倒退着越过城楼，越退越高，直到城门、整条金街和整面苍山都在眼里。闭眼')
J=json.load(open(R+'film/edit3.json'));t=0;L=['| 时间 | 镜头 | 画面 |','|---|---|---|']
m=lambda x:f'{int(x)//60}:{x%60:04.1f}'
for s in J['shots']: n=(s['b']-s['a']+1)/24;L.append(f"| {m(t)}–{m(t+n)} | `{s['id']}` | {D[s['id']]} |");t+=n
L.append(f"| {m(t)}–{m(t+J.get('tail',0)/24)} | | 眼睛闭上以后，声音还在 |")
T=open(R+'README.md').read();B=subprocess.run([sys.executable,R+'tools/scoreboard.py'],capture_output=True,text=True).stdout.strip()
for k,v in(('CUT','\n'.join(L)),('SCORE',B)): T=re.sub(rf'<!--{k}-->.*?<!--/{k}-->',lambda _:f'<!--{k}-->\n{v}\n<!--/{k}-->',T,flags=re.S)
open(R+'README.md','w').write(T);print(f'{t:.2f} s')
