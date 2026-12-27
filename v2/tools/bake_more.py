"""bake_more.py - extra gaits and gestures for the street cast (people/npzx), and a few more bodies"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/tools');from bake_people import *
os.makedirs(O+'npzx',exist_ok=True)
OLD=('walk_neutral_01','walk_stroll_01','cell_phone_textmessage','gestic_talk_neutral_02','gestic_talk_relaxed_01','idle_look_around_01','take_picture');C={}
for f in sorted(glob.glob(RB+'Animations/*/*.fbx')):
    n=os.path.basename(f)[:-8];C[n]=clip(f)
    if 'walk' not in n: C[n]=(C[n][0],C[n][1][:330],C[n][2])
    print(n,C[n][1].shape,flush=True)
F={os.path.basename(f)[:-4]:f for f in glob.glob(RB+'Avatars/*/*/Export/*[0-9].fbx')}
have=[os.path.basename(f)[:-4] for f in glob.glob(O+'npz/*.npz')]
for nm in sorted(set(have)|{q for q in('Gardener_Male_01','Wood_Male_01','Female_Adult_11','Business_Female_02') if q in F}):
    if os.path.exists(O+f'npzx/{nm}.npz') or nm not in F: continue
    bd=body(F[nm]);sex='f' if 'Female' in nm else 'm';textures(os.path.dirname(os.path.dirname(F[nm])),nm);A={};B={}
    for c in C:
        if c[0]!=sex: continue
        if c[2:] in OLD and nm in have: continue
        v,pel,ft=pose(bd,C[c]);D=A if c[2:] in OLD else B;D['v_'+c]=v.astype('f4');D['p_'+c]=pel;D['f_'+c]=ft
    if nm not in have: np.savez(O+f'npz/{nm}.npz',F=bd[6].astype('i4'),U=bd[7].astype('f4'),M=bd[8].astype('i4'),mats=np.array(bd[9]),**A)
    np.savez(O+f'npzx/{nm}.npz',**B);print(nm,bd[3].shape,list(B),flush=True)
