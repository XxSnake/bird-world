"""readme.py - refresh the cut list and the blind-test table inside README.md from film/edit4.json and blind/log.jsonl"""
import json,re,subprocess,sys,os
R=os.path.dirname(os.path.abspath(__file__))+'/../';D=dict(perch='睁开眼，先低头：自己的一双小爪子抓着树枝，画面下沿是虚化的嘴尖；抖一抖羽毛，再抬头看街',sip='落在水池边，先看见水面上的漂叶，再看见水里的自己；凑近，歪头，喝一口，倒影碎开又合拢；抬头，三塔就在前面',leaf='银杏枝叶间，太阳就在旁边；一转头，苍山门在焦点外慢慢清楚；再往下看，街上已经有人',roof='贴着古城的青瓦掠过，早晨的烟还没散；一群鸽子从屋脊后面起来，绕过太阳，它跟着扭头看',feet='落在石板上，面前是一根刚掉下来的银杏小枝，行人从旁边走过；它跳了两步',cloth='停在扎染院子里，逆光的靛蓝布在呼吸；看准布和布之间的空当，钻过去，翻过院墙，冲进银杏里',street='玉洱路的银杏深处，一阵风来，冲进太阳里',crest='从苍山腰上的云里钻出来：云海、古城、洱海',mere='低低地掠过洱海，绕过水里的树，一群红嘴鸥横穿过太阳的光路，跟它们飞一段',reed='一头钻进湖边的芦苇，抓住一根苇秆，跟着它晃；第二阵风来，它松开脚，贴着苇穗飞出去',weed='落在寺后的老墙头，狗尾草还在晃；歪过头，三塔慢慢清楚；起飞，从松树旁边朝塔升上去，鸽群绕着大塔转',coda='回到那根树枝，歇一口气',flya='最后一次起飞：钻出树冠，沿着玉洱路朝苍山门飞',fly='压低，加速，穿过苍山门的门洞',rise='到了门外，被风托住，倒着退、往上升；城楼、金色的街、古城，最后整面苍山都在眼前')
J=json.load(open(R+'film/edit4.json'));t=0;L=['| 时间 | 镜头 | 画面 |','|---|---|---|']
m=lambda x:f'{int(x)//60}:{x%60:04.1f}'
for s in J['shots']: n=(s['b']-s['a']+1)/24;L.append(f"| {m(t)}–{m(t+n)} | `{s['id']}` | {D[s['id']]} |");t+=n
L.append(f"| {m(t)}–{m(t+J.get('tail',0)/24)} | | 眼睛闭上以后，声音还在 |")
T=open(R+'README.md').read();B=subprocess.run([sys.executable,R+'tools/scoreboard.py'],capture_output=True,text=True).stdout.strip()
for k,v in(('CUT','\n'.join(L)),('SCORE',B)): T=re.sub(rf'<!--{k}-->.*?<!--/{k}-->',lambda _:f'<!--{k}-->\n{v}\n<!--/{k}-->',T,flags=re.S)
open(R+'README.md','w').write(T);print(f'{t:.2f} s')
