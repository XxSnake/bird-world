# still.py edit.json frame out.jpg - one finished frame of the cut
import sys,json,cv2,os
sys.path.insert(0,'/home/user/bird-world/v2/tools');os.chdir('/home/user/bird-world/v2')
import assemble
J=json.load(open(sys.argv[1]));J['_L']=assemble.plan(J['shots']);J['_L']+=[J['_L'][-1]]*J.get('tail',0);J['_B']=assemble.events(J)
im=assemble.frame(J,int(sys.argv[2]));open(sys.argv[3],'wb').write(cv2.imencode('.jpg',im,[1,95])[1].tobytes());print(im.shape)
