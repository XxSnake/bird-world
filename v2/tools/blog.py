"""blog.py round 'code=pct,...'(judge A) 'code=pct,...'(judge B) note [tells] [good] - write one blind result to blind/log.jsonl"""
import json,sys
B='/home/user/bird-world/v2/';rn,a,b,note=sys.argv[1:5];tells,good=(sys.argv[5:]+['',''])[:2];P=lambda s:{q.split('=')[0]:int(q.split('=')[1]) for q in s.split(',')};A,Bb=P(a),P(b);k=json.load(open(B+f'blind/{rn}.key.json'));assert set(k)==set(A)==set(Bb),(set(k),set(A),set(Bb));n=lambda v:v['src'].split('/')[-1]
r=dict(round=rn,ours=[[[A[c],Bb[c]],n(v)] for c,v in k.items() if not v['real']],real=[[[A[c],Bb[c]],n(v)] for c,v in k.items() if v['real']],judges=2,tells=tells,good=good,note=note);open(B+'blind/log.jsonl','a').write(json.dumps(r)+'\n');print('ours',r['ours'],'real',r['real'])
