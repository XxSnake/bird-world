"""t_gate.py out x,y,z tx,ty,tz lens - the gate alone against a low sun, for checking its roof"""
import sys;sys.argv=[sys.argv[0],'b','999','960x540x24','/tmp/none']+sys.argv[1:];src=open('/home/user/bird-world/v2/making/m03.py').read();i=src.index('c=camera((0,0,5)');exec(src[:i]);pose(8.)
a,b,l=sys.argv[6:9];a=[float(q) for q in a.split(',')];b=[float(q) for q in b.split(',')];camera(w3(*a),w3(*b),float(l));shot(sys.argv[5])
