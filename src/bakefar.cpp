// bakefar — path of light over the real terrain: Cangshan, Erhai, sky and clouds -> panorama
#include "core.h"
#include <embree4/rtcore.h>
static vector<float> dem;static int DW=7201,DH=3601;
const double LAT0=25.6930,LON0=100.1508,KY=110900,KX=111320*0.90105;const float AZ=76*PI/180; // local +x points to azimuth 76 deg, down the street
static float demAt(float x,float y){float e=x*sinf(AZ)-y*cosf(AZ),n=x*cosf(AZ)+y*sinf(AZ);double lon=LON0+e/KX,lat=LAT0+n/KY;double c=(lon-99)*3600,r=(26-lat)*3600;int i=(int)r,j=(int)c;if(i<0||j<0||i>=DH-1||j>=DW-1)return 2000;float a=r-i,b=c-j;const float*d=&dem[(size_t)i*DW+j];return mixf(mixf(d[0],d[1],b),mixf(d[DW],d[DW+1],b),a);}
static float ZB=2052;static float smoothDem(float x,float y){float k=22;return .4f*demAt(x,y)+.15f*(demAt(x+k,y)+demAt(x-k,y)+demAt(x,y+k)+demAt(x,y-k));}
static bool isLake(float h){return h<1967.5f;}
static float terr(float x,float y){float h=smoothDem(x,y);if(isLake(h))return 1963-ZB;if(x<-1500)h+=.24f*max(0.f,h-2300)*sstep(-1500,-3200,x);/* a painter's Cangshan: a quarter taller */float up=sstep(2150,2500,h);float rg=1-fabsf(2*fbm(V3(x*.0016f,y*.0016f,3),4)-1);h+=up*(fbm(V3(x*.011f,y*.011f,1),4)-.5f)*24+up*(rg-.6f)*78;return h-ZB-(x*x+y*y)/(2*6371000.f*1.15f);}
// woods as they stand towards the town: crowns some 16 m across, each a small dome with its lit side, its own green, dark gaps between
static float crowns(V3 d,float t,float cw,float ch,u32 sd,float&oy,float&oz,float&id){int sh=(int)floorf(logf(t)*7);float R=expf((sh+.5f)/7);float az=atan2f(d.y,-d.x)*R,el=asinf(d.z)*R;float wy=vn3(V3(az*.05f,el*.05f,sh*3.7f))-.5f,wz=vn3(V3(az*.05f+9,el*.05f,sh*3.7f))-.5f;float a=(az+wy*18)/cw,b=(el+wz*14)/ch;sd+=sh*131;int i=(int)floorf(a),j=(int)floorf(b);float m=9;for(int dj=-1;dj<=1;dj++)for(int di=-1;di<=1;di++){int c=i+di,e=j+dj;u32 h=hash2(hash2((u32)(c+90000),(u32)(e+90000)),sd);float y=c+.5f+.75f*(hf(h,1)-.5f)-a,z=e+.5f+.75f*(hf(h,2)-.5f)-b;float r=(y*y+z*z)/sqr(.50f+.75f*hf(h,3)*hf(h,3)+.12f);if(r<m){m=r;oy=-y;oz=-z;id=hf(h,4);}}return m;}
static V3 SUN;static const V3 SE(4.6f,3.95f,3.15f);
// single scattering sky
static V3 bR(5.0e-6f,1.17e-5f,2.75e-5f);const float bM=1.1e-5f;
static V3 skyc(V3 d){float z=max(d.z,.012f);V3 L;V3 od;float Rg=6371e3,h0=2100;float b=(Rg+h0)*z;float tmax=-b+sqrtf(b*b+(sqr(Rg+6e4f)-sqr(Rg+h0)));int N=40;V3 T;float mu=dot(d,SUN);float pr=3/(16*PI)*(1+mu*mu);float g=.78f;float pm=(1-g*g)/(4*PI*powf(1+g*g-2*g*mu,1.5f));V3 opt;
 for(int i=0;i<N;i++){float t0=tmax*sqr((float)i/N),t1=tmax*sqr((i+1.f)/N),t=.5f*(t0+t1),dt=t1-t0;float h=sqrtf(sqr(Rg+h0)+t*t+2*(Rg+h0)*t*z)-Rg;float r=expf(-h/8000),m=expf(-h/1500);opt+=(bR*r+V3(bM*m*1.1f))*dt;V3 oz=V3(.65e-6f,1.88e-6f,.085e-6f)*max(0.f,1-fabsf(h-25000)/15000);opt+=oz*dt;float cs=max(SUN.z,.05f);V3 so=(bR*(r*8000)+V3(bM*m*1500)+V3(.65e-6f,1.88e-6f,.085e-6f)*12000)/(cs+.15f*powf(93.885f-acosf(cs)*180/PI,-1.253f));V3 tr=vexp(-(opt+so));L+=tr*(bR*(r*pr*1.0f)+V3(bM*m*pm))*dt;
  L+=vexp(-opt)*(bR*r+V3(bM*m))*dt*.030f*V3(.75f,.92f,1.1f);}
 return L*V3(20.f,20.f,20.f);}
static RTCDevice dev;static RTCScene sc;
static float isect(V3 o,V3 d,V3*n=nullptr){RTCRayHit r;r.ray={o.x,o.y,o.z,.5f,d.x,d.y,d.z,0,1e9f,0xffffffff,0,0};r.hit.geomID=RTC_INVALID_GEOMETRY_ID;rtcIntersect1(sc,&r);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return -1;if(n)*n=norm(V3(r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z));return r.ray.tfar;}
static bool occl(V3 o,V3 d){RTCRay r={o.x,o.y,o.z,2.f,d.x,d.y,d.z,0,1e9f,0xffffffff,0,0};rtcOccluded1(sc,&r);return r.tfar<0;}
// clouds: the jade belt along the mountain waist, caps over the peaks, thin high cirrus
static float cloud(V3 p){float d=0;float h=p.z;
 if(p.x<-1500&&p.x>-9000){float tz=terr(p.x,p.y);
  if(p.x<-3300){float c=1190+70*n1(p.y*.00038f,5)+(p.x+5000)*-.05f;float w=26+36*(.5f+.5f*n1(p.y*.0006f,8));float b=expf(-sqr((h-c)/w));float near=sstep(620,60,h-tz)*sstep(-3300,-4200,p.x);if(b*near>.02f){float f=fbm(V3(p.x*.0019f,p.y*.0011f,p.z*.0062f),5);float br=sstep(.36f,.56f,fbm(V3(p.y*.00042f+1.7f,2.3f,0),2));float fd=fbm(V3(p.x*.012f,p.y*.007f,p.z*.022f),3);d+=max(0.f,f*.74f+.26f*fd+.28f*b-.62f)*b*near*br*.055f;}}
  if(h>1500&&h<3000&&p.x<-5400){float cz=max(tz,1700.f)+170;float w=170;float b=expf(-sqr((h-cz)/w));if(b>.02f){float f=fbm(V3(p.x*.0011f+4,p.y*.00095f,p.z*.0022f),5);float gate=sstep(.58f,.74f,fbm(V3(p.y*.00042f+7.7f,p.x*.0004f,1),2))*sstep(2600,5200,fabsf(p.y+250));float fd=fbm(V3(p.x*.0062f,p.y*.0062f,p.z*.009f),3);d+=max(0.f,f*.8f+.2f*fd+.24f*b-.60f)*b*gate*.030f;}}}
 return d;}
int main(int ac,char**av){int W=ac>1?atoi(av[1]):4096;float camz=ac>2?atof(av[2]):140;float e0=-14*PI/180,e1=40*PI/180;int H=int(W*(e1-e0)/(2*PI));
 dem.resize((size_t)DW*DH);FILE*F=fopen("assets/dem.f32","rb");if(!F||fread(dem.data(),4,dem.size(),F)!=dem.size()){puts("dem");return 1;}fclose(F);
 SUN=sunDir();
 dev=rtcNewDevice(nullptr);sc=rtcNewScene(dev);
 // polar grid around the viewpoint: fine near, coarser far
 {int NA=5400,NR=900;RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);float*v=(float*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,12,(size_t)NA*NR);pfor(NR,[&](int r){float R=60*powf(42000.f/60,(float)r/(NR-1));for(int a=0;a<NA;a++){float t=2*PI*a/NA;float x=R*cosf(t),y=R*sinf(t);float*p=v+3*((size_t)r*NA+a);p[0]=x;p[1]=y;p[2]=terr(x,y);}});u32*q=(u32*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,(size_t)NA*(NR-1)*2);for(int r=0;r<NR-1;r++)for(int a=0;a<NA;a++){u32 i=r*NA+a,j=r*NA+(a+1)%NA,k=i+NA,l=j+NA;*q++=i;*q++=k;*q++=l;*q++=i;*q++=l;*q++=j;}rtcCommitGeometry(g);rtcAttachGeometry(sc,g);rtcCommitScene(sc);}
 V3 o(0,0,camz);vector<float>out((size_t)W*H*4);
 pfor(H,[&](int y){for(int x=0;x<W;x++){float pe=(e1-e0)/H;V3 acc;float wm=0;Rng g(y*W+x);const int AA=ac>3?atoi(av[3]):3;for(int s=0;s<AA;s++){float az=((x+g.f())/W-.5f)*2*PI,e=e1-(y+g.f())*pe;V3 d(cosf(e)*cosf(az),cosf(e)*sinf(az),sinf(e));V3 n;float t=isect(o,d,&n);V3 c;bool water=false;
   if(t<0){t=6e4f;c=skyc(d);}
   else{V3 P=o+d*t;if(n.z<0)n=-n;float hh=smoothDem(P.x,P.y);float A=P.z+ZB;water=isLake(hh);V3 sm=norm(V3(terr(P.x-14,P.y)-terr(P.x+14,P.y),terr(P.x,P.y-14)-terr(P.x,P.y+14),28));n=norm(n*.35f+sm);if(t>900){float e=9;float b0=fbm(P*.045f,3);V3 gb(fbm((P+V3(e,0,0))*.045f,3)-b0,fbm((P+V3(0,e,0))*.045f,3)-b0,0);n=norm(n-gb*1.9f*sstep(2150,2450,hh));}
    if(water){V3 nn=norm(V3((fbm(V3(P.x*.02f,P.y*.05f,1),3)-.5f)*.05f,(fbm(V3(P.x*.02f,P.y*.05f,7),3)-.5f)*.05f,1));V3 r=d-nn*(2*dot(d,nn));r.z=fabsf(r.z);float cs=max(-dot(d,nn),0.f),f=.02f+.98f*powf(1-cs,5);c=skyc(r)*f+V3(.014f,.075f,.135f)*2.0f*(1-f);V3 hv=norm(SUN-d);float sl=.115f;float tn=(1-hv.z*hv.z)/(hv.z*hv.z);float D=expf(-tn/(sl*sl))/(PI*sl*sl*powf(hv.z,4));c+=SE*(f*D/(4*max(cs,.04f))*.30f);wm+=1.f/AA;}
    else{V3 n0=n;float r1=fbm(P*.0040f,4),r2=fbm(P*.016f,4),r3=fbm(P*.05f,3);V3 alb;
     float r4=fbm(P*.085f,3);V3 pine=mix(V3(.030f,.058f,.034f),V3(.105f,.130f,.055f),clampf(r2*1.1f+(r4-.5f)*1.7f-.05f)),alpine=mix(V3(.13f,.105f,.062f),V3(.20f,.17f,.11f),r2),rock=mix(V3(.13f,.135f,.145f),V3(.25f,.245f,.24f),r3);
     float wood=sstep(2140,2260,hh+(r1-.5f)*90)*sstep(3560,3150,A+(r1-.5f)*420)*sstep(11000,6500,t),gap=1;if(wood>.01f){float oy,oz,id,oy2,oz2,id2;float m=crowns(d,t,8.5f,7.5f,1,oy,oz,id),m2=crowns(d,t,30,22,2,oy2,oz2,id2);V3 side=norm(cross(V3(0,0,1),d));V3 nd=norm(n0*.75f+V3(0,0,1)*(oz*1.0f+oz2*.30f)-side*(oy*1.0f+oy2*.30f)-d*.35f);n=norm(mix(n,nd,wood*.80f));gap=mixf(1.f,mixf(1.08f,.55f,sstep(.30f,1.25f,m))*mixf(1.03f,.86f,sstep(.45f,1.35f,m2)),wood);float sp=clampf(id*.75f+(r2-.5f)*1.3f+.15f);V3 w=mix(V3(.026f,.052f,.031f),V3(.088f,.118f,.046f),sp);if(id2>.88f)w=mix(w,V3(.150f,.125f,.045f),.55f*id);pine=mix(pine,w,wood);}
     float el2=A+(r1-.5f)*420;alb=mix(pine,alpine,sstep(3150,3550,el2));alb=mix(alb,rock,sstep(.80f,.62f,n.z)*sstep(2700,3300,A));float ravine=sstep(.60f,.70f,r1)*sstep(2300,2500,A)*sstep(3300,3000,A);alb=mix(alb,V3(.16f,.145f,.10f),ravine*.35f);
     float sn=sstep(3560,3960,A+(r2-.5f)*560+(r1-.5f)*300+(r3-.5f)*260)*sstep(.42f,.68f,n.z+.25f*(r3-.5f));alb=mix(alb,V3(.80f,.84f,.90f),sn*.93f);
     float pl=sstep(2230,2120,hh+(r1-.5f)*80);if(pl>0){ // plain: winter beans, stubble, villages
      float gx=P.x/58,gy=P.y/26;float id=hf((int)floorf(gx+.3f*floorf(gy))*31,(int)floorf(gy));V3 fld=mix(V3(.085f,.135f,.040f),V3(.21f,.185f,.085f),id>.5f?id:.15f*id);fld=fld*mixf(.8f,1.15f,r3);float vil=sstep(.56f,.60f,fbm(V3(P.x*.0023f,P.y*.0023f,11),3));float cell=vn3(V3(P.x*.055f,P.y*.055f,0));V3 v2=cell>.55f?V3(.50f,.49f,.46f):(cell>.30f?V3(.17f,.18f,.19f):V3(.09f,.11f,.05f));fld=mix(fld,v2,vil);float tr=sstep(.62f,.70f,fbm(V3(P.x*.012f,P.y*.012f,5),3));fld=mix(fld,V3(.035f,.055f,.022f),tr);alb=mix(alb,fld,pl);}
     float c0=max(dot(n,SUN),0.f);float vis=c0>0&&!occl(P+n*4.f,SUN)?1:0;V3 am=V3(.30f,.42f,.62f)*1.9f*(.35f+.65f*(n.z*.5f+.5f));c=alb*INVPI*(SE*(c0*vis)*gap+am*sqrtf(gap)*mixf(.8f,1.f,gap));}
    // aerial perspective
    V3 ext=bR*1.0f+V3(4.6e-5f);V3 T=vexp(-ext*t);float mu=dot(d,SUN);V3 ins=V3(.36f,.52f,.80f)*.80f+V3(1.0f,.85f,.62f)*(.42f*powf(max(mu,0.f),6));c=c*T+ins*V3(1-T.x,1-T.y,1-T.z);}
   // clouds
   float T=1;V3 C;if(d.x<0){float ta=max(1500.f,(-1500)/min(d.x,-.02f)),tb=min(t,14000.f);if(tb>ta){int N=170;float dt=(tb-ta)/N;for(int i=0;i<N&&T>.02f;i++){V3 p=o+d*(ta+dt*(i+g.f()));if(p.z<380||p.z>3400)continue;float de=cloud(p);if(de>1e-5f){float od=0;for(int k=1;k<=4;k++)od+=cloud(p+SUN*(k*38.f-19.f))*38;float a=1-expf(-de*dt);float li=expf(-od)*.75f+.25f*expf(-od*.22f);V3 lc=SE*(.215f*li)+V3(.40f,.52f,.70f)*.52f;float dd=ta+dt*i;V3 TT=vexp(-(bR*.8f+V3(2.6e-5f))*dd);lc=lc*TT+V3(.36f,.52f,.80f)*.8f*V3(1-TT.x,1-TT.y,1-TT.z);C+=lc*(T*a);T*=1-a;}}}}
   c=c*T+C;if(water)wm*=1;
   if(t>=6e4f&&d.z>.02f){float s2=1/(d.z+.09f);V3 q(d.x*s2*1.1f,d.y*s2*3.2f,4.4f);float ci=fbm(q+V3(fbm(q*1.7f,3)*1.3f,0,0),5);float a=sstep(.53f,.86f,ci)*.42f*sstep(.02f,.22f,d.z)*sstep(.60f,.36f,d.z);c=mix(c,V3(1.02f,1.02f,1.02f)*1.05f,a*T);}
   acc+=c*(1.f/AA);}
  float*p=&out[4*((size_t)y*W+x)];p[0]=acc.x;p[1]=acc.y;p[2]=acc.z;p[3]=wm;}});
 int k[2]={W,H};float ee[2]={e0,e1};F=fopen("assets/far.pano","wb");fwrite(k,4,2,F);fwrite(ee,4,2,F);fwrite(out.data(),4,out.size(),F);fclose(F);
 // low resolution full dome for lighting
 {int w=1024,h=512;vector<float>dm(w*h*4);pfor(h,[&](int y){for(int x=0;x<w;x++){float az=((x+.5f)/w-.5f)*2*PI,e=PI/2-(y+.5f)/h*PI;V3 d(cosf(e)*cosf(az),cosf(e)*sinf(az),sinf(e));V3 c=d.z>-.0f?skyc(d):V3(.20f,.19f,.165f);float*p=&dm[4*(y*w+x)];p[0]=c.x;p[1]=c.y;p[2]=c.z;p[3]=0;}});int k2[2]={w,h};float e2[2]={-PI/2,PI/2};F=fopen("assets/dome.pano","wb");fwrite(k2,4,2,F);fwrite(e2,4,2,F);fwrite(dm.data(),4,dm.size(),F);fclose(F);}
 printf("%dx%d\n",W,H);}
