// render.h — Embree scene, light transport, denoising
#pragma once
#include "mats.h"
#include <embree4/rtcore.h>
#include <OpenImageDenoise/oidn.hpp>
struct Proto{Mesh*m;RTCScene s=nullptr;RTCGeometry g=nullptr;};
struct Group{vector<M34>x0,x1;vector<u32>proto,seed;u32 mask=0xff;bool moving=true;void add(int p,const M34&a,const M34&b,u32 s){x0.push_back(a);x1.push_back(b);proto.push_back(p);seed.push_back(s);}void add(int p,const M34&a,u32 s){add(p,a,a,s);}void clear(){x0.clear();x1.clear();proto.clear();seed.clear();}size_t n()const{return proto.size();}};
enum{RAY_CAM=1,RAY_SHADOW=2};
struct Camera{V3 p0,p1;V3 r0,u0,f0,r1,u1,f1;float fov=70,aper=0,focus=5;float expo=1;};
struct Pano{int w=0,h=0;float e0,e1;vector<float>d;bool load(const char*f){FILE*F=fopen(f,"rb");if(!F)return false;int k[2];float e[2];if(fread(k,4,2,F)!=2||fread(e,4,2,F)!=2){fclose(F);return false;}w=k[0];h=k[1];e0=e[0];e1=e[1];d.resize((size_t)w*h*4);size_t r=fread(d.data(),4,d.size(),F);fclose(F);return r==d.size();}
 void at(V3 dir,float*o)const{float az=atan2f(dir.y,dir.x)/(2*PI)+.5f,el=asinf(clampf(dir.z,-1,1));float u=az*w-.5f,v=clampf((e1-el)/(e1-e0))*(h-1);int x=(int)floorf(u),y=min((int)v,h-2);float a=u-x,b=v-y;for(int c=0;c<4;c++){auto g=[&](int i,int j){return d[((size_t)j*w+((i%w)+w)%w)*4+c];};o[c]=mixf(mixf(g(x,y),g(x+1,y),a),mixf(g(x,y+1),g(x+1,y+1),a),b);}}};
struct Probes{V3 o;float cell=1;int nx=0,ny=0,nz=0;vector<V3>c;/*4 per probe: L1 SH*/bool ok=false;
 V3 irr(V3 p,V3 n)const{V3 q=(p+n*(.35f*cell)-o)/cell;float x=clampf(q.x,0,nx-1.001f),y=clampf(q.y,0,ny-1.001f),z=clampf(q.z,0,nz-1.001f);int i=x,j=y,k=z;float a=x-i,b=y-j,d=z-k;V3 s[4];for(int m=0;m<8;m++){float w=(m&1?a:1-a)*(m&2?b:1-b)*(m&4?d:1-d);const V3*e=&c[4*(((size_t)(k+(m>>2&1))*ny+(j+(m>>1&1)))*nx+i+(m&1))];for(int t=0;t<4;t++)s[t]+=e[t]*w;}
  return vmax(s[0]*(.282095f*PI)+(s[1]*n.x+s[2]*n.y+s[3]*n.z)*(.488603f*2.094395f),s[0]*.06f);}
 bool in(V3 p)const{V3 q=(p-o)/cell;return q.x>-1&&q.y>-1&&q.z>-1&&q.x<nx&&q.y<ny&&q.z<nz;}};
struct Scene{RTCDevice dev;vector<Proto>pr;vector<Group*>gr;vector<RTCGeometry>gg;RTCScene top=nullptr;V3 sun=norm(V3(.8f,-.5f,.45f)),sunE=V3(4.6f,3.95f,3.15f);float sunR=.0062f;Pano pano;Probes pb;float haze=.006f;V3 ambSky=V3(.30f,.42f,.62f);float glit=0,time=0,fill=1.22f,probeLeafDist=2.5f,nearClip=.02f;
 Scene(){dev=rtcNewDevice("threads=4");top=rtcNewScene(dev);}
 int addProto(Mesh*m,bool dyn=false){Proto p;p.m=m;p.s=rtcNewScene(dev);p.g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);rtcSetGeometryMask(p.g,0xffffffff);if(dyn)rtcSetGeometryBuildQuality(p.g,RTC_BUILD_QUALITY_REFIT);else rtcSetSceneBuildQuality(p.s,RTC_BUILD_QUALITY_HIGH);upload(p);rtcAttachGeometry(p.s,p.g);rtcCommitScene(p.s);pr.push_back(p);return pr.size()-1;}
 void upload(Proto&p){float*v=(float*)rtcSetNewGeometryBuffer(p.g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,12,p.m->P.size());memcpy(v,p.m->P.data(),12*p.m->P.size());u32*i=(u32*)rtcSetNewGeometryBuffer(p.g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,p.m->tris());memcpy(i,p.m->idx.data(),12*p.m->tris());rtcCommitGeometry(p.g);}
 void refit(int k){Proto&p=pr[k];float*v=(float*)rtcGetGeometryBufferData(p.g,RTC_BUFFER_TYPE_VERTEX,0);memcpy(v,p.m->P.data(),12*p.m->P.size());rtcUpdateGeometryBuffer(p.g,RTC_BUFFER_TYPE_VERTEX,0);rtcCommitGeometry(p.g);rtcCommitScene(p.s);}
 void reload(int k){Proto&p=pr[k];rtcReleaseScene(p.s);rtcReleaseGeometry(p.g);p.s=rtcNewScene(dev);p.g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);rtcSetGeometryMask(p.g,0xffffffff);upload(p);rtcAttachGeometry(p.s,p.g);rtcCommitScene(p.s);}
 void commit(){if(top)rtcReleaseScene(top);top=rtcNewScene(dev);rtcSetSceneBuildQuality(top,RTC_BUILD_QUALITY_MEDIUM);vector<RTCScene>sc;for(auto&p:pr)sc.push_back(p.s);
  for(size_t k=0;k<gr.size();k++){Group&g=*gr[k];if(!g.n())continue;size_t n=g.n();for(auto*v:{&g.x0,&g.x1})v->reserve(n+2);g.proto.reserve(n+4);RTCGeometry G=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_INSTANCE_ARRAY);rtcSetGeometryInstancedScenes(G,sc.data(),sc.size());rtcSetGeometryTimeStepCount(G,g.moving?2:1);
   rtcSetSharedGeometryBuffer(G,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT,g.proto.data(),0,4,n);rtcSetSharedGeometryBuffer(G,RTC_BUFFER_TYPE_TRANSFORM,0,RTC_FORMAT_FLOAT3X4_COLUMN_MAJOR,g.x0.data(),0,sizeof(M34),n);if(g.moving)rtcSetSharedGeometryBuffer(G,RTC_BUFFER_TYPE_TRANSFORM,1,RTC_FORMAT_FLOAT3X4_COLUMN_MAJOR,g.x1.data(),0,sizeof(M34),n);
   rtcSetGeometryMask(G,g.mask);rtcCommitGeometry(G);rtcAttachGeometryByID(top,G,k);rtcReleaseGeometry(G);}
  rtcCommitScene(top);}
 bool hit(V3 o,V3 d,float tn,float tf,float time,HitIn&h,u32 mask=RAY_CAM,bool coh=false)const{RTCRayHit r;r.ray.org_x=o.x;r.ray.org_y=o.y;r.ray.org_z=o.z;r.ray.dir_x=d.x;r.ray.dir_y=d.y;r.ray.dir_z=d.z;r.ray.tnear=tn;r.ray.tfar=tf;r.ray.time=time;r.ray.mask=mask;r.ray.id=0;r.ray.flags=0;r.hit.geomID=RTC_INVALID_GEOMETRY_ID;r.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;RTCIntersectArguments a;rtcInitIntersectArguments(&a);if(coh)a.flags=RTC_RAY_QUERY_FLAG_COHERENT;rtcIntersect1(top,&r,&a);
  if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;decode(o,d,r.ray.tfar,time,r.hit.instID[0],r.hit.instPrimID[0],r.hit.primID,r.hit.u,r.hit.v,V3(r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z),h);return true;}
 void decode(V3 o,V3 d,float tf,float time,u32 inst,u32 i,u32 t,float u,float v,V3 ng,HitIn&h)const{const Group&g=*gr[inst];const Mesh&m=*pr[g.proto[i]].m;const u32*q=&m.idx[3*t];float w=1-u-v;M34 X=g.x0[i];if(g.moving){const M34&Y=g.x1[i];X.a=mix(X.a,Y.a,time);X.b=mix(X.b,Y.b,time);X.c=mix(X.c,Y.c,time);X.p=mix(X.p,Y.p,time);}
  h.dist=tf;h.P=o+d*tf;h.rd=d;h.Ng=X.nrm(ng);V3 n=m.N[q[0]]*w+m.N[q[1]]*u+m.N[q[2]]*v;h.Pl=V3();h.Ns=dot(n,n)>1e-8f?X.nrm(n):h.Ng;if(dot(h.Ng,d)>0)h.Ng=-h.Ng;if(dot(h.Ns,h.Ng)<0)h.Ns=-h.Ns;
  h.uv.x=m.uv[q[0]].x*w+m.uv[q[1]].x*u+m.uv[q[2]].x*v;h.uv.y=m.uv[q[0]].y*w+m.uv[q[1]].y*u+m.uv[q[2]].y*v;h.col=m.col[q[0]]*w+m.col[q[1]]*u+m.col[q[2]]*v;h.mat=m.mat[t];h.id=m.id[t];h.seed=g.seed[i];}
 bool occ(V3 o,V3 d,float tf,float time,u32 mask=RAY_SHADOW)const{RTCRay r;r.org_x=o.x;r.org_y=o.y;r.org_z=o.z;r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;r.tnear=.0008f;r.tfar=tf;r.time=time;r.mask=mask;r.flags=0;r.id=0;rtcOccluded1(top,&r);return r.tfar<0;}
 V3 sky(V3 d)const{if(pano.w){float o[4];V3 e=d;pano.at(e,o);V3 c(o[0],o[1],o[2]);return c;}
  float z=max(d.z,0.f);V3 c=mix(V3(.62f,.76f,.95f),V3(.10f,.23f,.60f),powf(z,.45f));float s=max(dot(d,sun),0.f);c+=V3(1.f,.82f,.55f)*(.55f*powf(s,24)+.18f*powf(s,5));if(d.z<0)c=V3(.32f,.30f,.27f)*.7f;return c;}
 V3 sunTo(V3 P,V2 x)const{V3 t,b;basis(sun,t,b);float r=sunR*sqrtf(x.x),a=2*PI*x.y;return norm(sun+t*(r*cosf(a))+b*(r*sinf(a)));}
 // outgoing direct sunlight toward -rd
 bool sunTerm(const Surf&s,V3 rd,V2 x,bool spec,V3&f,V3&so,V3&w,float eps)const{w=sunTo(s.P,x);float c=dot(s.N,w),cg=dot(s.Ng,w);bool tr=lum(s.trans)>0;if(cg>0){float cc=max(c,0.f);if(cc<=0&&!tr)return false;f=s.refl*(INVPI*cc);if(spec&&s.spec>0&&cc>0){V3 H=norm(w-rd);float nh=max(dot(s.N,H),0.f),a=sqr(s.rough),d=a*a/(PI*sqr(nh*nh*(a*a-1)+1)),vh=max(dot(H,w),0.f),F=s.F0+(1-s.F0)*powf(1-vh,5);float k=a*.5f;float nv=max(-dot(s.N,rd),.05f);float g=1/((cc*(1-k)+k)*(nv*(1-k)+k)*4);V3 sc=s.mat==M_METAL?s.refl:V3(1);f+=sc*(s.spec*F*d*g*cc);}}else if(tr)f=s.trans*(INVPI*fabsf(c));else return false;
  if(lum(f)<1e-5f)return false;so=s.P+s.Ng*(cg>0?eps:-eps);f=f*sunE;return true;}
 static float epsOf(const Surf&s,float dist){return s.mat==M_LEAF?.0012f:.003f+1.2e-4f*dist;}
 V3 direct(const Surf&s,V3 rd,V2 x,float time,bool spec=true,float dist=0)const{V3 f,so,w;if(!sunTerm(s,rd,x,spec,f,so,w,epsOf(s,dist)))return V3();return occ(so,w,1e4f,time)?V3():f;}
 V3 amb(V3 P,V3 n)const{if(pb.ok&&pb.in(P))return pb.irr(P,n)*fill;float up=n.z*.5f+.5f;return (ambSky*1.9f)*(.25f+.75f*up)+V3(.40f,.34f,.27f)*(1-up)*.8f;}
 V3 bounce(V3 o,V3 d,float time,Rng&g,float tmax=1e4f)const{HitIn h;if(!hit(o,d,.0008f,tmax,time,h,RAY_CAM))return sky(d);h.dist+=20;Surf s;shade(h,s);V3 L=direct(s,d,V2{g.f(),g.f()},time,false);L+=s.refl*amb(s.P,s.N)*INVPI;if(lum(s.trans)>0)L+=s.trans*amb(s.P,-s.N)*INVPI;return L+s.emis;}
 struct Px{V3 c,a,n;float z;};
 Px sample(V3 o,V3 d,float time,Rng&g,V2 x1,V2 x2,bool dead=false)const{Px p;HitIn h;if(!hit(o,d,nearClip,1e5f,time,h,RAY_CAM,true)){p.c=skyLive(d);p.a=vmin1(p.c);p.n=V3(0,0,0);p.z=1e4f;return p;}
  Surf s;shade(h,s);p.z=h.dist;p.n=s.N;p.a=s.refl+s.trans;V3 L=s.emis;
  if(s.mirror){float c=max(-dot(d,s.N),0.f);float F=s.F0+(1-s.F0)*powf(1-c,5);V3 rf=d-s.N*(2*dot(d,s.N));rf=norm(rf+g.sph()*.01f);L+=bounce(s.P+s.Ng*.002f,rf,time,g)*F;p.a=V3(F+.03f);}
  L+=direct(s,d,x1,time);
  if((s.mat==M_LEAF||s.mat==M_FOLIAGE)&&(h.dist>probeLeafDist)){L+=s.refl*amb(s.P,s.N)*INVPI+s.trans*amb(s.P,-s.N)*INVPI;p.c=L;return p;}
  float lr=lum(s.refl),lt=lum(s.trans),pt=lt/(lr+lt+1e-6f);bool tr=g.f()<pt;V3 n=tr?-s.N:s.N;V3 t,b;basis(n,t,b);float r=sqrtf(x2.x),a=2*PI*x2.y;V3 w=t*(r*cosf(a))+b*(r*sinf(a))+n*sqrtf(max(0.f,1-x2.x));V3 ng=tr?-s.Ng:s.Ng;if(dot(w,ng)<=0)w=norm(w-ng*(2*dot(w,ng)));V3 Li=bounce(s.P+ng*.0012f,w,time,g);float l=lum(Li);if(l>6)Li=Li*(6/l);L+=Li*(tr?s.trans/pt:s.refl/(1-pt));
  p.c=L;return p;}
 static V3 vmin1(V3 c){return V3(min(c.x,1.f),min(c.y,1.f),min(c.z,1.f));}
 std::function<V3(V3)> live;V3 skyLive(V3 d)const{return live?live(d):sky(d);}
 // light cache: two bounces of irradiance on a regular grid
 void bakeProbes(V3 lo,V3 hi,float cell,int rays,int iters){Probes q;q.o=lo;q.cell=cell;q.nx=int((hi.x-lo.x)/cell)+1;q.ny=int((hi.y-lo.y)/cell)+1;q.nz=int((hi.z-lo.z)/cell)+1;size_t N=(size_t)q.nx*q.ny*q.nz;q.c.assign(N*4,V3());pb.ok=false;V3 sa=ambSky;ambSky=V3(.02f,.025f,.03f);for(int it=0;it<iters;it++){Probes nx=q;pfor(q.nz*q.ny,[&](int r){int j=r%q.ny,k=r/q.ny;for(int i=0;i<q.nx;i++){V3 P=lo+V3(i,j,k)*cell;Rng g(hash2(i*7+k*131071,j+it*977));V3 s[4];float ph=g.f()*6.28f;int back=0;for(int m=0;m<rays;m++){float z=1-2*(m+.5f)/rays,a=m*2.399963f+ph,e=sqrtf(1-z*z);V3 d(e*cosf(a),e*sinf(a),z);HitIn h;V3 L;if(!hit(P,d,0.f,1e4f,.5f,h,RAY_CAM))L=sky(d);else{h.dist+=20;Surf u;shade(h,u);L=direct(u,d,V2{g.f(),g.f()},.5f,false);L+=u.refl*(it?q.irr(u.P,u.N):amb(u.P,u.N))*INVPI;if(lum(u.trans)>0)L+=u.trans*(it?q.irr(u.P,-u.N):amb(u.P,-u.N))*INVPI;}
     s[0]+=L*.282095f;s[1]+=L*(.488603f*d.x);s[2]+=L*(.488603f*d.y);s[3]+=L*(.488603f*d.z);}for(int m=0;m<4;m++)nx.c[4*(((size_t)k*q.ny+j)*q.nx+i)+m]=s[m]*(4*PI/rays);}});q=nx;}
  pb=q;pb.ok=true;ambSky=sa;}
};
struct Film{int w,h;vector<V3>c,a,n;vector<float>z;void init(int W,int H){w=W;h=H;c.assign(w*h,V3());a=c;n=c;z.assign(w*h,0);}};
inline V3 camDir(const Camera&c,float t,float sx,float sy,V3&r,V3&u,V3&f){r=norm(mix(c.r0,c.r1,t));f=norm(mix(c.f0,c.f1,t));u=norm(cross(r,f));return f+r*sx+u*sy;}
// sun shafts: average sun visibility along the view, computed coarsely and smoothed
struct Shaft{int w=0,h=0;vector<float>v;float dens=.003f,maxD=70,far=2.2e-4f;float at(float x,float y)const{float u=x*w-.5f,t=y*h-.5f;int X=(int)floorf(u),Y=(int)floorf(t);float a=u-X,b=t-Y;auto g=[&](int i,int j){return v[min(max(j,0),h-1)*w+min(max(i,0),w-1)];};return mixf(mixf(g(X,Y),g(X+1,Y),a),mixf(g(X,Y+1),g(X+1,Y+1),a),b);}};
inline float lensK(float sx,float sy,float fov){float r2=sx*sx+sy*sy;return 1-.055f*(r2-.6f)*sstep(60,95,fov);}
inline void shafts(Scene&S,const Camera&C,int W,int H,Shaft&F,int steps,u32 seed){int q=5,w=(W+q-1)/q,h=(H+q-1)/q;F.w=w;F.h=h;F.v.assign(w*h,0);float th=tanf(C.fov*PI/360),asp=(float)H/W;
 pfor(h,[&](int y){for(int x=0;x<w;x++){float sx=2*(x+.5f)/w-1,sy=(1-2*(y+.5f)/h)*asp,k=lensK(sx,sy,C.fov);V3 r,u,f;V3 d=norm(camDir(C,.5f,sx*th*k,sy*th*k,r,u,f)),o=mix(C.p0,C.p1,.5f);HitIn hh;Rng g(hash2(y*w+x,seed));float D=S.hit(o,d,.10f,F.maxD,.5f,hh)?max(hh.dist,2.f):F.maxD;float a=0,ww=0,j=g.f();for(int i=0;i<steps;i++){float t=D*(i+j)/steps;float e=expf(-F.dens*t);ww+=e;if(!S.occ(o+d*t,S.sun,1e4f,.5f))a+=e;}F.v[y*w+x]=a/ww;}});
 for(int pass=0;pass<2;pass++){vector<float>o(w*h);pfor(h,[&](int y){for(int x=0;x<w;x++){float s=0,W2=0;for(int k=-6;k<=6;k++){int X=pass?x:min(max(x+k,0),w-1),Y=pass?min(max(y+k,0),h-1):y;float g=expf(-k*k/11.f);s+=F.v[Y*w+X]*g;W2+=g;}o[y*w+x]=s/W2;}});F.v.swap(o);}}
struct Lens{const Camera&C;const Shaft&V;const Scene&S;
 V3 air(V3 c,V3 d,float z,float u,float v)const{float mu=dot(d,S.sun);if(z<9e3f){float D=min(z,V.maxD);float T1=expf(-V.dens*D),far=max(0.f,z-20);V3 Tf=vexp(V3(.75f,1.f,1.55f)*(-V.far*far));auto hg=[&](float e){return (1-e*e)/(4*PI*powf(1+e*e-2*e*mu,1.5f));};float ph=.6f*hg(.70f)+.4f*hg(.12f);V3 a=S.sunE*(ph*V.at(u,v))+S.ambSky*V3(.36f,.31f,.25f);V3 sk=V3(.36f,.52f,.80f)*.80f+V3(1.f,.85f,.62f)*(.42f*powf(max(mu,0.f),6));return (c*Tf+sk*V3(1-Tf.x,1-Tf.y,1-Tf.z))*T1+a*(1-T1);}
  float T1=expf(-V.dens*V.maxD*.35f),ph=.075f*(1-.49f)/powf(1.49f-1.4f*mu,1.5f);return c*T1+S.sunE*(ph*V.at(u,v)*(1-T1));}};
inline void renderFrame(Scene&S,const Camera&C,Film&F,const Shaft&V,int spp,u32 seed){int W=F.w,H=F.h;float th=tanf(C.fov*PI/360),asp=(float)H/W;const int B=16;int bx=(W+B-1)/B,by=(H+B-1)/B;Lens L{C,V,S};spp=min(spp,64);
 pfor(bx*by,[&](int b){int X=b%bx*B,Y=b/bx*B;alignas(64) RTCRayHit16 r;alignas(64) RTCRay16 q;alignas(64) int vm[16];for(int y=Y;y<min(Y+B,H);y++)for(int x=X;x<min(X+B,W);x++){V3 c,a,n;float z=0;u32 ps=hash2(y*W+x,seed);int hits=0;
  for(int s0=0;s0<spp;s0+=16){int N=min(16,spp-s0);V3 O[16],Dr[16],col[16],sf[16];float tm[16],uu[16],vv[16];int pm=-1;float pd=0;V3 pn,pi,pt;
   for(int k=0;k<16;k++){vm[k]=k<N?-1:0;if(k>=N)continue;int s=s0+k;V2 j=sobol2(s,hash2(ps,11)),l=sobol2(s,hash2(ps,12));float t=sobol2(s,hash2(ps,15)).x;float u01=(x+j.x)/W,v01=(y+j.y)/H,sx=2*u01-1,sy=(1-2*v01)*asp,kk=lensK(sx,sy,C.fov)*th;sx*=kk;sy*=kk;V3 rr,uv,ff;V3 d=camDir(C,t,sx,sy,rr,uv,ff);V3 o=mix(C.p0,C.p1,t);if(C.aper>0){float w=C.aper*sqrtf(l.x),e=2*PI*l.y;V3 off=rr*(w*cosf(e))+uv*(w*sinf(e));V3 fp=o+d*C.focus;o+=off;d=fp-o;}d=norm(d);O[k]=o;Dr[k]=d;tm[k]=t;uu[k]=u01;vv[k]=v01;
    r.ray.org_x[k]=o.x;r.ray.org_y[k]=o.y;r.ray.org_z[k]=o.z;r.ray.dir_x[k]=d.x;r.ray.dir_y[k]=d.y;r.ray.dir_z[k]=d.z;r.ray.tnear[k]=S.nearClip;r.ray.tfar[k]=1e5f;r.ray.time[k]=t;r.ray.mask[k]=RAY_CAM;r.ray.id[k]=k;r.ray.flags[k]=0;r.hit.geomID[k]=RTC_INVALID_GEOMETRY_ID;r.hit.instID[0][k]=RTC_INVALID_GEOMETRY_ID;}
   RTCIntersectArguments ia;rtcInitIntersectArguments(&ia);ia.flags=RTC_RAY_QUERY_FLAG_COHERENT;rtcIntersect16(vm,S.top,&r,&ia);
   bool any=false;for(int k=0;k<N;k++){int s=s0+k;q.tfar[k]=-1;vm[k]=0;V3 d=Dr[k];sf[k]=V3();
    if(r.hit.geomID[k]==RTC_INVALID_GEOMETRY_ID){V3 e=S.skyLive(d);col[k]=e;z+=400;a+=Scene::vmin1(e);continue;}
    hits++;HitIn h;S.decode(O[k],d,r.ray.tfar[k],tm[k],r.hit.instID[0][k],r.hit.instPrimID[0][k],r.hit.primID[k],r.hit.u[k],r.hit.v[k],V3(r.hit.Ng_x[k],r.hit.Ng_y[k],r.hit.Ng_z[k]),h);Surf f;shade(h,f);float eps=Scene::epsOf(f,h.dist);z+=min(h.dist,400.f);n+=f.N;V3 al=f.refl+f.trans;V3 Lo=f.emis;Rng g(hash2(ps,s+100));V2 x1=sobol2(s,hash2(ps,13)),x2=sobol2(s,hash2(ps,14));
    if(f.mirror){float ct=max(-dot(d,f.N),0.f);float Fr=f.F0+(1-f.F0)*powf(1-ct,5);V3 rf=norm(d-f.N*(2*dot(d,f.N))+g.sph()*.01f);Lo+=S.bounce(f.P+f.Ng*eps,rf,tm[k],g)*Fr;al=V3(Fr+.03f);}
    a+=al;V3 so,sw;if(S.sunTerm(f,d,x1,true,sf[k],so,sw,eps)){any=true;vm[k]=-1;q.org_x[k]=so.x;q.org_y[k]=so.y;q.org_z[k]=so.z;q.dir_x[k]=sw.x;q.dir_y[k]=sw.y;q.dir_z[k]=sw.z;q.tnear[k]=.0006f;q.tfar[k]=1e4f;q.time[k]=tm[k];q.mask[k]=RAY_SHADOW;q.flags[k]=0;q.id[k]=k;}else sf[k]=V3();
    if((f.mat==M_LEAF||f.mat==M_FOLIAGE)&&h.dist>S.probeLeafDist||h.dist>32)Lo+=f.refl*S.amb(f.P,f.N)*INVPI+f.trans*S.amb(f.P,-f.N)*INVPI;
    else if(spp>=8&&(s&1)&&h.dist>1.2f){Lo=V3(-1,0,0);/*reuse partner's bounce below*/}
    else{float lr=lum(f.refl),lt=lum(f.trans),pt=lt/(lr+lt+1e-6f);bool tr=g.f()<pt;V3 nn=tr?-f.N:f.N;V3 t,bb;basis(nn,t,bb);float rr=sqrtf(x2.x),an=2*PI*x2.y;V3 w=t*(rr*cosf(an))+bb*(rr*sinf(an))+nn*sqrtf(max(0.f,1-x2.x));V3 ng=tr?-f.Ng:f.Ng;if(dot(w,ng)<=0)w=norm(w-ng*(2*dot(w,ng)));V3 Li=S.bounce(f.P+ng*eps,w,tm[k],g);float l=lum(Li);if(l>5)Li=Li*(5/l);Lo+=Li*(tr?f.trans/pt:f.refl/(1-pt));}
    if(Lo.x<0){ // demodulated reuse of the previous sample's indirect light when it hit the same kind of surface
     if(k>0&&pm==f.mat&&pd>0&&fabsf(pd-h.dist)<.12f*h.dist+.05f&&dot(pn,f.N)>.8f)Lo=V3(pi.x*f.refl.x,pi.y*f.refl.y,pi.z*f.refl.z)+pt*0.f;else Lo=f.refl*S.amb(f.P,f.N)*INVPI+f.trans*S.amb(f.P,-f.N)*INVPI;}
    else if(!f.mirror){pm=f.mat;pd=h.dist;pn=f.N;pi=V3(Lo.x/max(f.refl.x,.01f),Lo.y/max(f.refl.y,.01f),Lo.z/max(f.refl.z,.01f));}
    col[k]=Lo;}
   if(any)rtcOccluded16(vm,S.top,&q);
   for(int k=0;k<N;k++){V3 e=col[k];float zz=r.hit.geomID[k]==RTC_INVALID_GEOMETRY_ID?1e4f:r.ray.tfar[k];if(vm[k]&&q.tfar[k]>=0)e+=sf[k];e=L.air(e,Dr[k],zz,uu[k],vv[k]);float l1=lum(e);if(l1>14)e=e*(14/l1);c+=e;}}
  int i=y*W+x;float k=1.f/spp;F.c[i]=c*k;F.a[i]=a*k;F.n[i]=n*k;F.z[i]=z*k;}});}
struct Denoiser{oidn::DeviceRef dev;Denoiser(){dev=oidn::newDevice(oidn::DeviceType::CPU);dev.set("numThreads",4);dev.commit();}
 void run(Film&F,bool pre=true){int w=F.w,h=F.h;vector<V3>o(w*h);if(pre){for(auto*v:{&F.a,&F.n}){auto f=dev.newFilter("RT");const char*nm=v==&F.a?"albedo":"normal";f.setImage(nm,v->data(),oidn::Format::Float3,w,h);f.setImage("output",v->data(),oidn::Format::Float3,w,h);f.set("quality",oidn::Quality::Balanced);f.commit();f.execute();}}
  auto f=dev.newFilter("RT");f.setImage("color",F.c.data(),oidn::Format::Float3,w,h);f.setImage("albedo",F.a.data(),oidn::Format::Float3,w,h);f.setImage("normal",F.n.data(),oidn::Format::Float3,w,h);f.setImage("output",o.data(),oidn::Format::Float3,w,h);f.set("hdr",true);f.set("cleanAux",pre);f.set("quality",getenv("DNFAST")?oidn::Quality::Balanced:oidn::Quality::High);f.commit();f.execute();const char*e;if(dev.getError(e)!=oidn::Error::None)fprintf(stderr,"OIDN %s\n",e);F.c.swap(o);}};
