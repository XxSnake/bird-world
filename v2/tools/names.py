"""names.py module... - import scene modules and list global names their functions use but nobody defines"""
import sys,importlib,builtins,types,dis;sys.path.insert(0,'/home/user/bird-world/v2/scene');bad=0
def walk(c):
    yield c
    for k in c.co_consts:
        if isinstance(k,types.CodeType): yield from walk(k)
for m in sys.argv[1:]:
    M=importlib.import_module(m);src=compile(open(M.__file__).read(),M.__file__,'exec')
    for c in walk(src):
        for i in dis.get_instructions(c):
            if i.opname=='LOAD_GLOBAL' and i.argval not in M.__dict__ and not hasattr(builtins,i.argval): print('UNDEFINED',m,c.co_name,i.argval);bad=1
print('names ok' if not bad else 'FIX THESE');sys.exit(bad)
