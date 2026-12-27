"""bake_people.py - Rocketbox people (MIT): own skinning in numpy. Motion clips give world rotations per bone; each body keeps its own bone lengths. Output: vertex loops per person and clip."""
import bpy,numpy as np,glob,os,sys,re,cv2
from mathutils import Matrix
RB='/home/user/microsoft/microsoft-rocketbox/Assets/';O='/home/user/bird-world/v2/people/'
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def imp(f): reset();bpy.ops.wm.fbx_import(filepath=f);return next(o for o in bpy.data.objects if o.type=='ARMATURE')
def clip(f):
    a=imp(f);act=a.animation_data.action;r=[int(round(q)) for q in act.frame_range];names=[b.name for b in a.data.bones];mw=a.matrix_world.copy();G=[];s=bpy.context.scene
    for fr in range(r[0],r[1]+1): s.frame_set(fr);G.append([np.array(mw@a.pose.bones[n].matrix) for n in names])
    return names,np.array(G,'f8'),s.render.fps
def norm(M): return M/np.linalg.norm(M,axis=-2,keepdims=True)
def body(f):
    a=imp(f);mw=a.matrix_world.copy();names=[b.name for b in a.data.bones];par=[names.index(b.parent.name) if b.parent else -1 for b in a.data.bones];R0=np.array([np.array(mw@b.matrix_local) for b in a.data.bones]);V,W,B,F,U,MI,mats=[],[],[],[],[],[],[];nv=0
    for o in [o for o in bpy.data.objects if o.type=='MESH' and o.vertex_groups]:
        me=o.data;me.calc_loop_triangles();v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);m=np.array(o.matrix_world);v=v.reshape(-1,3)@m[:3,:3].T+m[:3,3];w=np.zeros((len(v),4));b=np.zeros((len(v),4),int);gi={g.index:names.index(g.name) for g in o.vertex_groups if g.name in names}
        for i,q in enumerate(me.vertices):
            g=sorted([(e.weight,gi[e.group]) for e in q.groups if e.group in gi],reverse=True)[:4]
            for k,(ww,bb) in enumerate(g): w[i,k]=ww;b[i,k]=bb
        w/=w.sum(1,keepdims=True).clip(1e-9);T=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('vertices',T);L=np.empty(len(T),'i4');me.loop_triangles.foreach_get('loops',L);uv=np.empty(len(me.loops)*2);me.uv_layers.active.data.foreach_get('uv',uv);pm=np.empty(len(me.loop_triangles),'i4');me.loop_triangles.foreach_get('material_index',pm);F.append(T.reshape(-1,3)+nv);U.append(uv.reshape(-1,2)[L].reshape(-1,3,2));MI.append(pm+len(mats));mats+=[q.name for q in me.materials];V.append(v);W.append(w);B.append(b);nv+=len(v)
    return names,par,R0,np.concatenate(V),np.concatenate(W),np.concatenate(B),np.concatenate(F),np.concatenate(U),np.concatenate(MI),mats
def pose(bd,cl):
    """bone orientation from the clip, joint offsets from the body"""
    names,par,R0,V,W,B=bd[:6];names=[q.replace('Bip02','Bip01') for q in names];cn,G,fps=cl;ix={n:i for i,n in enumerate(cn)};n=len(names);nf=len(G);rot0=norm(R0[:,:3,:3]);P=np.zeros((nf,n,3));Q=np.zeros((nf,n,3,3));off=np.zeros((n,3));sk=np.linalg.norm(R0[:,:3,0],axis=1)
    for i in range(n): off[i]=np.linalg.inv(rot0[par[i]])@(R0[i,:3,3]-R0[par[i],:3,3]) if par[i]>=0 else R0[i,:3,3]
    pel=next(i for i,q in enumerate(names) if q.endswith('Pelvis'));hz=R0[pel,2,3]
    for i in range(n):
        if names[i] in ix: Q[:,i]=norm(G[:,ix[names[i]],:3,:3])
        else: Q[:,i]=Q[:,par[i]]@(np.linalg.inv(rot0[par[i]])@rot0[i]) if par[i]>=0 else rot0[i]
        P[:,i]=P[:,par[i]]+np.einsum('fij,j->fi',Q[:,par[i]],off[i]) if par[i]>=0 else off[i]
        if i==pel:
            g=G[:,ix[names[i]],:3,3];P[:,i]=g*(hz/np.median(g[:,2]))
    S=np.einsum('fbij,bjk->fbik',Q,np.linalg.inv(rot0));T=P-np.einsum('fbij,bj->fbi',S,R0[:,:3,3]);out=np.zeros((nf,len(V),3))
    for k in range(4): out+=W[None,:,k,None]*(np.einsum('fvij,vj->fvi',S[:,B[:,k]],V)+T[:,B[:,k]])
    feet=[i for i,q in enumerate(names) if q.endswith('L Foot') or q.endswith('R Foot')];return out,P[:,pel],P[:,feet]
def textures(d,code):
    from PIL import Image
    for t in glob.glob(d+'/Textures/*.tga')+glob.glob(d+'/Textures/*.png'):
        n=os.path.basename(t).lower();p=O+'tex/'+n.rsplit('.',1)[0]+'.png'
        if os.path.exists(p) or 'specular' in n or 'wrinkle' in n: continue
        Image.open(t).resize((1024,1024),Image.LANCZOS).save(p)
if __name__=='__main__':
    C={}
    for f in sorted(glob.glob(RB+'Animations/*/*.fbx')): n=os.path.basename(f)[:-8];C[n]=clip(f);print(n,C[n][1].shape,C[n][2],flush=True)
    for f in sorted(glob.glob(RB+'Avatars/*/*/Export/*[0-9].fbx')):
        nm=os.path.basename(f)[:-4]
        if os.path.exists(O+f'npz/{nm}.npz'): continue
        bd=body(f);sex='f' if 'Female' in nm else 'm';textures(os.path.dirname(os.path.dirname(f)),nm);D=dict(F=bd[6].astype('i4'),U=bd[7].astype('f4'),M=bd[8].astype('i4'),mats=np.array(bd[9]))
        for c in C:
            if c[0]!=sex: continue
            v,pel,ft=pose(bd,C[c]);D['v_'+c]=v.astype('f4');D['p_'+c]=pel;D['f_'+c]=ft
        np.savez(O+f'npz/{nm}.npz',**D);print(nm,bd[3].shape,'h',round(float(np.ptp(D['v_'+[c for c in C if c[0]==sex][0]][0][:,2])),2),bd[9],flush=True)
