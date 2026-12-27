// plants.h — ginkgo leaves, spur-shoot twigs, limbs, whole trees
#pragma once
#include "mesh.h"
struct LeafShape{float half,rad,notch,notchW,curl,cup,wave,pet;u32 seed;};
inline LeafShape randLeaf(Rng&r){LeafShape s;s.half=r.r(.95f,1.32f);s.rad=r.r(.040f,.058f);s.notch=r.f()<.72f?r.r(.18f,.5f):r.r(0,.08f);s.notchW=r.r(.05f,.13f);s.curl=r.r(-.5f,.7f);s.cup=r.r(-.35f,.55f);s.wave=r.r(.02f,.09f);s.pet=r.r(.035f,.062f);s.seed=r.n();return s;}
// point on blade: th in [-1,1], v in [0,1]; petiole runs along +X from the origin
inline V3 leafPt(const LeafShape&s,float th,float v){float a=th*s.half;float edge=1.f-.13f*th*th*th*th;edge*=1-s.notch*expf(-sqr(th/s.notchW));edge*=1+.05f*n1(th*7.f+3,s.seed)+.022f*n1(th*23.f,s.seed+9);
 float rr=s.rad*v*edge;V3 p(cosf(a)*rr,sinf(a)*rr,0);float q=v*v;p.z=s.rad*(s.cup*q*th*th*.55f+s.curl*q*.42f+s.wave*sinf(th*8.f+s.seed%7)*q);p.x+=s.pet;p.z+=0;return p;}
inline void addLeaf(Mesh&m,const LeafShape&s,const M34&x,int nr,int nt,u32 id,bool petiole=true){int b=m.P.size();
 for(int i=0;i<=nr;i++)for(int j=0;j<=nt;j++){float v=powf((float)i/nr,.8f),th=2.f*j/nt-1;V3 p=leafPt(s,th,max(v,.02f));V3 e1=leafPt(s,th+.02f,max(v,.05f))-leafPt(s,th-.02f,max(v,.05f)),e2=leafPt(s,th,min(v+.05f,1.f))-leafPt(s,th,max(v-.05f,.02f));m.v(x.pt(p),{.5f+.5f*th,v},V3(s.rad/.05f),x.nrm(norm(cross(e2,e1))));}
 for(int i=0;i<nr;i++)for(int j=0;j<nt;j++){int a=b+i*(nt+1)+j;if(i==0)m.tri(a,a+nt+1,a+nt+2,M_LEAF,id);else m.quad(a,a+nt+1,a+nt+2,a+1,M_LEAF,id);}
 if(petiole&&nr<3){float w=.0010f;int k=m.v(x.pt(V3(0,w,0)),{.5f,-1},V3(1),x.nrm(V3(0,0,1)));m.v(x.pt(V3(0,-w,0)),{.5f,-1},V3(1),x.nrm(V3(0,0,1)));m.v(x.pt(V3(s.pet*1.05f,-w,0)),{.5f,-1},V3(1),x.nrm(V3(0,0,1)));m.v(x.pt(V3(s.pet*1.05f,w,0)),{.5f,-1},V3(1),x.nrm(V3(0,0,1)));m.quad(k,k+1,k+2,k+3,M_LEAF,id);}
 else if(petiole){float w=.0011f;V3 q[3]={V3(0,0,0),V3(s.pet*.5f,0,-.004f),V3(s.pet*1.03f,0,0)};int k=m.P.size();for(int i=0;i<3;i++){m.v(x.pt(q[i]+V3(0,w,0)),{.5f,-1},V3(1),x.nrm(V3(0,0,1)));m.v(x.pt(q[i]-V3(0,w,0)),{.5f,-1},V3(1),x.nrm(V3(0,0,1)));m.v(x.pt(q[i]+V3(0,0,w)),{.5f,-1},V3(1),x.nrm(V3(0,1,0)));}
  for(int i=0;i<2;i++)for(int e=0;e<3;e++){int a=k+i*3+e,c=k+i*3+(e+1)%3;m.quad(a,a+3,c+3,c,M_LEAF,id);}}}
struct TwigLeaf{M34 at;LeafShape s;float phase,flex;};
// a long shoot along +Z (local -Y is "down") carrying short spurs with 3-5 leaves each
struct Twig{Mesh wood;vector<TwigLeaf>lv;int nr,nt;Mesh mesh;float length;
 void build(u32 seed,int nr_,int nt_,int woodSeg){nr=nr_;nt=nt_;Rng r(seed);length=r.r(.42f,.66f);vector<V3>p;vector<float>rad;int n=9;V3 off;for(int i=0;i<n;i++){float t=(float)i/(n-1);p.push_back(off+V3(0,-.10f*t*t*length,t*length));rad.push_back(mixf(.0048f,.0018f,t));off+=V3(r.r(-.009f,.009f),r.r(-.009f,.009f),0);}
  wood.tube(p,rad,woodSeg,M_BARK,V3(1),1,.25f);float z=.05f,az=r.r(0,6.28f);
  while(z<length){float t=z/length;int k=min(int(t*(n-1)),n-2);V3 q=mix(p[k],p[k+1],t*(n-1)-k);az+=2.4f+r.r(-.4f,.4f);V3 d=norm(V3(cosf(az),sinf(az)*.8f+.25f,.35f));float sl=r.r(.008f,.024f);V3 e=q+d*sl;
   wood.tube({q,q+d*sl*.5f,e},{.0028f,.0034f,.0036f},woodSeg,M_BARK,V3(.85f),2,.3f);int c=3+r.i(3);if(r.f()<.10f)c=1;float a0=r.r(0,6.28f);
   for(int j=0;j<c;j++){float a=a0+j*2*PI/c+r.r(-.4f,.4f);V3 t1,t2;basis(d,t1,t2);V3 out=norm(d*r.r(.25f,.9f)+(t1*cosf(a)+t2*sinf(a))*r.r(.7f,1.1f)+V3(0,-r.r(.25f,.8f),0));
     V3 up=norm(V3(r.g()*.45f,1.f,r.g()*.45f));V3 nn=norm(up-out*dot(up,out));M34 m;m.a=out;m.c=nn;m.b=cross(nn,out);m.p=e;TwigLeaf L;L.at=m;L.s=randLeaf(r);L.phase=r.r(0,100);L.flex=r.r(.5f,1.5f);lv.push_back(L);}
   z+=r.r(.026f,.048f);}
  {for(int j=0;j<3;j++){TwigLeaf L;V3 out=norm(V3(r.g()*.6f,-.3f+r.g()*.4f,1));V3 up=norm(V3(r.g()*.3f,1,r.g()*.3f));V3 nn=norm(up-out*dot(up,out));L.at.a=out;L.at.c=nn;L.at.b=cross(nn,out);L.at.p=p.back();L.s=randLeaf(r);L.phase=r.r(0,100);L.flex=r.r(.5f,1.5f);lv.push_back(L);}}
  pose(0,.2f);}
 void pose(float t,float w){mesh=wood;for(size_t i=0;i<lv.size();i++){auto&l=lv[i];float f=l.phase;float a=.55f*w*l.flex*(n1(t*2.3f+f,3)+.6f*n1(t*5.1f+f,5)),b=.7f*w*l.flex*(n1(t*2.9f+f,7)+.6f*n1(t*6.7f+f,11)),c=.8f*w*l.flex*(n1(t*3.7f+f,13)+.5f*n1(t*8.3f+f,17));addLeaf(mesh,l.s,l.at*Ry(b)*Rz(a)*Rx(c),nr,nt,10+i);}}};
struct TwigRef{M34 x;u32 var;float ph;};
struct Limb{V3 base;Mesh wood;int proto=-1;vector<TwigRef>tw;float L;V3 dir;};
// all foliage of one limb merged into a single deforming mesh
struct LimbSkin{Mesh m;Limb*l;vector<Twig>*tv;u32 seed;
 static void skel(const Mesh&src,Mesh&dst,const M34&x,size_t&k){for(size_t i=0;i<src.P.size();i++,k++){dst.P[k]=x.pt(src.P[i]);dst.N[k]=x.vec(src.N[i]);}}
 void build(Limb&L,vector<Twig>&T_,u32 sd){l=&L;tv=&T_;seed=sd;m=Mesh();m.add(L.wood,M34());int id=100;for(auto&t:L.tw){m.add(T_[t.var].mesh,t.x,id);id+=80;}for(auto&n:m.N)n=dot(n,n)>0?norm(n):n;}
 M34 twigX(const TwigRef&t,float tm,float w)const{float f=t.ph,k=.16f*w;V3 p=t.x.p;float reach=len(p)/max(l->L,.5f);V3 off=V3(n1(tm*1.1f+seed%50,41),n1(tm*1.3f+seed%50,43),.5f*n1(tm*1.7f+seed%50,47))*(.045f*w*reach*reach);
  float a=k*(n1(tm*1.7f+f,21)+.5f*n1(tm*3.9f+f,23)),b=k*(n1(tm*1.9f+f,27)+.5f*n1(tm*4.3f+f,29));M34 r=t.x;r.p=V3();M34 q=R(V3(1,0,0),a)*R(V3(0,0,1),b)*r;q.p=p+off;return q;}
 void pose(float tm,float w){size_t k=0;for(size_t i=0;i<l->wood.P.size();i++,k++){V3 p=l->wood.P[i];float reach=len(p)/max(l->L,.5f);m.P[k]=p+V3(n1(tm*1.1f+seed%50,41),n1(tm*1.3f+seed%50,43),.5f*n1(tm*1.7f+seed%50,47))*(.045f*w*reach*reach);}for(auto&t:l->tw){M34 x=twigX(t,tm,w);skel((*tv)[t.var].mesh,m,x,k);}}};
struct Tree{Mesh trunk;vector<LimbSkin>skin;int proto=-1;vector<Limb>limb;float H;};
inline void placeTwig(Limb&l,Rng&r,V3 p,V3 d,int nv){d=norm(d);V3 up(0,0,1);V3 y=norm(up-d*dot(up,d)+V3(r.g(),r.g(),r.g())*.15f);y=norm(y-d*dot(y,d));M34 m;m.c=d;m.b=y;m.a=cross(y,d);m.p=p;float s=r.r(.85f,1.2f);TwigRef t;t.x=m*S(s);t.var=r.i(nv);t.ph=r.r(0,100);l.tw.push_back(t);}
inline Tree makeTree(u32 seed,int nTwigVar,float H,float crownBase,float Rmax,float dens=1){Rng r(seed);Tree t;t.H=H;
 vector<V3>tp;vector<float>tr;V3 o;int n=34;float lean=r.r(-.02f,.02f),lean2=r.r(-.02f,.02f);for(int i=0;i<n;i++){float h=(float)i/(n-1);tp.push_back(V3(lean*h*H+.05f*n1(h*5,seed),lean2*h*H+.05f*n1(h*5+9,seed),h*H*.94f));float rr=.135f*(H/11)*(1-h*.93f)+.008f;if(h<.06f)rr*=1+.55f*sqr(1-h/.06f);tr.push_back(rr);}
 t.trunk.tube(tp,tr,20,M_BARK,V3(1),seed%89,.16f);for(size_t q=0;q<t.trunk.tris();q++){V3 c=(t.trunk.P[t.trunk.idx[3*q]]+t.trunk.P[t.trunk.idx[3*q+1]]+t.trunk.P[t.trunk.idx[3*q+2]])/3.f;if(c.z<1.12f)t.trunk.mat[q]=M_WHITEWASH;}
 auto trunkAt=[&](float z){float f=clampf(z/(H*.94f))*(n-1);int k=min((int)f,n-2);return mix(tp[k],tp[k+1],f-k);};
 float z=crownBase,az=r.r(0,6.28f);while(z<H*.97f){float h=(z-crownBase)/(H-crownBase);float R=Rmax*(h<.22f?mixf(.72f,1.f,h/.22f):powf(max(0.f,1-(h-.22f)/.78f),.50f))+.30f;az+=2.39996f+r.r(-.35f,.35f);R*=r.r(.76f,1.14f)*(.80f+.46f*sinf(az)*(sinf(az)>0?1.f:.9f));
  float inc=mixf(1.24f,.50f,powf(h,1.1f))+r.r(-.12f,.12f);Limb l;l.base=trunkAt(z);l.L=R/max(sinf(inc),.45f);l.L=min(l.L,Rmax*1.5f);V3 d(cosf(az)*sinf(inc),sinf(az)*sinf(inc),cosf(inc));l.dir=d;
  int m=max(5,int(l.L/.28f));vector<V3>p;vector<float>rr;V3 q,dd=d;V3 side=norm(cross(d,V3(0,0,1)));float r0=min(.012f+.0125f*l.L,.06f);for(int i=0;i<=m;i++){float f=(float)i/m;p.push_back(q);rr.push_back(mixf(r0,.0045f,powf(f,.8f)));dd=norm(dd+V3(r.g(),r.g(),r.g())*.075f+V3(0,0,.022f));q+=dd*(l.L/m);}
  l.wood.tube(p,rr,9,M_BARK,V3(1),seed%89+1,.18f);
  int sgn=1;for(float s=.16f;s<1;s+=(r.r(.22f,.34f)/l.L)/dens){int k=min(int(s*m),m-1);V3 b=mix(p[k],p[k+1],s*m-k),ax=norm(p[k+1]-p[k]);sgn=-sgn;V3 sd=norm(cross(ax,V3(0,0,1)))*(float)sgn;float bl=min(1.25f,(1-s)*l.L*.55f+.28f)*r.r(.7f,1.2f);V3 bd=norm(ax*r.r(.5f,.9f)+sd*r.r(.6f,1.f)+V3(0,0,r.r(-.15f,.55f)));
   vector<V3>bp;vector<float>br;V3 c=b;int bm=max(3,int(bl/.16f));for(int i=0;i<=bm;i++){bp.push_back(c);br.push_back(mixf(min(.011f,rr[k]*.75f),.003f,(float)i/bm));c+=bd*(bl/bm);bd=norm(bd+V3(r.g(),r.g(),r.g())*.10f+V3(0,0,.03f));}
   l.wood.tube(bp,br,6,M_BARK,V3(.92f),seed%89+2,.15f);
   for(int i=1;i<=bm;i++){V3 a=norm(bp[i]-bp[i-1]);V3 s2=norm(cross(a,V3(0,0,1)))*(i&1?1.f:-1.f);if(i==bm)placeTwig(l,r,bp[i],a+V3(r.g(),r.g(),r.g())*.15f,nTwigVar);else placeTwig(l,r,bp[i],a*r.r(.3f,.8f)+s2*r.r(.5f,1.f)+V3(0,0,r.r(-.35f,.45f)),nTwigVar);}}
  placeTwig(l,r,p.back(),dd,nTwigVar);for(int i=0;i<3;i++)placeTwig(l,r,p[m-1-i%max(1,m-1)],dd+r.sph()*.8f,nTwigVar);
  t.limb.push_back(std::move(l));z+=r.r(.20f,.36f)*mixf(1.f,.8f,h)*(H/11)/sqrtf(dens);}
 return t;}
