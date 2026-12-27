// mats.h — surface appearance
#pragma once
#include "mesh.h"
struct Surf{V3 P,N,Ng;V3 refl,trans,emis;float rough=.8f,F0=.04f,spec=0;u8 mat=0;bool mirror=false;};
struct TexSet{Tex bark,barkD,plaster,plaster2,wood,wood2,stone,cobble,granite,rock,tile,panels,signs;}; extern TexSet TX;
struct HitIn{V3 P,Pl,Ng,Ns;V2 uv;V3 col;u8 mat;u32 id,seed;float dist;V3 rd;};
inline V3 tri3(const Tex&t,V3 p,V3 n,float s){V3 a(fabsf(n.x),fabsf(n.y),fabsf(n.z));if(a.z>=a.x&&a.z>=a.y)return t.at(p.x*s,p.y*s);if(a.x>=a.y)return t.at(p.y*s,-p.z*s);return t.at(p.x*s,-p.z*s);}
inline float cellEdge(float u,float v,float&id,float jx){float y=floorf(v);float uu=u+fract(sinf(y*12.9898f)*43758.5f)*jx;float x=floorf(uu);id=hf((u32)(int)x*7919u,(u32)(int)y);float a=uu-x,b=v-y;return min(min(a,1-a),min(b,1-b));}
// dichotomous venation: every vein splits in two as it runs outward
inline float veins(float u,float v,float&major){float l=log2f(1+max(v,0.f)*26.f)+1.3f;int i=(int)l;float t=l-i,cells=(float)(1<<i);float c=fract(u*cells);float d=fabsf(fabsf(c-.5f)-.25f*sstep(.05f,.75f,t))/cells*(v+.03f);major=d;return d;}
inline float gTime=0,gHero=0; // film-wide: world time, and how directly the sun stands behind the companion leaf
inline float veinsN(float u,float v,float add){float l=log2f(1+max(v,0.f)*26.f)+add;int i=(int)l;float t=l-i,cells=(float)(1<<i);float c=fract(u*cells);return fabsf(fabsf(c-.5f)-.25f*sstep(.05f,.75f,t))/cells*(v+.03f);}
inline void shade(const HitIn&h,Surf&s){V3 P=h.P;s.P=P;s.mat=h.mat;s.Ng=h.Ng;s.N=h.Ns;s.refl=h.col;s.trans=V3(0,0,0);s.emis=V3(0,0,0);u32 sd=hash2(h.seed,h.id);float r0=u2f(sd),r1=hf(sd,1),r2=hf(sd,2);
 switch(h.mat){
 case M_LEAF:{float u=h.uv.x,v=h.uv.y;if(v<-.01f){s.refl=V3(.50f,.40f,.10f);s.trans=V3(.16f,.12f,.02f);return;}
  V3 lemon(.86f,.70f,.085f),gold(.83f,.57f,.045f),amber(.66f,.36f,.032f),green(.44f,.54f,.075f);V3 c=mix(lemon,gold,r0);if(r1>.90f)c=mix(c,amber,(r1-.90f)*5.f);else if(r1<.10f)c=mix(c,green,(.10f-r1)*6.5f);
  if(h.col.y<.5f&&h.col.x>1.5f){float g=expf(-sqr((v-.18f)/.33f))*(.75f+.25f*cosf((u-.5f)*5));c=mix(lemon,V3(.30f,.47f,.06f),clampf(g*1.05f));} // the companion leaf keeps a green heart
  float th=1;if(h.dist<6.f){float d=veinsN(u,v,1.9f);float w=.0015f,k=.75f*expf(-sqr(d/w))+.25f*expf(-sqr(d/.004f));float fade=sstep(6.f,2.5f,h.dist);
   float cellTex=vn3(V3(u*420*(v+.1f),v*160,(float)(sd%97)));c=c*(1+fade*(.16f*(cellTex-.5f)));th=1-fade*.36f*k;c=mix(c,c*V3(.90f,.84f,.60f),k*fade*.7f);
   float br=vn3(V3(u*9,v*7,(float)(sd%61)));float edge=sstep(.86f,1.f,v+.12f*(br-.5f));c=mix(c,V3(.40f,.20f,.045f),edge*fade*.65f*sstep(.35f,.8f,r2));float sp=sstep(.80f,.86f,vn3(V3(u*30,v*22,(float)(sd%131))));c=mix(c,V3(.33f,.17f,.05f),sp*fade*.5f*r2);
   if(h.dist<2.5f&&dot(h.Ns,h.Ns)>0){float e=.0010f;float g=.6f*(expf(-sqr(veinsN(u+e,v,1.9f)/w))-expf(-sqr(d/w)));V3 t,b;basis(s.N,t,b);s.N=norm(s.N+t*g*.55f);}}
  if(h.col.y<.5f&&h.col.x>1.5f){ // seen from a hand's breadth: light standing in living tissue
   float near=sstep(.9f,.25f,h.dist);float uw=u+.0035f*vn3(V3(u*14,v*5,3))*near;float d=veinsN(uw,v,2.35f);float vn=expf(-sqr(d/.00075f)),halo=expf(-sqr(d/.0026f));float cel=vn3(V3(u*900*(v+.12f),v*330,7)),cel2=vn3(V3(u*260*(v+.12f),v*90,17)),cloud=fbm(V3(u*7,v*5,2),3);
   float g=expf(-sqr((v-.16f)/.34f))*(.75f+.25f*cosf((u-.5f)*5));V3 base=mix(V3(.93f,.655f,.040f),V3(.34f,.50f,.040f),clampf(g*1.15f+(cloud-.5f)*.25f));base=mix(base,V3(.93f,.52f,.030f),sstep(.72f,1.f,v+.16f*(cloud-.5f))*.6f);
   float dens=1+near*(.20f*(cel-.5f)+.16f*(cel2-.5f)-.29f*vn-.08f*halo);base=mix(base,base*V3(.93f,.80f,.55f),near*vn*.62f);float sp=0;{for(int k=0;k<9;k++){float su=hf(77,k),sv=.35f+.6f*hf(78,k),sr=.0035f+.007f*sqr(hf(79,k));float dx=(u-su)*(v+.03f)*2.44f,dy=v-sv;float q=sqrtf(dx*dx+dy*dy)/sr;sp=max(sp,sstep(1.25f,.7f,q+.25f*(cel-.5f)));}}dens*=1-.55f*sp;base=mix(base,V3(.45f,.22f,.03f),sp*.7f);
   s.refl=base*V3(.60f,.58f,.60f);s.trans=base*V3(.84f,.78f,.45f)*dens;if(gHero>0){V3 q=P*17.f+V3(0,gTime*.10f,-gTime*.07f);float dp=sstep(.30f,.62f,fbm(q,3)+.10f*n1(gTime*.5f,77));s.emis=s.trans*V3(1.46f,1.26f,1.0f)*(gHero*mixf(.26f,.80f,dp));}
   s.rough=.42f;s.spec=.35f;return;}
  s.refl=c*V3(.60f,.58f,.60f);s.trans=c*V3(.80f,.74f,.42f)*th*.95f;if(h.id==99)s.emis=c*V3(.21f,.185f,.15f); // leaves in the air catch every bit of light
  s.rough=.42f;s.spec=.55f;return;}
 case M_BARK:{V3 t=TX.bark.at(h.uv.x*2,h.uv.y*1.1f+r0);float l=lum(t);s.refl=mix(V3(.125f,.105f,.088f),V3(.36f,.325f,.285f),clampf(l*3.2f))*h.col;float mo=fbm(P*1.7f,3);s.refl=mix(s.refl,V3(.20f,.22f,.12f),sstep(.60f,.80f,mo)*.45f);if(h.dist<8&&dot(h.Ns,h.Ns)>0){float e=.004f;float dx=lum(TX.barkD.at(h.uv.x*2+e,h.uv.y*1.1f+r0))-lum(TX.barkD.at(h.uv.x*2,h.uv.y*1.1f+r0)),dy=lum(TX.barkD.at(h.uv.x*2,h.uv.y*1.1f+r0+e))-lum(TX.barkD.at(h.uv.x*2,h.uv.y*1.1f+r0));V3 tt,b;basis(s.N,tt,b);s.N=norm(s.N-(tt*dx+b*dy)*2.2f);}return;}
 case M_PLASTER:{V3 t=tri3(TX.plaster,P,h.Ng,.42f);float l=lum(t);float a=fbm(P*V3(.7f,.7f,1.6f),4),st=fbm(V3(P.x*5.f,P.y*5.f,P.z*.55f),3);V3 c=V3(.80f,.785f,.75f)*mixf(.90f,1.05f,clampf(l*1.4f));c=c*mixf(.90f,1.03f,a);c=mix(c,c*V3(.80f,.80f,.78f),sstep(.54f,.78f,st)*.55f);float gz=h.uv.y;/* height above ground in m when provided */if(gz>=0&&gz<1.3f){float k=(1-gz/1.3f)*sstep(.3f,.65f,fbm(P*2.3f,3)+.35f*(1-gz/1.3f));c=mix(c,V3(.42f,.40f,.35f),k*.62f);}if(h.dist>45){float q=hf(h.seed,91);c=mix(c,c*mix(V3(.92f,.86f,.76f),V3(.80f,.82f,.84f),hf(h.seed,92)),q*.8f);}s.refl=c*h.col;return;}
 case M_TILE:{float a=fbm(P*1.3f,3);V3 c=mix(V3(.105f,.115f,.125f),V3(.235f,.245f,.25f),clampf(r0*.75f+(a-.5f)*.9f));if(r1>.90f)c=c*V3(1.25f,1.15f,1.0f);float mo=sstep(.56f,.72f,fbm(P*3.1f,3));c=mix(c,V3(.24f,.235f,.13f),mo*.32f);c=c*mixf(.8f,1.12f,vn3(P*47.f));s.refl=c*h.col;s.rough=.55f;s.spec=.35f;return;}
 case M_WOOD:{V3 t=TX.wood.at(h.uv.x*.8f+r0,h.uv.y*.35f+r1);float l=lum(t);s.refl=h.col*mixf(.45f,1.35f,clampf(l*4.f))*mixf(.85f,1.12f,r2);s.rough=.5f;s.spec=.3f;return;}
 case M_PAVE:{float id;float a=P.x,b=P.y;float e=cellEdge(a/.62f,b/.42f,id,1.f);V3 t=TX.granite.at(P.x*.55f+id*3,P.y*.55f);float l=lum(t);V3 c=mix(V3(.30f,.295f,.285f),V3(.47f,.455f,.43f),id*.65f+.25f*l);c=c*mixf(.72f,1.18f,clampf(l*2.2f));float g=sstep(.012f,.035f,e);c=mix(V3(.10f,.095f,.085f),c,g);float w=fbm(P*.35f,3);c=c*mixf(.82f,1.08f,w);s.refl=c*h.col;s.rough=.45f;s.spec=.35f*g;s.N=norm(s.N+V3((l-.35f)*.10f,(id-.5f)*.03f,0));return;}
 case M_BRICK:{V3 q=fabsf(h.Ng.y)>.5f?V3(P.x,P.z,0):(fabsf(h.Ng.x)>.5f?V3(P.y,P.z,0):V3(P.x,P.y,0));float id;float bh=h.id>=5&&h.id<=7?.17f:(h.id==8?.30f:.085f);float e=cellEdge(q.x/(bh*(h.id==8?1.9f:3.3f)),q.y/bh,id,1.f);V3 t=tri3(TX.rock,P,h.Ng,1.3f);float l=lum(t);V3 c=mix(V3(.27f,.262f,.24f),V3(.44f,.415f,.365f),id*.8f+.2f*l);c=c*mixf(.8f,1.12f,clampf(l*2));c=c*mixf(.80f,1.08f,fbm(P*.6f,3));c=mix(V3(.50f,.485f,.45f),c,sstep(.03f,.10f,e));s.refl=c*h.col;return;}
 case M_WHITEWASH:{V3 t=TX.bark.at(h.uv.x*2,h.uv.y*1.1f);float l=lum(t);s.refl=V3(.70f,.69f,.65f)*mixf(.72f,1.05f,clampf(l*4.f));return;}
 case M_ASPHALT:{if(fabsf(P.y)<.065f&&fract(P.x/6.f)<.40f){float w=fbm(P*7.f,3);s.refl=mix(V3(.55f,.55f,.53f),V3(.2f,.2f,.2f),sstep(.5f,.75f,w));return;}float n=vn3(P*90.f);float w=fbm(P*.5f,3);s.refl=V3(.152f,.178f,.196f)*mixf(.75f,1.25f,n)*mixf(.8f,1.2f,w);s.spec=.2f;s.rough=.6f;return;}
 case M_KERB:case M_STONE:{V3 t=tri3(TX.rock,P,h.Ng,.55f);float l=lum(t);s.refl=mix(V3(.20f,.195f,.185f),V3(.50f,.48f,.45f),clampf(l*2.4f))*h.col*mixf(.85f,1.1f,r0);return;}
 case M_CLOTH:{float w=vn3(P*220.f);s.refl=h.col*mixf(.86f,1.08f,w)*mixf(.9f,1.06f,fbm(P*9.f,2));s.trans=h.col*.06f;return;}
 case M_INDIGO:{float u=h.uv.x,v=h.uv.y;u32 k=h.id%5;float w=0;V3 ind(.022f,.055f,.20f);float wob=fbm(V3(u*6,v*6,(float)k),3)-.5f;
  auto flower=[&](float cu,float cv,float R,int pet){float dx=u-cu,dy=v-cv;float r=sqrtf(dx*dx+dy*dy)/R+wob*.16f,a=atan2f(dy,dx);float p=.62f+.30f*cosf(a*pet);float ring=expf(-sqr((r-p)/.055f))+expf(-sqr((r-p*.62f)/.05f))+expf(-sqr((r-p*.28f)/.05f))+.5f*expf(-sqr((r-1.1f)/.03f));return ring*(.65f+.35f*vn3(V3(a*14,r*22,(float)k)));};
  if(k==0){w=flower(.5f,.5f*floorf(v*2+0)+.25f+0.f,.42f,8);}else if(k==1){float gu=fract(u*4+.5f*((int)floorf(v*4)&1))-.5f,gv=fract(v*4)-.5f;float r=sqrtf(gu*gu+gv*gv)+wob*.12f;w=expf(-sqr((r-.27f)/.045f))+expf(-sqr(r/.07f));}else if(k==2){w=flower(.5f,.5f,.46f,6)+(expf(-sqr((min(u,1-u)-.05f)/.012f))+expf(-sqr((min(v,1-v)-.04f)/.01f)))*.8f;}else if(k==3){float s1=sinf((u+wob*.12f)*38)*sinf((v*2+wob*.12f)*38);w=sstep(.55f,.9f,s1)+flower(.5f,.5f,.30f,5);}else{float z=fabsf(fract(v*7+.0f)-.5f)*2;float q=fabsf(fract(u*5)-.5f)*2;w=expf(-sqr((z-q+wob*.3f)/.10f));}
  w=clampf(w);V3 c=mix(ind,V3(.62f,.70f,.80f),w*.92f);c=c*mixf(.8f,1.2f,fbm(V3(u*9,v*9,3.f+k),3));s.refl=c*h.col;s.trans=c*V3(.35f,.40f,.50f);return;}
 case M_PANEL:{s.refl=TX.panels.at((h.uv.x*.985f+.0075f+(h.id%8))/8.f,(h.uv.y*.985f+.0075f+(h.id/8%4))/4.f)*h.col;s.refl=s.refl*mixf(.86f,1.06f,fbm(P*2.2f,3));return;}
 case M_SIGN:{s.refl=TX.signs.at((h.uv.x*.99f+.005f+(h.id%4))/4.f,(h.uv.y*.98f+.01f+(h.id/4%8))/8.f)*h.col;s.rough=.4f;s.spec=.3f;return;}
 case M_GLASS:s.refl=V3(.018f,.021f,.024f);s.mirror=true;s.F0=.06f;return;
 case M_METAL:s.refl=h.col;s.rough=.28f;s.spec=2.f;return;
 case M_GRASS:{float a=fbm(P*.8f,3);if(P.x>-150){s.refl=mix(V3(.20f,.19f,.10f),V3(.12f,.155f,.06f),a);return;}
  float gx=P.x/44+.35f*n1(P.y*.01f,3),gy=P.y/19;int j=(int)floorf(gy);gx+=.37f*(j%5);int i=(int)floorf(gx);float id=hf(i*31+7,j);V3 c=id<.38f?V3(.105f,.175f,.045f):(id<.66f?V3(.26f,.225f,.10f):(id<.84f?V3(.17f,.20f,.06f):V3(.20f,.145f,.09f)));float row=.88f+.12f*sinf(P.y*7.f);c=c*(row*mixf(.8f,1.2f,a));float ed=min(min(fract(gx),1-fract(gx))*44,min(fract(gy),1-fract(gy))*19);c=mix(V3(.13f,.14f,.06f),c,sstep(.2f,.9f,ed));s.refl=c;return;}
 case M_FOLIAGE:{float a=r0;V3 c=mix(V3(.080f,.118f,.036f),V3(.165f,.185f,.055f),a);if(r1>.93f)c=V3(.30f,.24f,.06f);s.refl=c*h.col;s.trans=c*V3(1.0f,1.15f,.4f)*h.col*.8f;s.spec=.3f;s.rough=.45f;return;}
 case M_LANTERN:s.refl=V3(.55f,.045f,.025f)*h.col;s.trans=V3(.35f,.03f,.012f);return;
 default:return;}}
