// core.h — math, noise, random numbers, textures
#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
#include <algorithm>
#include <functional>
#include <thread>
#include <atomic>
#include <memory>
using std::vector; using std::string; using std::min; using std::max;
typedef uint32_t u32; typedef uint64_t u64; typedef uint8_t u8;
const float PI=3.14159265f, INVPI=0.31830989f;
struct V2{float x=0,y=0;};
struct V3{float x=0,y=0,z=0; V3(){} V3(float a,float b,float c):x(a),y(b),z(c){} explicit V3(float a):x(a),y(a),z(a){}
 float&operator[](int i){return (&x)[i];} float operator[](int i)const{return (&x)[i];}
 V3&operator+=(const V3&b){x+=b.x;y+=b.y;z+=b.z;return*this;} V3&operator*=(float s){x*=s;y*=s;z*=s;return*this;} V3&operator*=(const V3&b){x*=b.x;y*=b.y;z*=b.z;return*this;}};
inline V3 operator+(V3 a,V3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};} inline V3 operator-(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
inline V3 operator-(V3 a){return{-a.x,-a.y,-a.z};} inline V3 operator*(V3 a,float s){return{a.x*s,a.y*s,a.z*s};} inline V3 operator*(float s,V3 a){return a*s;}
inline V3 operator*(V3 a,V3 b){return{a.x*b.x,a.y*b.y,a.z*b.z};} inline V3 operator/(V3 a,float s){return a*(1.f/s);}
inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} inline V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float len(V3 a){return sqrtf(dot(a,a));} inline V3 norm(V3 a){float l=len(a);return l>1e-12f?a/l:V3(0,0,1);}
inline float lum(V3 c){return .2126f*c.x+.7152f*c.y+.0722f*c.z;}
inline float clampf(float x,float a=0,float b=1){return x<a?a:(x>b?b:x);} inline float mixf(float a,float b,float t){return a+(b-a)*t;}
inline V3 mix(V3 a,V3 b,float t){return a+(b-a)*t;} inline float sstep(float a,float b,float x){float t=clampf((x-a)/(b-a));return t*t*(3-2*t);}
inline float sqr(float x){return x*x;} inline float fract(float x){return x-floorf(x);}
inline V3 vexp(V3 a){return{expf(a.x),expf(a.y),expf(a.z)};}
inline V3 vmax(V3 a,V3 b){return{max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)};}
inline void basis(V3 n,V3&t,V3&b){float s=n.z>=0?1.f:-1.f,a=-1.f/(s+n.z),c=n.x*n.y*a;t=V3(1+s*n.x*n.x*a,s*c,-s*n.x);b=V3(c,s+n.y*n.y*a,-n.y);}
// column-major 3x4 affine
struct M34{V3 a{1,0,0},b{0,1,0},c{0,0,1},p{0,0,0};
 V3 pt(V3 v)const{return a*v.x+b*v.y+c*v.z+p;} V3 vec(V3 v)const{return a*v.x+b*v.y+c*v.z;}
 V3 nrm(V3 n)const{return norm(cross(b,c)*n.x+cross(c,a)*n.y+cross(a,b)*n.z);}};
inline M34 operator*(const M34&m,const M34&n){M34 r;r.a=m.vec(n.a);r.b=m.vec(n.b);r.c=m.vec(n.c);r.p=m.pt(n.p);return r;}
inline M34 T(V3 p){M34 m;m.p=p;return m;} inline M34 S(float s){M34 m;m.a=V3(s,0,0);m.b=V3(0,s,0);m.c=V3(0,0,s);return m;}
inline M34 S3(float x,float y,float z){M34 m;m.a=V3(x,0,0);m.b=V3(0,y,0);m.c=V3(0,0,z);return m;}
inline M34 R(V3 ax,float ang){ax=norm(ax);float c=cosf(ang),s=sinf(ang),t=1-c;M34 m;
 m.a=V3(t*ax.x*ax.x+c,t*ax.x*ax.y+s*ax.z,t*ax.x*ax.z-s*ax.y);m.b=V3(t*ax.x*ax.y-s*ax.z,t*ax.y*ax.y+c,t*ax.y*ax.z+s*ax.x);m.c=V3(t*ax.x*ax.z+s*ax.y,t*ax.y*ax.z-s*ax.x,t*ax.z*ax.z+c);return m;}
inline M34 Rz(float a){return R(V3(0,0,1),a);} inline M34 Rx(float a){return R(V3(1,0,0),a);} inline M34 Ry(float a){return R(V3(0,1,0),a);}
// frame whose local +Z looks along d
inline M34 frameZ(V3 d,V3 p=V3(),float roll=0){M34 m;m.c=norm(d);basis(m.c,m.a,m.b);if(roll){V3 a=m.a*cosf(roll)+m.b*sinf(roll);m.b=cross(m.c,a);m.a=a;}m.p=p;return m;}
inline M34 fromQuat(const float*q,V3 p,float s=1){float w=q[0],x=q[1],y=q[2],z=q[3];M34 m;
 m.a=V3(1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y))*s;m.b=V3(2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x))*s;m.c=V3(2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y))*s;m.p=p;return m;}
// hashing / rng
inline u32 hash1(u32 x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
inline u32 hash2(u32 a,u32 b){return hash1(a*0x9E3779B9u^hash1(b+0x7F4A7C15u));} inline float u2f(u32 x){return (x>>8)*(1.f/16777216.f);}
inline float hf(u32 a,u32 b=0){return u2f(hash2(a,b));}
struct Rng{u32 s;Rng(u32 x=1):s(hash1(x+12345)){} u32 n(){s=s*747796405u+2891336453u;u32 w=((s>>((s>>28)+4))^s)*277803737u;return (w>>22)^w;}
 float f(){return u2f(n());} float r(float a,float b){return a+(b-a)*f();} float g(){float u=f()+1e-7f;return sqrtf(-2*logf(u))*cosf(2*PI*f());} int i(int k){return int(f()*k);}
 V3 sph(){float z=r(-1,1),a=r(0,2*PI),q=sqrtf(max(0.f,1-z*z));return{q*cosf(a),q*sinf(a),z};}};
// gradient-ish value noise
inline float vn3(V3 p){int X=(int)floorf(p.x),Y=(int)floorf(p.y),Z=(int)floorf(p.z);float fx=p.x-X,fy=p.y-Y,fz=p.z-Z;
 fx=fx*fx*fx*(fx*(fx*6-15)+10);fy=fy*fy*fy*(fy*(fy*6-15)+10);fz=fz*fz*fz*(fz*(fz*6-15)+10);
 auto h=[&](int i,int j,int k){return u2f(hash1((u32)(X+i)*73856093u^(u32)(Y+j)*19349663u^(u32)(Z+k)*83492791u));};
 return mixf(mixf(mixf(h(0,0,0),h(1,0,0),fx),mixf(h(0,1,0),h(1,1,0),fx),fy),mixf(mixf(h(0,0,1),h(1,0,1),fx),mixf(h(0,1,1),h(1,1,1),fx),fy),fz);}
inline float fbm(V3 p,int o=4){float a=.5f,s=0,w=0;for(int i=0;i<o;i++){s+=a*vn3(p);w+=a;a*=.5f;p=V3(p.y*2.03f+17.1f,p.z*2.01f-3.7f,p.x*2.02f+9.2f);}return s/w;}
inline float n1(float x,u32 seed=0){int i=(int)floorf(x);float f=x-i;f=f*f*(3-2*f);return mixf(hf(i,seed),hf(i+1,seed),f)*2-1;} // smooth 1D noise in [-1,1]
// Owen-scrambled Sobol (Burley 2020)
inline u32 rev(u32 x){return __builtin_bswap32(((x&0x0f0f0f0fu)<<4|(x>>4&0x0f0f0f0fu))&0x33333333u)<<2|0;}
inline u32 bitrev(u32 x){x=__builtin_bswap32(x);x=((x>>4)&0x0f0f0f0fu)|((x&0x0f0f0f0fu)<<4);x=((x>>2)&0x33333333u)|((x&0x33333333u)<<2);x=((x>>1)&0x55555555u)|((x&0x55555555u)<<1);return x;}
inline u32 lkperm(u32 x,u32 s){x+=s;x^=x*0x6c50b47cu;x^=x*0xb82f1e52u;x^=x*0xc7afe638u;x^=x*0x8d22f6e6u;return x;}
inline u32 nus(u32 x,u32 s){return bitrev(lkperm(bitrev(x),s));}
inline V2 sobol2(u32 i,u32 seed){i=nus(i,seed);u32 x=bitrev(i),y=0,v=0x80000000u;for(u32 k=i;k;k>>=1,v^=v>>1)if(k&1)y^=v;return{u2f(nus(x,hash2(seed,1))),u2f(nus(y,hash2(seed,2)))};}
// textures
struct Tex{int w=0,h=0,c=0;vector<u8>d;bool load(const string&f){FILE*F=fopen(f.c_str(),"rb");if(!F){fprintf(stderr,"tex missing %s\n",f.c_str());return false;}int k[3];if(fread(k,4,3,F)!=3){fclose(F);return false;}w=k[0];h=k[1];c=k[2];d.resize((size_t)w*h*c);size_t r=fread(d.data(),1,d.size(),F);fclose(F);return r==d.size();}
 V3 px(int x,int y)const{x=((x%w)+w)%w;y=((y%h)+h)%h;const u8*q=&d[((size_t)y*w+x)*c];if(c>=3)return V3(sqr(q[0]/255.f),sqr(q[1]/255.f),sqr(q[2]/255.f));return V3(q[0]/255.f);}
 V3 at(float u,float v)const{if(!w)return V3(.5f);u=u*w-.5f;v=v*h-.5f;int x=(int)floorf(u),y=(int)floorf(v);float a=u-x,b=v-y;return mix(mix(px(x,y),px(x+1,y),a),mix(px(x,y+1),px(x+1,y+1),a),b);}};
// parallel for
inline void pfor(int n,const std::function<void(int)>&f,int nt=0){if(!nt)nt=max(1u,std::thread::hardware_concurrency());std::atomic<int>k{0};vector<std::thread>t;for(int i=0;i<nt;i++)t.emplace_back([&]{for(int j;(j=k++)<n;)f(j);});for(auto&x:t)x.join();}
// one sun for street, mountain and lake (local azimuth, elevation in degrees)
const float SUN_AZ=-46.f,SUN_EL=32.f;inline V3 sunDir(){float a=SUN_AZ*PI/180,e=SUN_EL*PI/180;return V3(cosf(e)*cosf(a),cosf(e)*sinf(a),sinf(e));}
