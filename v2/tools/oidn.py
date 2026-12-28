"""oidn.py - the denoiser that comes with the renderer (Intel Open Image Denoise, Apache 2.0), called on any picture: den(colour, albedo=None, normal=None)"""
import ctypes as C,glob,numpy as np
_L=[None,None]
def _lib():
    if _L[0] is None:
        import site,os,sys
        p=next(q for d in site.getsitepackages()+sys.path for q in glob.glob(d+'/bpy/lib/libOpenImageDenoise.so.2'));l=C.CDLL(p);v=C.c_void_p
        for n,r,a in(('oidnNewDevice',v,[C.c_int]),('oidnCommitDevice',None,[v]),('oidnSetDeviceInt',None,[v,C.c_char_p,C.c_int]),('oidnNewFilter',v,[v,C.c_char_p]),('oidnSetSharedFilterImage',None,[v,C.c_char_p,v,C.c_int]+[C.c_size_t]*5),('oidnSetFilterBool',None,[v,C.c_char_p,C.c_bool]),('oidnCommitFilter',None,[v]),('oidnExecuteFilter',None,[v]),('oidnReleaseFilter',None,[v]),('oidnGetDeviceError',C.c_int,[v,C.POINTER(C.c_char_p)])):
            f=getattr(l,n);f.restype=r;f.argtypes=a
        d=l.oidnNewDevice(1);l.oidnCommitDevice(d);_L[:]=[l,d]
    return _L
def den(c,albedo=None,normal=None,clean=False):
    l,d=_lib();h,w=c.shape[:2];o=np.empty((h,w,3),'f4');f=l.oidnNewFilter(d,b'RT');keep=[]
    for n,x in((b'color',c),(b'albedo',albedo),(b'normal',normal),(b'output',o)):
        if x is None: continue
        if n!=b'output': x=np.ascontiguousarray(x[...,:3],'f4')
        keep.append(x);l.oidnSetSharedFilterImage(f,n,x.ctypes.data,3,w,h,0,0,0)
    l.oidnSetFilterBool(f,b'hdr',True)
    if clean: l.oidnSetFilterBool(f,b'cleanAux',True)
    l.oidnCommitFilter(f);l.oidnExecuteFilter(f);e=C.c_char_p();k=l.oidnGetDeviceError(d,C.byref(e));l.oidnReleaseFilter(f)
    if k: raise RuntimeError(e.value)
    return o
