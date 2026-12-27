import json,re
d=json.load(open('/home/user/bird-world/v2/ref/ph_textures.json'));import sys
for q in sys.argv[1:]: print(q,[k for k,v in d.items() if re.search(q,k+' '+' '.join(v.get('tags',[])),re.I)][:22])
