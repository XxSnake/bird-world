// flight.h — the bird: where it goes, what it looks at, and why
#pragma once
#include "world.h"
struct Key{float t;V3 p;};
inline float g0f(float x){return G(x);}
struct Curve{vector<Key>k; // time-parameterised cubic with finite-difference tangents
 V3 at(float t)const{int n=k.size();if(t<=k[0].t)return k[0].p;if(t>=k[n-1].t)return k[n-1].p;int i=0;while(k[i+1].t<t)i++;auto m=[&](int j)->V3{if(j<=0||j>=n-1)return V3(0,0,0);float a=k[j].t-k[j-1].t,b=k[j+1].t-k[j].t;V3 u=(k[j].p-k[j-1].p)/a,v=(k[j+1].p-k[j].p)/b;if(len(u)<1e-4f||len(v)<1e-4f)return V3(0,0,0);return (u*b+v*a)/(a+b);};float h=k[i+1].t-k[i].t,s=(t-k[i].t)/h;V3 a=k[i].p,b=k[i+1].p,ma=m(i)*h,mb=m(i+1)*h;float s2=s*s,s3=s2*s;return a*(2*s3-3*s2+1)+ma*(s3-2*s2+s)+b*(-2*s3+3*s2)+mb*(s3-s2);}};
struct Track{vector<V2>k;float at(float t)const{int n=k.size();if(t<=k[0].x)return k[0].y;if(t>=k[n-1].x)return k[n-1].y;int i=0;while(k[i+1].x<t)i++;return mixf(k[i].y,k[i+1].y,sstep(0,1,(t-k[i].x)/(k[i+1].x-k[i].x)));}
 float logAt(float t)const{int n=k.size();if(t<=k[0].x)return k[0].y;if(t>=k[n-1].x)return k[n-1].y;int i=0;while(k[i+1].x<t)i++;return expf(mixf(logf(k[i].y),logf(k[i+1].y),sstep(0,1,(t-k[i].x)/(k[i+1].x-k[i].x))));}};
enum GK{G_PT,G_FWD,G_LEAF,G_DIR};
struct Gaze{float t;GK k;V3 v;float dur;float roll=0;}; // v: world point (height above ground) | (yaw,pitch,lookahead) offset | leaf offset | (azimuth,elevation) in degrees
const float PERCHX=-30.f;
struct Flight{static constexpr float DUR=108,HZ=192;Track slow;vector<float>tau;Curve path,leaf;vector<Gaze>gz;Track fov,foc,ape,expo,flapE,bound;vector<V3>P,D;vector<float>Rl;V3 P0;V3 D0;
 static V3 W_(float x,float y,float h){return V3(x,y,G(x)+h);}
 float world(float t)const{float f=clampf(t,0,DUR)*HZ;int i=min((int)f,(int)tau.size()-2);return mixf(tau[i],tau[i+1],f-i)+min(t,0.f);}
 static V3 sph(float az,float el){az*=PI/180;el*=PI/180;return V3(cosf(el)*cosf(az),cosf(el)*sinf(az),sinf(el));}
 V3 leafC(float t)const{return leaf.at(t);} // centre of the companion leaf
 void build(){slow.k={{0,1},{44.6f,1},{47.4f,.42f},{58.6f,.38f},{61.0f,1},{DUR,1}};int N=DUR*HZ+2;tau.resize(N);float a=0;for(int i=0;i<N;i++){tau[i]=a;a+=slow.at(i/HZ)/HZ;}
  P0=W_(PERCHX,2.6f,6.40f);D0=sph(-9,-4);
  auto K=[&](float t,float x,float y,float h){path.k.push_back({t,W_(x,y,h)});};
  // I  waking  II letting go
  K(0,PERCHX,2.6f,6.4f);K(12.9f,PERCHX,2.6f,6.4f);K(13.30f,PERCHX+.035f,2.585f,6.392f);K(13.85f,-29.0f,2.15f,6.05f);K(14.5f,-26.2f,1.35f,4.55f);K(15.2f,-22.2f,.75f,3.75f);K(16.1f,-17.0f,-1.3f,4.7f);
  // III golden forest: in and out of the crowns, close to the trunks
  K(17.1f,-11.4f,-3.7f,6.2f);K(18.1f,-5.4f,-4.5f,6.9f);K(19.1f,.8f,-3.7f,6.7f);K(20.2f,7.8f,-1.5f,6.9f);K(21.3f,14.8f,1.5f,7.3f);K(22.4f,21.4f,3.3f,7.9f);K(23.5f,26.3f,3.1f,8.4f);K(24.7f,27.8f,2.7f,8.45f);K(25.8f,31.2f,1.2f,8.2f);
  // IV down among people
  K(27.0f,37.3f,-.5f,6.9f);K(27.8f,42.8f,-1.8f,4.3f);K(28.5f,49.4f,-1.5f,2.05f);K(29.25f,54.6f,.2f,1.85f);K(30.3f,53.6f,3.1f,2.35f);K(31.2f,49.6f,3.6f,2.25f);K(32.3f,43.8f,3.55f,2.05f);K(33.7f,36.4f,5.6f,1.95f);K(35.0f,30.0f,6.32f,1.95f);K(36.3f,23.4f,6.45f,2.0f);K(37.7f,15.2f,7.10f,2.25f);K(39.1f,6.9f,7.22f,2.38f);K(40.3f,-.2f,7.40f,3.30f);K(41.2f,-4.4f,8.56f,4.035f);K(44.55f,-4.4f,8.56f,4.035f);K(44.85f,-4.45f,8.55f,4.00f);
  // V the leaf (slow world)
  K(46.1f,-5.75f,6.9f,3.95f);K(47.8f,-8.2f,4.3f,2.85f);K(49.4f,-11.1f,2.45f,1.88f);K(50.6f,-12.6f,1.75f,1.72f);K(51.8f,-14.7f,.95f,2.05f);K(53.0f,-18.45f,.20f,2.55f);K(54.4f,-21.75f,-.30f,2.52f);K(55.8f,-23.85f,.02f,2.72f);K(57.0f,-25.8f,.22f,2.72f);K(58.6f,-26.8f,.20f,2.90f);
  // VI riding the wind
  K(60.2f,-26.75f,.10f,3.05f);K(61.7f,-24.0f,.0f,3.9f);K(63.1f,-17.4f,.45f,5.9f);K(64.6f,-9.4f,.9f,8.1f);K(65.9f,-2.4f,1.9f,10.2f);K(67.0f,3.0f,2.4f,13.0f);
  // VII above everything
  K(68.6f,10.4f,2.6f,18.6f);K(70.5f,19.0f,3.2f,24.6f);K(72.5f,25.2f,5.2f,28.8f);K(74.7f,22.8f,7.2f,31.2f);K(77.6f,7.5f,6.3f,32.6f);K(81.5f,-22.f,3.0f,33.2f);K(85.0f,-51.f,2.4f,32.8f);K(87.8f,-72.f,8.6f,32.2f);K(90.2f,-78.5f,20.5f,30.6f);K(92.6f,-71.f,24.5f,27.4f);K(95.2f,-58.5f,14.5f,20.8f);K(97.4f,-47.8f,4.2f,14.2f);K(99.0f,-38.6f,1.3f,8.4f);K(100.1f,-32.2f,2.25f,6.72f);K(100.75f,PERCHX,2.6f,6.4f);K(DUR,PERCHX,2.6f,6.4f);
  auto L=[&](float t,float x,float y,float h){leaf.k.push_back({t,W_(x,y,h)});};
  // companion: hangs before the eye, falls, is found again, dances, is taken by the wind, comes home
  V3 c0=P0+D0*.045f;leaf.k.push_back({0,c0});leaf.k.push_back({12.25f,c0});
  L(12.75f,-29.72f,2.44f,6.26f);L(13.4f,-29.25f,2.28f,5.75f);L(14.3f,-26.2f,1.25f,4.35f);L(15.2f,-20.8f,.5f,3.5f);L(16.2f,-16.5f,-.6f,2.2f);L(17.5f,-14.f,-1.6f,.6f);L(30.f,-9.f,2.f,9.0f);
  L(42.0f,-5.2f,7.8f,7.6f);L(43.5f,-5.55f,7.55f,4.95f);L(45.0f,-5.95f,7.15f,4.20f);L(46.5f,-7.45f,5.45f,3.70f);L(48.1f,-9.8f,3.0f,2.95f);L(49.5f,-12.6f,1.05f,2.32f);L(50.5f,-14.7f,.45f,1.98f);L(51.5f,-16.4f,.05f,2.55f);L(52.8f,-19.6f,.12f,2.86f);L(54.2f,-22.5f,-.20f,2.52f);L(55.6f,-24.65f,-.12f,2.95f);L(57.0f,-26.7f,.10f,2.80f);L(58.8f,-28.0f,.05f,3.02f);
  L(60.0f,-27.7f,.05f,3.25f);L(61.3f,-23.4f,.25f,4.55f);L(63.1f,-16.5f,.30f,6.20f);L(64.6f,-8.5f,1.25f,8.35f);L(65.9f,-1.4f,1.6f,10.75f);L(67.0f,4.3f,2.75f,13.9f);L(68.6f,11.2f,2.2f,20.2f);L(70.4f,18.2f,1.2f,27.0f);L(73.f,27.f,-3.f,34.f);L(80.f,40.f,-9.f,38.f);
  L(100.6f,-28.0f,1.6f,9.2f);L(102.2f,-28.35f,2.05f,7.5f);L(103.6f,-28.9f,2.15f,6.85f);leaf.k.push_back({104.7f,P0+D0*.42f+V3(0,.02f,.12f)});leaf.k.push_back({105.7f,P0+D0*.115f+V3(0,0,.022f)});leaf.k.push_back({106.35f,c0});leaf.k.push_back({DUR,c0});
  auto Z=[&](float t,GK k,V3 v,float d,float r=0){gz.push_back({t,k,v,d,r});};
  Z(-9,G_DIR,V3(-9,-4,0),.1f);
  Z(7.15f,G_PT,V3(-20.5f,-.4f,.6f),.24f);Z(8.60f,G_PT,V3(-16.2f,-7.6f,2.2f),.24f,7);Z(9.75f,G_DIR,V3(38,11,0),.30f,-5);Z(11.05f,G_DIR,V3(-15,2,0),.30f);Z(12.35f,G_LEAF,V3(0,0,.04f),.30f);
  Z(13.5f,G_FWD,V3(0,-5,.62f),.8f);Z(16.9f,G_FWD,V3(7,2,.75f),.7f);Z(19.3f,G_FWD,V3(-5,0,.75f),.8f);Z(21.4f,G_FWD,V3(-7,4,.8f),.7f);Z(23.3f,G_DIR,V3(-46,17,0),.42f,-6);Z(24.4f,G_PT,V3(46,0,.8f),.45f);
  Z(26.6f,G_FWD,V3(0,-3,.62f),.7f);Z(29.3f,G_FWD,V3(7,2,.60f),.7f);Z(32.0f,G_FWD,V3(0,1,.8f),.7f);Z(34.0f,G_FWD,V3(-13,2,.8f),.6f);Z(36.6f,G_DIR,V3(146,-15,0),.75f,4);Z(39.6f,G_FWD,V3(-4,0,.6f),.6f);
  Z(40.35f,G_DIR,V3(174,-7,0),.5f);Z(41.35f,G_PT,V3(-15.f,.2f,.9f),.36f);Z(42.45f,G_DIR,V3(192,9,0),.24f,7);Z(43.45f,G_LEAF,V3(-.25f,-.2f,-.10f),.28f);
  Z(48.6f,G_LEAF,V3(0,0,-.40f),.9f);Z(51.4f,G_LEAF,V3(-.25f,0,-.10f),.9f);Z(55.2f,G_LEAF,V3(0,0,.02f),.6f);Z(56.6f,G_PT,V3(-70.f,.1f,4.6f),1.0f);
  Z(60.25f,G_DIR,V3(98,10,0),.55f);Z(60.62f,G_FWD,V3(2,-2,.95f),.80f);Z(64.8f,G_FWD,V3(0,7,.7f),.9f);Z(66.6f,G_DIR,V3(-14,33,0),1.0f);
  Z(68.6f,G_DIR,V3(40,15,0),2.9f);Z(71.1f,G_DIR,V3(116,5,0),2.7f);Z(73.3f,G_DIR,V3(178,1.0f,0),3.2f);Z(80.8f,G_DIR,V3(182,2.0f,0),3.5f);
  Z(85.0f,G_DIR,V3(100,-2.5f,0),2.9f);Z(89.2f,G_DIR,V3(16,-7.5f,0),3.2f);Z(92.6f,G_DIR,V3(-8,-9,0),2.6f);Z(96.4f,G_FWD,V3(0,0,.8f),1.4f);Z(99.5f,G_DIR,V3(-9,-4,0),.9f);
  Z(101.7f,G_PT,V3(-23.8f,.2f,1.1f),.24f,-8);Z(103.3f,G_DIR,V3(-9,-4,0),.24f);
  fov.k={{0,58},{6,60},{12.8f,62},{14.6f,84},{22,84},{23.6f,72},{25,72},{28.2f,86},{36,82},{40,78},{41.6f,62},{45,60},{47.5f,58},{50.5f,64},{53,58},{55,56},{57.4f,54},{59.5f,60},{62,80},{66.4f,84},{69,80},{75.f,77},{82,68},{85.5f,62},{88.5f,56},{92,66},{96,74},{99.6f,72},{101.2f,60},{104,58},{DUR,58}};
  foc.k={{0,.046f},{5.1f,.046f},{6.6f,9.f},{9.7f,9.f},{10.0f,.42f},{10.95f,.45f},{11.4f,8.f},{12.4f,.5f},{13.6f,2.5f},{15.f,8.f},{22.8f,8.f},{23.5f,2.2f},{24.6f,6.f},{41.f,7.f},{42.4f,8.f},{42.7f,.9f},{43.5f,1.2f},{43.8f,1.7f},{45.0f,2.0f},{46.4f,2.1f},{48.f,2.0f},{49.5f,2.2f},{50.6f,2.5f},{51.8f,1.9f},{53.f,1.25f},{54.4f,1.2f},{55.8f,1.05f},{56.5f,1.2f},{57.7f,16.f},{60.f,12.f},{62.f,5.f},{66.2f,4.5f},{67.4f,2.3f},{69.7f,2.6f},{71.0f,60.f},{97.f,60.f},{99.5f,5.f},{101.f,9.f},{103.2f,9.f},{104.3f,.45f},{105.6f,.12f},{106.35f,.046f},{DUR,.046f}};
  ape.k={{0,.0011f},{5,.0011f},{6.6f,.0042f},{9.7f,.0042f},{10,.0030f},{11,.0030f},{13.4f,.0034f},{16,.0022f},{41,.0022f},{42,.004f},{46,.0046f},{56.5f,.0050f},{57.8f,.0030f},{60,.0020f},{64,.002f},{66.4f,.002f},{67.4f,.0036f},{69.7f,.0036f},{71.0f,0.0004f},{98,.0004f},{101,.0042f},{104,.0036f},{105.7f,.0014f},{106.35f,.0011f},{DUR,.0011f}};
  expo.k={{0,1.0f},{5,1.0f},{7,1.30f},{16,1.22f},{19,1.06f},{26,1.06f},{28.6f,1.36f},{33.5f,1.30f},{36.2f,.86f},{41,.84f},{44,.92f},{47,1.18f},{52,1.36f},{58,1.34f},{65,1.0f},{67.4f,.84f},{74,.82f},{97,.86f},{100.5f,1.28f},{105.2f,1.22f},{106.4f,1.0f},{DUR,1.0f}};
  flapE.k={{0,0},{13.3f,0},{13.4f,1},{40.9f,1},{41.2f,0},{44.75f,0},{44.95f,1},{67.5f,1},{69.5f,.7f},{72.5f,.5f},{74.f,0},{84.f,0},{86,.5f},{89,0},{98.6f,.2f},{99.2f,1},{100.7f,1},{100.85f,0},{DUR,0}};
  bound.k={{0,0},{13.9f,0},{15.2f,.8f},{22.6f,.9f},{23.4f,.25f},{24.8f,.25f},{26.4f,.8f},{28.4f,.35f},{31,.7f},{39.6f,.75f},{40.8f,0},{45.0f,0},{46.2f,.32f},{57,.18f},{60.4f,.30f},{62.5f,.6f},{67,.5f},{72.f,.25f},{75,0},{98,0},{DUR,0}};
  bake();}
 float bphase(float t)const{return t*1.18f+.35f*n1(t*.31f,9);} 
 V3 rawPos(float t)const{V3 p=path.at(t);float f=fract(bphase(t));float b=bound.at(t);p.z+=b*.17f*(-.5f*cosf(2*PI*f)-.10f*cosf(4*PI*f));p.y+=b*.05f*n1(t*.9f,4);
  // breath, and the branch moving under the feet
  float sit=1-flapE.at(t);if(t<14||(t>40.9f&&t<45.0f)||t>100.6f){float w=world(t);p+=branch(w,t)*sit;}
  if(t>100.7f){float a=t-100.75f;p.z-=.055f*expf(-a*2.6f)*sinf(a*11.f);}return p;}
 static V3 loopSafe(float t,V3 v){float e=sstep(0,3.0f,t)*sstep(DUR,DUR-3.0f,t);return v*e;}
 V3 branch(float w,float t)const{return loopSafe(t,V3(.006f*n1(w*.7f,31),.008f*n1(w*.6f,32),.012f*n1(w*.85f,33)));}
 V3 gazeDir(const Gaze&g,float t,V3 p)const{switch(g.k){case G_PT:return norm(W_(g.v.x,g.v.y,g.v.z)-p);case G_LEAF:return norm(leaf.at(t)+g.v-p);case G_DIR:return sph(g.v.x,g.v.y);default:{V3 d=path.at(min(t+g.v.z,DUR))-path.at(max(t-.05f,0.f));d.z*=.72f;if(len(d)<.05f)d=D0;d=norm(d);float az=atan2f(d.y,d.x)*180/PI+g.v.x,el=asinf(d.z)*180/PI+g.v.y;return sph(az,el);}}}
 void bake(){int N=DUR*HZ+1;P.resize(N);D.resize(N);Rl.assign(N,0);pfor(N,[&](int i){P[i]=rawPos(i/HZ);});vector<float>hd(N);
  pfor(N,[&](int i){float t=i/HZ;V3 d;float r=0;bool first=true;for(auto&g:gz){if(g.t>t)break;V3 e=gazeDir(g,t,P[i]);float a=first?1:clampf((t-g.t)/g.dur);a=a*a*a*(a*(a*6-15)+10);if(first)d=e;else{float c=clampf(dot(d,e),-1,1);float an=acosf(c);if(an>2.9f){e=norm(e+V3(0,.3f*(1-a),0));/* nearly opposite: go round by the side, but still arrive */an=acosf(clampf(dot(d,e),-1,1));}if(an>1e-3f)d=norm(d*(sinf((1-a)*an)/sinf(an))+e*(sinf(a*an)/sinf(an)));}r=mixf(r,g.roll,a);first=false;}
   d=norm(d+loopSafe(t,V3(0,.0022f*n1(t*.8f,51),.0020f*n1(t*.7f,52))));D[i]=d;Rl[i]=r*PI/180;});
  // body banks into turns; the head takes most of it out
  vector<float>bk(N,0);for(int i=0;i<N;i++){int a=max(0,i-20),b=min(N-1,i+20);V3 v=(P[b]-P[a])*(HZ/(b-a+.001f)),ac=(P[b]+P[a]-P[i]*2.f)*(HZ*HZ/400.f);float sp=len(v);if(sp>1.2f){V3 s=norm(cross(v,V3(0,0,1)));bk[i]=clampf(atanf(dot(ac,s)/9.8f)*.45f,-.25f,.25f)*sstep(1.2f,3.5f,sp);}}
  auto blur=[&](auto&v,float sig){auto o=v;int R=sig*2.5f*HZ;vector<float>w(2*R+1);for(int k=-R;k<=R;k++)w[k+R]=expf(-.5f*sqr(k/(sig*HZ)));pfor(N,[&](int i){auto s=v[i]*0.f;float W=0;for(int k=-R;k<=R;k+=2){int j=min(max(i+k,0),N-1);s=s+v[j]*w[k+R];W+=w[k+R];}o[i]=s*(1/W);});v.swap(o);};blur(bk,.22f);for(int i=0;i<N;i++)Rl[i]+=bk[i];
  {auto D2=D;blur(D2,.085f);for(int i=0;i<N;i++){float t=i/HZ;float f=sstep(13.2f,14.2f,t)*(1-(sstep(40.8f,41.2f,t)*sstep(45.2f,44.7f,t)))*sstep(100.9f,100.3f,t);D[i]=norm(mix(D[i],D2[i],f));}}}
 template<class T>T smp(const vector<T>&v,float t)const{float f=clampf(t,0,DUR)*HZ;int i=min((int)f,(int)v.size()-2);float a=f-i;return v[i]*(1-a)+v[i+1]*a;}
 void frame(float t,V3&p,V3&r,V3&u,V3&f)const{p=smp(P,t);f=norm(smp(D,t));r=norm(cross(f,V3(0,0,1)));u=cross(r,f);float a=smp(Rl,t);V3 r2=r*cosf(a)-u*sinf(a);u=cross(r2,f);r=r2;}
 Camera cam(float t,float sh)const{Camera c;V3 u;frame(t,c.p0,c.r0,c.u0,c.f0);frame(t+sh,c.p1,c.r1,c.u1,c.f1);c.fov=fov.at(t);c.focus=foc.logAt(t);c.aper=ape.at(t);c.expo=expo.at(t);return c;}
 vector<Gust> gusts()const{float tg=world(60.0f);return {{10.4f-88/11.f,.62f,.5f,2.2f,11,-118},{world(33.5f)-150/12.f,.45f,.6f,2.6f,12,-118},{world(50.2f)-104/12.f,.35f,.4f,1.2f,12,-118},{tg-90/21.f,1.65f,.7f,9.0f,21,-118},{world(99.5f)-88/10.f,.30f,.8f,2.5f,10,-118}};}
 // companion leaf pose. Local leaf: petiole foot at origin, blade along +X, normal +Z
 static constexpr float PET=.060f,CV=.037f;
 M34 rest(float t)const{ // hanging in front of the eye; the view rests on one lobe
  V3 f=D0,r=norm(cross(f,V3(0,0,1))),u=cross(r,f);M34 m;float a=.50f;V3 X=norm(-u*cosf(a)+r*sinf(a));V3 Z=norm(-f+u*.10f+r*.08f);Z=norm(Z-X*dot(X,Z));m.a=X;m.c=Z;m.b=cross(Z,X);V3 c=P0+f*.045f;m.p=c-X*(PET+CV*cosf(.42f))+m.b*(CV*sinf(.42f));return m;}
 // on its twig: breathing against the light, then lifted clear of the view by the first breeze
 M34 leafHung(float t)const{float w=world(t);M34 R0=rest(t);V3 r=norm(cross(D0,V3(0,0,1)));float tr=loopSafe(t,V3(1,0,0)).x;float th=tr*(.030f*n1(w*.7f,61)+.018f*n1(w*1.7f,62));float lift=0,tw=0;
  if(t<30){float a=sstep(4.5f,5.9f,t);lift=a*(1.62f+.22f*n1(w*1.5f,63)+.12f*n1(w*3.3f,64))+.10f*sstep(3.7f,4.4f,t)*sstep(4.9f,4.4f,t);tw=a*(.35f*n1(w*1.2f,65)+.5f);}
  return T(R0.p)*R(r,th+lift)*R(norm(R0.a),tw)*T(-R0.p)*R0;}
 M34 leafX(float t)const{float w=world(t);if(t<12.25f||t>=106.3f)return leafHung(t);
  // free flight: slow spin, flutter, and now and then a full turn-over
  V3 c=leafC(t);V3 eye=smp(P,t)-c;eye=norm(V3(eye.x,eye.y,0)+V3(1e-3f,0,0));float az=atan2f(eye.y,eye.x);
  // the fan mostly shows its face, rocks like a boat, spins slowly, and now and then rolls right over
  float sp=w*1.15f+1.1f*n1(w*.6f,66);float roll=2*PI*(sstep(.45f,.95f,n1(w*.27f,69))+sstep(.45f,.95f,n1(w*.21f+7,70)));float rock=.62f*sinf(w*3.6f+1.2f*n1(w*.9f,67)),side=.55f*sinf(w*2.7f+2+1.3f*n1(w*.7f,68));
  M34 q=Rz(az+side)*Ry(PI*.5f-.62f+rock+roll)*Rz(sp);
  // letting go, and coming home: from the twig's pose into free flight and back, without a break
  float in=t<20?1-sstep(12.25f,13.05f,t):sstep(104.6f,106.3f,t);M34 R0;if(in>0){R0=leafHung(t);auto Q=[&](V3 a,V3 b){return norm(a*(1-in)+b*in);};V3 X=Q(q.a,R0.a),Z=Q(q.c,R0.c);Z=norm(Z-X*dot(X,Z));q.a=X;q.c=Z;q.b=cross(Z,X);}
  V3 cl=V3(PET+CV*cosf(.42f),-CV*sinf(.42f),0);V3 cc=V3(PET+.036f,0,0);cl=mix(cc,cl,in);if(in>0){V3 h=R0.p+R0.vec(cl);c=c*(1-in)+h*in;if(t<20)c+=D0*(.40f*in*(1-in));}q.p=c-q.vec(cl);return q;}
 // wings
 void wings(float t,float&flap,float&fold)const{float e=flapE.at(t);float f=fract(bphase(t));float burst=bound.at(t)>.1f?sstep(.60f,.70f,f)+sstep(.36f,.26f,f):1;burst=min(burst,1.f);float w=t<44||t>61?t:world(t)*1.4f;flap=e*burst*(.95f*sinf(w*2*PI*7.3f)+.12f);fold=e<.03f&&(t<14||t>100.7f||(t>41&&t<44.85f))?1:(bound.at(t)>.1f?(1-burst)*.9f:0);}
};
