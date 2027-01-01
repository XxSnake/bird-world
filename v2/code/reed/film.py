"""film.py shot first last outdir [WxHxSPP] - builds one shot from the real basin and renders its frames (24 fps, 180 degree shutter)"""
import sys,time,os;sys.path.insert(0,'/home/user/bird-world/v2/code/reed');from air import *;from basin import *;from landmarks import *;from sea import *
FPS=24
def noise1(t,seed,f=1.):
    r=np.random.default_rng(seed);a=r.normal(size=6);p=r.random(6)*6.28;return sum(a[i]/(i+1.5)*math.sin(6.283*f*(.23+.37*i)*t+p[i]) for i in range(6))
def spline(K,t):
    """keys [(time, x,y,z...)] -> smooth monotone-ish interpolation"""
    from scipy.interpolate import PchipInterpolator as Q
    K=np.array(K,float);return Q(K[:,0],K[:,1:],axis=0,extrapolate=True)(t)
def sunpos(o,lens):
    """where the sun stands in the picture, in frame widths from the centre (x right, y down); None when it is behind the lens"""
    from lib import SUN
    if 'el' not in SUN: return None
    from mathutils import Vector
    A,E=math.radians(SUN['az']),math.radians(SUN['el']);d=o.rotation_quaternion.to_matrix().transposed()@Vector((math.sin(A)*math.cos(E),math.cos(A)*math.cos(E),math.sin(E)));k=lens/o.data.sensor_width
    return [round(d.x/-d.z*k,4),round(-d.y/-d.z*k,4)] if d.z<-.05 else None
class Shot:
    def __init__(s,cam,look,lens,roll=lambda t:0.,upd=None,dof=None,dur=6.,shut=.5,fog=False,ring=None,zoom=None,own=()): s.own=own;s.zoom=zoom;s.shut=shut;s.ring=ring;s.fog=fog;s.cam,s.look,s.lens,s.roll,s.upd,s.dof,s.dur=cam,look,lens,roll,upd,dof,dur
    def run(s,fr,out,W,H,N):
        a,b=min(fr),max(fr)
        o=camera((0,0,0),(0,1,0),s.lens);sc=bpy.context.scene;os.makedirs(out,exist_ok=True);sc.render.fps=FPS;sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=s.shut
        if s.dof: o.data.dof.use_dof=True;o.data.dof.aperture_fstop=s.dof[1] if not callable(s.dof[1]) else 8.
        if s.ring:                                                                           # the lens barrel: wide open, the edge of the frame looks through a cat's eye
            d_,r_=s.ring;n=64;e=np.arange(n)*2*np.pi/n;V=np.concatenate([np.stack([q*np.cos(e),q*np.sin(e),np.full(n,-d_)],1) for q in(r_,.3)]);k=np.arange(n);g=NT('barrel');bl=mesh('barrel',V,np.stack([k,np.roll(k,-1),np.roll(k,-1)+n,k+n],1),g.done(g('Emission',Color=(0,0,0),Strength=0.)));bl.parent=o;bl.visible_diffuse=bl.visible_glossy=bl.visible_transmission=bl.visible_shadow=bl.visible_volume_scatter=False;o.data.clip_start=.005;o.data.dof.aperture_blades=9
        for q_ in s.own: q_.parent=o;o.data.clip_start=.004                                # what the bird carries before its eyes: its beak
        prev=None;SP={};PO={}
        for f in range(a-1,b+2):
            t=f/FPS;c=np.array(s.cam(t),float);l=np.array(s.look(t),float);aim(o,c,l,s.roll(t))
            if prev is not None and prev.dot(o.rotation_quaternion)<0: o.rotation_quaternion.negate()
            SP[f]=sunpos(o,s.zoom(t) if s.zoom else s.lens);PO[f]=(c,np.array(o.rotation_quaternion.to_matrix()));prev=o.rotation_quaternion.copy();o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
            if s.dof: o.data.dof.focus_distance=s.dof[0](t);o.data.dof.keyframe_insert('focus_distance',frame=f)
            if s.dof and callable(s.dof[1]): o.data.dof.aperture_fstop=s.dof[1](t);o.data.dof.keyframe_insert('aperture_fstop',frame=f)
            if s.zoom:
                o.data.lens=s.zoom(t);o.data.keyframe_insert('lens',frame=f)
                if s.ring: bl.scale=(s.lens/o.data.lens,)*2+(1.,);bl.keyframe_insert('scale',frame=f)
        import json;q=f'{out}/sun.json';J=json.load(open(q)) if os.path.exists(q) else {};J.update({str(k):v for k,v in SP.items() if v});json.dump(J,open(q,'w'))
        output('',W,H,N)
        if os.environ.get('BORDER'): sc.render.use_border=True;sc.render.use_crop_to_border=False;sc.render.border_min_x,sc.render.border_min_y,sc.render.border_max_x,sc.render.border_max_y=map(float,os.environ['BORDER'].split(','))      # trials only: part of the frame
        v=sc.view_layers[0];v.use_pass_position=bool(s.fog);v.use_pass_z=False
        if getattr(s,'glint',None): s.glint.open(v)                                          # the sparks of the sun on the lake, drawn one by one (glint.py)
        if isinstance(s.fog,dict) and 'town' in s.fog: v.use_pass_mist=True;q_=sc.world.mist_settings;q_.use_mist=True;q_.start,q_.depth,q_.falloff=0.,2500.,'INVERSE_QUADRATIC'      # the mean of all samples, where the positions keep one: tells how much of a pixel is leaf and how much is what lies behind
        if s.fog:                                                                            # what tools/fog.py needs to march through the same air
            from lib import SUN,SKY;from air import horizon;C={}
            for f in range(a,b+1): sc.frame_set(f);C[str(f)]=dict(loc=list(o.location),rot=[list(r_) for r_ in o.rotation_quaternion.to_matrix()])
            q=f'{out}/fog.json';old=json.load(open(q)) if os.path.exists(q) else {};C={**old.get('cam',{}),**C}
            json.dump(dict(**(s.fog if isinstance(s.fog,dict) else {}),cam=C,lens=s.lens,shut=s.shut,sun=dict(SUN),sky=SKY['name'],k=SKY['k'],hz=[[float(x) for x in c] for c in horizon(SKY['name'],SKY['u'])]),open(f'{out}/fog.json','w'))
        if os.environ.get('LAYERS'):                                                         # the making-of shows some frames taken apart (making/layers.py): positions and the eye's place are kept for those
            from lib import SUN;v.use_pass_position=True;q=f'{out}/cams.json';C=json.load(open(q)) if os.path.exists(q) else {};C['sun']=dict(SUN);C['range']=[int(x_) for x_ in os.environ['LAYERS'].split('-')]
            for f in fr: sc.frame_set(f);C[str(f)]=list(o.location)
            json.dump(C,open(q,'w'))
        if os.environ.get('SPACE'):                                                          # tools/gather.py lays the raw samples of neighbouring frames over one another: it needs where every pixel lies and where the eye was
            v.cycles.denoising_store_passes=True;v.use_pass_position=True;q=f'{out}/space.json';C=json.load(open(q)) if os.path.exists(q) else {}
            for f in range(a,b+1): sc.frame_set(f);C[str(f)]=dict(loc=list(o.location),rot=[list(r_) for r_ in o.rotation_quaternion.to_matrix()])
            C['lens']=s.lens;C['tolk']=float(os.environ.get('TOLK','1'));json.dump(C,open(q,'w'))
        q=f'{out}/path.json';C=json.load(open(q)) if os.path.exists(q) else {}                  # how the head was held, frame by frame: tools/level.py takes the tremble out of it afterwards
        for f in range(a,b+1): sc.frame_set(f);C[str(f)]=dict(loc=list(o.location),rot=[list(r_) for r_ in o.rotation_quaternion.to_matrix()],lens=o.data.lens)
        json.dump(C,open(q,'w'))
        if os.environ.get('PATHS'): print('frame paths',a,b,flush=True);return
        if os.environ.get('ONLYPOS'):                                                        # no light, only where every pixel lies (tools/steady.py)
            y_=sc.cycles;y_.max_bounces=y_.diffuse_bounces=y_.glossy_bounces=y_.transmission_bounces=0;y_.use_denoising=False;v.cycles.denoising_store_passes=False;v.use_pass_position=True;v.use_pass_z=v.use_pass_mist=False;sc.render.use_motion_blur=False
        for f in fr:
            p=f'{out}/{f:04d}.exr'
            if os.path.exists(p): continue
            t0=time.time()
            if s.upd: s.upd(f/FPS)
            sc.frame_set(f);k=int(os.environ.get('TILES','1'))
            if os.environ.get('SCAN'): floor(sc,f,out,N);continue
            BOX[0]=f'{out}/box.json'
            if os.environ.get('PATCH') and f<=int(os.environ.get('PATCHTO',10**6)) and not patch(sc,o,s.lens,W,H): print('frame',f,'nothing to patch',flush=True);continue
            sc.cycles.samples=N
            for q_ in filter(None,os.environ.get('SPPS','').split(',')):                      # SPPS=161-204:24 - more samples where the picture is dark
                r_,n_=q_.split(':');a_,b_=map(int,r_.split('-'));sc.cycles.samples=int(n_) if a_<=f<=b_ else sc.cycles.samples
            if k==1: sc.cycles.seed=f*7+1;sc.render.filepath=p[:-4]+'_part.exr';bpy.ops.render.render(write_still=True);getattr(s,'glint',None) and s.glint.close(p[:-4]+'_part.exr',f,PO,s);os.replace(p[:-4]+'_part.exr',p)
            else: strips(sc,f,p,W,H,k)
            if os.environ.get('COMPACT') and not getattr(s,'freed',False):                   # the renderer holds its own copies of the pictures by now
                s.freed=True
                for i_ in bpy.data.images:
                    if i_.source=='FILE' and i_.has_data and not i_.is_dirty: i_.buffers_free()
                import gc;gc.collect()
            rs_=int(open('/proc/self/statm').read().split()[1])*4096/1e9;print('frame',f,round(time.time()-t0,1),f'{rs_:.1f}GB',flush=True)
            for iq,q in enumerate(os.environ.get('PROBE','').split(';')):                                  # trials only: how long the same frame takes with other settings, e.g. "samples=1;samples=1,use_denoising=False"
                if not q: continue
                old={}
                for kv in q.split(','): n_,v_=kv.split('=');h_=sc.cycles if hasattr(sc.cycles,n_) else sc.render;old[n_]=(h_,getattr(h_,n_));setattr(h_,n_,eval(v_))
                sc.render.filepath=p[:-4]+f'_probe{iq}.exr';t0=time.time();bpy.ops.render.render(write_still=True);print('frame probe',q,round(time.time()-t0,1),flush=True)
                for n_,(h_,v_) in old.items(): setattr(h_,n_,v_)
FLOORED=[]
def floor(sc,f,out,N,step=16.):
    """SCAN=s0,s1,half width,cm - where exactly the sun reaches the street: a flat eye held .9 m over the ground looks straight down, tile by tile, and only the sun shines (tools/dapple.py lays that light into finished frames)"""
    from bai import W2,gs,AX;s0,s1,hw,cm=[float(x) for x in os.environ['SCAN'].split(',')];w=bpy.data.worlds.new('dark');w.use_nodes=True
    for n_ in w.node_tree.nodes:
        if n_.type=='BACKGROUND': n_.inputs[0].default_value=(0,0,0,1);n_.inputs[1].default_value=0.
    keep=sc.world,sc.camera;sc.world=w;c=bpy.data.cameras.new('flat');c.type='ORTHO';c.clip_start=.01;c.clip_end=4.;o=bpy.data.objects.new('flat',c);sc.collection.objects.link(o);sc.camera=o;R_=sc.render;W=round(step*100/cm);H=round(2*hw*100/cm);R_.resolution_x,R_.resolution_y=W,H;c.ortho_scale=max(W,H)*cm/100
    y=sc.cycles;y.samples=N if not FLOORED else max(8,N//3);y.max_bounces=y.diffuse_bounces=y.glossy_bounces=y.transmission_bounces=0;y.use_denoising=False;v=sc.view_layers[0];v.cycles.denoising_store_passes=True;v.use_pass_position=True;R_.use_motion_blur=False;o.rotation_mode='XYZ';o.rotation_euler=(0,0,AX);s=s0
    while s<s1:
        q=f'{out}/floor_{int(round(s*10)):+06d}_{f:04d}.exr'
        if not os.path.exists(q): m=s+step/2;x_=W2(m,0.);t0=time.time();o.location=(float(x_[0]),float(x_[1]),float(gs(m))+.95);R_.filepath=q[:-4]+'_part.exr';bpy.ops.render.render(write_still=True);os.replace(q[:-4]+'_part.exr',q);print('frame floor',s,round(time.time()-t0,1),flush=True)
        s+=step
    sc.world,sc.camera=keep;FLOORED.append(f)                                                # the second look only finds out who has walked on
BOX=[None]
def patch(sc,o,lens,W,H,m=56):
    """PATCH=x0,y0,z0,x1,y1,z1 - only the part of the frame that shows this box of the world, and m pixels around it, is rendered anew (tools/mend.py lays it into the finished frame)"""
    e=os.environ['PATCH'];q=[float(x) for x in e.replace('s:','').split(',')]
    if e.startswith('s:'):                                                                   # the box in street metres: along the road, across it, over the ground
        from bai import W2,gs;B=np.array([[*W2(q[i],q[j]),float(gs(q[i]))+q[k]] for i in(0,3) for j in(1,4) for k in(2,5)])
    else: B=np.array([[q[i],q[j],q[k]] for i in(0,3) for j in(1,4) for k in(2,5)])
    __import__('json').dump(B.tolist(),open(BOX[0],'w')) if BOX[0] else None;M=np.array(o.matrix_world);c=(B-M[:3,3])@M[:3,:3];d=-c[:,2]
    if d.max()<.1: return False
    if d.min()<.3: u=(0.,1.);v=(0.,.6)
    else: x=.5+c[:,0]/d*lens/36;y=.5+c[:,1]/d*lens/36*W/H;u=(x.min(),x.max());v=(y.min(),y.max())
    u=(max(0.,u[0]-m/W),min(1.,u[1]+m/W));v=(max(0.,v[0]-m/H),min(1.,v[1]+m/H))
    if u[1]-u[0]<.01 or v[1]-v[0]<.01: return False
    R=sc.render;R.use_border=True;R.use_crop_to_border=False;R.border_min_x,R.border_max_x=u;R.border_min_y,R.border_max_y=v;return True
def strips(sc,f,p,W,H,k,o=48):
    """a frame too large for the memory, rendered in k upright strips that overlap by 2*o pixels and melt into one another there"""
    import OpenEXR;R_=sc.render;R_.use_border=True;R_.use_crop_to_border=True;R_.border_min_y,R_.border_max_y=0.,1.;S_=None;wt=np.zeros(W,'f4')
    for i in range(k):
        x0=max(0,round(W*i/k)-o);x1=min(W,round(W*(i+1)/k)+o);R_.border_min_x,R_.border_max_x=x0/W,x1/W;sc.cycles.seed=f*7+1+i*1009;q=p[:-4]+f'_part{i}.exr';R_.filepath=q;bpy.ops.render.render(write_still=True)
        F=OpenEXR.File(q);C={n:np.asarray(c.pixels) for t in F.parts for n,c in t.channels.items()};w=next(iter(C.values())).shape[1];x1=x0+w;ramp=np.ones(w,'f4')
        if i: ramp[:2*o]=(np.arange(2*o)+.5)/(2*o)
        if i<k-1: ramp[-2*o:]=1-(np.arange(2*o)+.5)/(2*o)
        if S_ is None: S_={n:np.zeros((c.shape[0],W)+((3,) if c.ndim==3 else ()),'f4') for n,c in C.items()}
        wt[x0:x1]+=ramp
        for n,c in C.items(): c=np.clip(np.nan_to_num(c[...,:3] if c.ndim==3 else c),-6e4,6e4);S_[n][:,x0:x1]+=c*(ramp[None,:,None] if c.ndim==3 else ramp[None,:])
        os.remove(q)
    S_={n:np.ascontiguousarray((c/(wt[None,:,None] if c.ndim==3 else wt[None,:])).astype('f2')) for n,c in S_.items()};OpenEXR.File({'compression':OpenEXR.PIZ_COMPRESSION,'type':OpenEXR.scanlineimage},S_).write(p[:-4]+'_part.exr');os.replace(p[:-4]+'_part.exr',p)
def basin(mt=20,hole=None): m=m_ground();I=(-9000,-7000,7000,9000);terrain(m,I,mt,'in',hole=hole);terrain(m,(X0+40,Y1-45900,X0+33900,Y1-60),80,'out',hole=(I[0]+200,I[1]+200,I[2]-200,I[3]-200));return m
def gz(x,y): return float(ground(np.array([float(x)]),np.array([float(y)]))[0])
def grove(names,x,y,h,seed,sink=.1,tilt=.05):
    """mixed planting of library trees at given spots with given heights"""
    rng=np.random.default_rng(seed);x,y,h=map(np.asarray,(x,y,h));z=ground(x,y);w=rng.integers(0,len(names),len(x));ya=rng.random(len(x))*6.283
    for j,n in enumerate(names):
        o=plants([n])[n];ht=max(v[2] for v in o.bound_box);k=w==j;instances(o,np.stack([x[k],y[k],z[k]-sink],1),ya[k],h[k]/ht,f'gr_{n}_{seed}',tilt,rng)
def white(o):
    for m in o.data.materials:
        g=NT.__new__(NT);g.t=m.node_tree;b=next((n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if b is None or not b.inputs['Base Color'].links or m.get('white'): continue
        m['white']=1;src=b.inputs['Base Color'].links[0].from_socket;red=g.ramp(g('SeparateColor',_set={'mode':'HSV'},Color=src).outputs[1],.55,.72);w=g('HueSaturation',Hue=.5,Saturation=.12,Value=1.12,Fac=1.,Color=src).outputs[0];g.put(b.inputs['Base Color'],g.mix(red,w,(.16,.035,.025)));b.inputs['Roughness'].default_value=.8
def rest(v):
    """the scan is posed for landing: fold the feet away inside the body, level the body axis, take the V out of the wings"""
    s=np.abs(v[:,0]);S=s.max();y,z=v[:,1].copy(),v[:,2].copy();q=S/.46;feet=(s<.075*q)&(y>-.03*q)&(y<.085*q)&(z<(.112-.50*np.maximum(y/q,0))*q);v[feet]=[0,0,.135*q]
    W=lambda s_:np.interp(s_/q,[.08,.12,.16,.20,.24,.28,.32,.36,.40,.46],[.239,.262,.290,.318,.351,.376,.395,.413,.445,.482])*q;k=np.clip((s-.07*q)/(.02*q),0,1);v[:,2]-=k*(W(s)-W(.08*q));v[:,2]-=.17*q;a=math.radians(21);c,d=math.cos(a),math.sin(a);y,z=v[:,1].copy(),v[:,2].copy();v[:,1]=y*c-z*d;v[:,2]=y*d+z*c;return v
def gull():
    """a black-headed gull in winter dress, the bird Erhai has from November to March: 1 m of narrow wing with a white leading edge and black tips, red bill, white body. Heads along -y"""
    V,F,C=[],[],[];ny,na=26,14;Y=np.array([-.212,-.196,-.176,-.170,-.155,-.135,-.112,-.085,-.045,.0,.045,.09,.125,.155]);R_=np.array([.001,.0055,.0085,.017,.0245,.0265,.0245,.030,.040,.044,.041,.030,.018,.010]);Zc=np.array([.004,.006,.009,.010,.012,.012,.008,.003,.0,-.002,.0,.004,.008,.010])
    y=np.interp(np.linspace(0,1,ny),np.linspace(0,1,len(Y)),Y);r,z=np.interp(y,Y,R_),np.interp(y,Y,Zc);a=np.linspace(0,2*np.pi,na+1)[:-1]
    for k in range(ny):
        for q in a: V.append((r[k]*math.cos(q),y[k],z[k]+r[k]*1.02*math.sin(q)));top=math.sin(q)>.25 and -.06<y[k]<.10;C.append((.30,.035,.02,0) if y[k]<-.173 else (.05,.05,.055,0) if abs(y[k]+.138)<.006 and abs(math.cos(q))>.8 else (.50,.52,.55,0) if top else (.80,.795,.78,0))
    F+=[(k*na+i,k*na+(i+1)%na,(k+1)*na+(i+1)%na,(k+1)*na+i) for k in range(ny-1) for i in range(na)]
    ks=[.02,.05,.10,.16,.21,.27,.33,.39,.44,.48,.50];le=[-.070,-.080,-.098,-.116,-.124,-.110,-.082,-.044,-.004,.036,.064];te=[.070,.072,.066,.052,.038,.034,.040,.050,.060,.070,.074];ns,nc=34,9;x=np.linspace(.02,.50,ns)
    for d in(-1,1):
        n0=len(V)
        for s in x:
            l,t=np.interp(s,ks,le),np.interp(s,ks,te);t+=.006*math.sin(s*95)*(s>.24)                 # the fingers of the primaries
            for c in np.linspace(0,1,nc): V.append((d*s,l+(t-l)*c,.026+.016*math.sin(math.pi*min(1,c*1.4+.05))*(1-s)-.010*c));tip=s>.455 or (s>.40 and c>.72);C.append((.02,.02,.022,.25) if tip else (.82,.82,.80,.8) if (c<.30 and s>.20) or c>.90 else (.47,.49,.52,.6))
        F+=[(n0+i*nc+j,n0+i*nc+j+1,n0+(i+1)*nc+j+1,n0+(i+1)*nc+j)[::d] for i in range(ns-1) for j in range(nc-1)]
    n0=len(V)
    for i in range(5):
        for j in range(7): u=(j/6-.5)*2;V.append((u*(.012+.034*(i/4)),.115+.098*i/4-.006*(1-abs(u)),.012-.004*u*u));C.append((.82,.815,.80,.7))
    F+=[(n0+i*7+j,n0+i*7+j+1,n0+(i+1)*7+j+1,n0+(i+1)*7+j) for i in range(4) for j in range(6)]
    g=NT('gullm');k=g('VertexColor',_set={'layer_name':'plume'});b=g('BsdfPrincipled',Base_Color=k.outputs[0],Roughness=.8);t=g('BsdfTranslucent',Color=k.outputs[0]);m=g('MixShader');g.put(m.inputs[0],k.outputs[1]);g.put(m.inputs[1],b);g.put(m.inputs[2],t)
    me=bpy.data.meshes.new('gull');me.from_pydata(V,[],F);me.attributes.new('plume','FLOAT_COLOR','POINT').data.foreach_set('color',np.array(C,'f4').ravel());me.materials.append(g.done(m));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));o=bpy.data.objects.new('gull',me);bpy.context.scene.collection.objects.link(o);return o,np.array(V,'f4')
def gulls(n,seed):
    o,v0=gull();G=[];rng=np.random.default_rng(seed)
    for i in range(n): q=o.copy();q.data=o.data.copy();bpy.context.scene.collection.objects.link(q);G.append((q,rng.uniform(2.3,3.1),rng.random()*6.28,rng.random()))
    bpy.data.objects.remove(o);return G,v0
def flap(G,v0,t,path):
    """wing poses and flight are keyed on both sides of the frame, so tips blur"""
    fr=int(round(t*24));A_=[pose(q,v0,t-.5/24,path,i) for i,q in enumerate(G)];B_=[pose(q,v0,t+.5/24,path,i) for i,q in enumerate(G)]
    for (o,*_),(va,la,ra),(vb,lb,rb) in zip(G,A_,B_):
        rb=(rb[0],rb[1],ra[2]+(rb[2]-ra[2]+math.pi)%(2*math.pi)-math.pi);morph(o,va,vb,fr);o.animation_data_clear()
        for q,l_,r_ in((fr-.5,la,ra),(fr+.5,lb,rb)): o.location=l_;o.rotation_euler=r_;o.keyframe_insert('location',frame=q);o.keyframe_insert('rotation_euler',frame=q)
def pose(q_,v0,t,path,i):
    """two-joint wing: the arm swings from the shoulder, the hand lags behind and droops at the wrist; long glides on slightly bowed wings between short bursts of beats"""
    o,f,p,r=q_;c=.5+.5*math.sin(6.283*(.16+.05*r)*t+p*2.);k=smooth(c,.38,.62);ph=6.283*f*t+p;v=v0.copy();sg=np.sign(v[:,0]);s=np.abs(v[:,0]);S=s.max();sh,wr=.12*S,.52*S;arm=k*(.10+.42*math.sin(ph))+(1-k)*.10;hand=k*(-.12+.62*math.sin(ph-1.15))+(1-k)*-.16;base=v0[:,2]
    a=np.clip(s-sh,0,wr-sh);h=np.clip(s-wr,0,None);r_=np.clip(s,0,sh);x=r_+a*math.cos(arm)+h*math.cos(hand);z=a*math.sin(arm)+h*math.sin(hand);w=np.clip((s-sh)/(wr-sh),0,1);v[:,0]=sg*x;v[:,2]=base+z;v[:,1]+=.10*w*w*(S*.25)*k*math.cos(ph);pass
    q,e=path(i,t),path(i,t+.06);d=np.array(e)-np.array(q);yaw=math.atan2(d[1],d[0]);return v,(q[0],q[1],q[2]-.05*k*math.sin(ph)),(-.05+math.atan2(d[2],math.hypot(d[0],d[1])),.30*math.sin(1.1*t+p),yaw+math.pi/2+(math.pi if GULLFLIP else 0))
def smooth(t,a,b): x=min(max((t-a)/(b-a),0),1);return x*x*(3-2*x)
GULLFLIP=False
def lake_shot():
    """low over Erhai towards the ridge, against a mid-afternoon December sun (azimuth and height a real December afternoon has here)"""
    E_=lambda k,d:float(os.environ.get(k,d));sky('syferfontein_18d_clear_puresky',234);basin();buildings(2300,1500,4300,skip=lambda x,y:bil(lakesd,x,y,10.)<60);trees(1500,1500,3900);shore(3900,2300,1700);forest((-4200,-2500,-300,4500),1/170.)
    S=np.array([5200.,3400.]);az=math.radians(247);d=np.array([math.sin(az),math.cos(az)]);v=8.5;n=np.array([-d[1],d[0]])
    cam=lambda t:(*(S+d*v*t+n*1.1*noise1(t,2,.4)),LAKE+2.3+.22*noise1(t,3,.6)+3.2*smooth(t,3.5,7.)*(t-3.5)/2);look=lambda t:np.array(cam(t))+np.array([*(d*30+n*(1.6*noise1(t,5,.4))),.35+.5*noise1(t,6,.45)-.8*smooth(t,3.5,7.)])
    # a drowned spit with bare winter trees standing in the shallows, as off Haishe
    from air import plants;rr=np.random.default_rng(6);q=np.array([(96,-31,7.5),(103,-36,9.5),(108,-29.5,6.),(119,-41,11.),(127,-37,8.),(131,-46,9.),(146,-52,10.5),(150,-44,6.5),(171,-61,9.),(188,-70,11.),(83,-27.5,4.2)]);W_=S+q[:,:1]*d+q[:,1:2]*n
    for j,nm in enumerate(('bare0','skel1')): o=plants([nm])[nm];H=max(v_[2] for v_ in o.bound_box);k=np.arange(len(q))%3==(2 if j else 0);k=k if j else ~(np.arange(len(q))%3==2);instances(o,np.c_[W_[k],np.full(k.sum(),LAKE-.35)],rr.random(k.sum())*6.28,q[k,2]/H,'drowned'+nm,.06,rr)
    m=2600;a_=rr.random(m);px=S+np.outer(80+118*a_,d)+np.outer(-26.5-40*a_+rr.normal(0,1.5,m)*(1+1.2*np.sin(a_*19)),n);V_=[];h_=rr.uniform(.35,1.5,m)*(.4+.6*(np.sin(a_*31)+1)/2);t_=rr.random(m)*6.28;ln=rr.normal(0,.25,(m,2))*h_[:,None];w_=np.stack([np.cos(t_),np.sin(t_)],1)*.012;V_=np.stack([np.c_[px-w_,np.full(m,LAKE-.3)],np.c_[px+w_,np.full(m,LAKE-.3)],np.c_[px+ln+w_*.3,LAKE+h_],np.c_[px+ln-w_*.3,LAKE+h_]],1).reshape(-1,3);g=NT('sedge');mesh('sedge',V_,np.arange(4*m).reshape(-1,4),g.done(g('BsdfPrincipled',Base_Color=(.20,.15,.07),Roughness=.8)))
    ct=S+d*108-n*33;ha=math.atan2(d[1],d[0]);sea=Sea(heading=ha,calm=((*ct,ha-.30,62,19,.16),(*(S+d*150-n*52),ha-.30,60,20,.2)));r=np.random.default_rng(14);N=17;G,v0=gulls(N,4)
    off=np.stack([np.r_[27,33,r.normal(74,6,8),r.uniform(120,320,N-10)],np.r_[-6.5,9.5,r.normal(-15,3.2,8),r.normal(.12,.17,N-10)*220],np.r_[3.6,1.3,r.normal(3.4,1.3,8).clip(.8),r.gamma(1.4,1.6,N-10)+.5],r.normal(0,1.6,N),np.r_[r.normal(0,2.2,2),r.normal(1.6,.5,8),r.normal(0,2.2,N-10)]],1)
    def path(i,t): a,b,c,ra,rb=off[i];q=S+d*(v*t+a+ra*(t-3)+1.6*noise1(t,20+i,.3))+n*(b+rb*(t-3)+1.4*noise1(t,30+i,.3));return (q[0],q[1],LAKE+max(.7,c+.6*noise1(t,40+i,.4)))
    def upd(t): sea.update(cam(t),t);flap(G,v0,t,path)
    apply(vis=E_('LV',28000),H=E_('LH',460),gain=E_('LG',.8),glow=E_('LW',.5));return Shot(cam,look,32,lambda t:.035*noise1(t,7,.4),upd,dur=7,shut=.34)
def mere_shot():
    import mere;return mere.mere_shot()
def town_shot():
    sky(az=140);basin();lake();buildings(1200,200,4600);roads(1200,200,2700);solar();trees(1200,200,3400);apply(vis=30000)
    cam=lambda t:(1950-26*t,-420+9*t,gz(1950,-420)+92-3.*t+1.2*noise1(t,3,.4));look=lambda t:(-2500,700+90*noise1(t,5,.3),420);return Shot(cam,look,38,lambda t:.035*noise1(t,7,.4),dur=7)
CLR=lambda x,y:np.ones(len(x),bool)                                                          # weed.py keeps its line of sight free with this
def pagoda_shot():
    import trees2;trees2.GLOW[0]=.5;E_=lambda k,d:float(os.environ.get(k,d))
    sky('table_mountain_2_puresky',121.5);basin();lake(.24);import basin as bs;bs.WALL=E_('PW',1.);buildings(1700,300,4300);roads(-200,1100,2000);solar(1400,200,900);rng=np.random.default_rng(3);z=three();PP,keep=precinct()
    n=30000;x,y=rng.uniform(-1560,-520,n),rng.uniform(800,1800,n);k=keep(x,y,rng.random(n))&(np.hypot(x+954,y-1247)>17)&(np.hypot(x+1017,y-1274)>9)&(np.hypot(x+984,y-1186)>9)&(bil(ndv,x,y,10.)>.24)&(np.sin(x/17+2*np.sin(y/31))+np.sin(y/13)+rng.normal(0,.6,n)>-.5);k&=CLR(x,y);x,y=x[k],y[k]
    kk=[];cells=set()
    for i,(a,b) in enumerate(zip(x,y)):
        q=(int(a//4.2),int(b//4.2))
        if q not in cells: cells.add(q);kk.append(i)
    x,y=x[kk],y[kk];print('temple trees',len(x));zone=np.sin(x/61+2*np.sin(y/83))+np.sin(y/47)
    plant(x,y,np.clip(rng.lognormal(2.12,.42,len(x))*(1+.22*zone),2.5,24),dict(ever0=.13,ever1=.15,ever2=.10,ever3=.10,ever4=.13,ever5=.12,cyp0=.06,cyp1=.07,cyp2=.04,pine0=.02,pine1=.02,euc0=.03,euc1=.02,gold0=.015,gold1=.015,rust0=.01),5,'temple',tilt=.09)
    n=26000;xs,ys=rng.uniform(-1560,-520,n),rng.uniform(800,1800,n);k=keep(xs,ys,np.ones(n))&(bil(ndv,xs,ys,10.)>.24)&CLR(xs,ys);plant(xs[k],ys[k],rng.lognormal(.75,.42,k.sum()).clip(.7,5),dict(ever2=.4,ever5=.35,ever3=.15,rust0=.10),6,'under');wheat=lambda x,y:np.random.default_rng(5).random(len(x))>E_('PT',1.)*np.clip(1.1+1.3*(np.sin(x/83+2*np.sin(y/131))+np.sin(y/71+1.7*np.sin(x/157))),.12,2.4);trees(700,600,3000) if E_('PT',1.)>=1 else trees(700,600,3000,skip=wheat,mix=dict(ever0=.24,ever1=.17,ever2=.23,ever3=.18,ever4=.06,cyp1=.012,pine0=.02,gold0=.03,rust0=.05),hm=1.62);nq=520;xq,yq=rng.uniform(-1010,-560,nq),rng.uniform(820,1130,nq);kq=np.sin(xq/23+2*np.sin(yq/37))+np.sin(yq/19)+rng.normal(0,.5,nq)>-.2;plant(xq[kq],yq[kq],rng.lognormal(1.85,.35,kq.sum()).clip(3,13),dict(ever0=.2,ever1=.2,ever4=.2,ever5=.12,cyp1=.10,rust0=.05,gold0=.06,euc0=.07),16,'village');forest((9000,-6500,15500,3500),1/900.);
    LM=Lamps((-700,0,1500,2400));apply(vis=E_('PV',6500),H=E_('PH',120.),gain=E_('PG',.85),patch=E_('PP',.42));from roof import smoke;eye=(-1262.,1285.);smoke([(a,b,float(ground(np.array([a]),np.array([b]))[0])+5.,c,eye) for a,b,c in((-905.,1040.,1.3),(-760.,1010.,1.7),(-560.,1180.,2.0),(-420.,1330.,2.4),(-330.,1050.,2.2),(-60.,1420.,3.0),(120.,1190.,3.2),(420.,1010.,3.6))],wind=(-.5,.7))
    # down the temple axis at sunrise: off the foot of the mountain, over the grove, toward the three towers and the lit mist
    C=np.array([-954.,1247.]);h=math.radians(97.);u=np.array([math.sin(h),math.cos(h)]);v=np.array([math.cos(h),-math.sin(h)]);run=lambda t:7.5*t+.45*t*t;H0=gz(*(C-330*u))
    cam=lambda t:(*(C-(340-run(t))*u+v*(1.6*math.sin(.75*t)+.9*noise1(t,2,.3))),H0+43-9*smooth(t,0,4.2)+5.*smooth(t,3.8,7.5)+.5*noise1(t,3,.5))
    look=lambda t:(*(C+u*40+v*(50+5*noise1(t,5,.2)-.9*run(t)*.12)),z+36+3*noise1(t,6,.3)+2.5*math.sin(.6*t));upd=lambda t:([p.update(t,lambda x,y:float(ground(np.atleast_1d(float(x)),np.atleast_1d(float(y)))[0])+.17) for p in PP],LM.update(t,cam(t)))
    return Shot(cam,look,44,lambda t:.035*noise1(t,7,.3),upd,dur=7,shut=.05)
def street_shot():
    import avenue;return avenue.avenue_shot()
def crest_shot():
    import mist;return mist.mist_shot()
def roof_shot():
    import roof;return roof.roof_shot()
def coda_shot():
    import wake;return wake.wake_shot(True)
def cloth_shot():
    import dye;return dye.dye_shot()
def shade_shot():
    import shade;return shade.shade_shot()
def feet_shot():
    import feet;return feet.feet_shot()
def weed_shot():
    import weed;return weed.weed_shot()
def reed_shot():
    import reed;return reed.reed_shot()
def tower_shot():
    import tower;return tower.tower_shot()
def gate_shot():
    import ascent;return ascent.gate_shot()
def fly_shot():
    import ascent;return ascent.gate_shot(1)
def flya_shot():
    """the hundred metres of Yu'er Road before fly_shot: the same scene thirteen seconds earlier"""
    import lib,ascent;lib.FO[0]=312;q=ascent.gate_shot(1);d=lambda g:(lambda t:g(t-13.));return Shot(d(q.cam),d(q.look),q.lens,d(q.roll),d(q.upd),(d(q.dof[0]),q.dof[1]),dur=13.,shut=q.shut,fog=dict(vis=q.fog['vis'],town={**q.fog['town'],'clk':-312}) if q.fog else q.fog)
def rise_shot():
    import ascent;return ascent.gate_shot(2)
def leaf_shot():
    import wake;return wake.wake_shot()
def perch_shot():
    import perch;return perch.perch_shot()
def sip_shot():
    import sip;return sip.sip_shot()
SHOTS={'perch':perch_shot,'sip':sip_shot,'mere':mere_shot,'flya':flya_shot,'fly':fly_shot,'rise':rise_shot,'gate':gate_shot,'tower':tower_shot,'reed':reed_shot,'weed':weed_shot,'feet':feet_shot,'shade':shade_shot,'coda':coda_shot,'roof':roof_shot,'crest':crest_shot,'leaf':leaf_shot,'cloth':cloth_shot,'street':street_shot,'lake':lake_shot,'town':town_shot,'pagoda':pagoda_shot}
if __name__=='__main__':
    n,fr,out=sys.argv[1:4];fr=[int(q) for q in fr.split(',') if q] if ',' in fr else list(range(int(fr.split('-')[0]),int(fr.split('-')[-1])+1));W,H,N=[int(q) for q in (sys.argv[4] if len(sys.argv)>4 else '960x540x32').split('x')];t=time.time();reset();__import__('lib').CENTRE[0]=n not in('crest','feet');CN=__import__('census') if os.environ.get('CENSUS') and not os.path.exists(f'/home/user/bird-world/v2/making/census/{n}.try') else None;CN and CN.listen();S=SHOTS[n]();__import__('lib').orphans();print('built',round(time.time()-t,1),flush=True)
    if CN:
        try: CN.count(n)
        except Exception as e: print('frame census failed',repr(e)[:200],flush=True)
    S.run(fr,out,W,H,N)
