// mesh.h — triangle meshes + shape builders
#pragma once
#include "core.h"
enum Mat:u8{M_LEAF,M_BARK,M_PLASTER,M_TILE,M_WOOD,M_PAVE,M_CLOTH,M_SKIN,M_PANEL,M_GLASS,M_STONE,M_PLAIN,M_SIGN,M_INDIGO,M_KERB,M_GRASS,M_WATER,M_METAL,M_FOLIAGE,M_LANTERN,M_ASPHALT,M_BIRD,M_BRICK,M_WHITEWASH};
struct Mesh{vector<V3>P,N;vector<V2>uv;vector<V3>col;vector<u32>idx;vector<u8>mat;vector<u32>id; // id = per-triangle sub-object seed
 int v(V3 p,V2 t=V2{},V3 c=V3(1),V3 n=V3(0,0,0)){P.push_back(p);uv.push_back(t);col.push_back(c);N.push_back(n);return P.size()-1;}
 void tri(int a,int b,int c,Mat m,u32 i=0){idx.insert(idx.end(),{(u32)a,(u32)b,(u32)c});mat.push_back(m);id.push_back(i);}
 void quad(int a,int b,int c,int d,Mat m,u32 i=0){tri(a,b,c,m,i);tri(a,c,d,m,i);}
 void add(const Mesh&o,const M34&x,int idAdd=0){u32 b=P.size();for(size_t i=0;i<o.P.size();i++){P.push_back(x.pt(o.P[i]));N.push_back(dot(o.N[i],o.N[i])>0?x.nrm(o.N[i]):V3(0,0,0));uv.push_back(o.uv[i]);col.push_back(o.col[i]);}
  for(u32 k:o.idx)idx.push_back(b+k);for(u8 m:o.mat)mat.push_back(m);for(u32 k:o.id)id.push_back(k+idAdd);}
 size_t tris()const{return mat.size();}
 void smooth(){N.assign(P.size(),V3());for(size_t t=0;t<tris();t++){V3 a=P[idx[3*t]],b=P[idx[3*t+1]],c=P[idx[3*t+2]],n=cross(b-a,c-a);for(int k=0;k<3;k++)N[idx[3*t+k]]+=n;}for(auto&n:N)n=norm(n);}
 // box from min to max; uv in metres
 void box(V3 a,V3 b,Mat m,V3 c=V3(1),u32 i=0){V3 q[8];for(int k=0;k<8;k++)q[k]=V3(k&1?b.x:a.x,k&2?b.y:a.y,k&4?b.z:a.z);
  int f[6][4]={{0,2,3,1},{4,5,7,6},{0,1,5,4},{2,6,7,3},{0,4,6,2},{1,3,7,5}};for(int s=0;s<6;s++){int w[4];for(int k=0;k<4;k++){V3 p=q[f[s][k]];V2 t=s<2?V2{p.x,p.y}:(s<4?V2{p.x,p.z}:V2{p.y,p.z});w[k]=v(p,t,c);}quad(w[0],w[1],w[2],w[3],m,i);}}
 void quadP(V3 a,V3 b,V3 c,V3 d,Mat m,V3 cc=V3(1),u32 i=0,bool unit=true){float U=unit?1:len(b-a),W=unit?1:len(d-a);int k=v(a,{0,0},cc);v(b,{U,0},cc);v(c,{U,W},cc);v(d,{0,W},cc);quad(k,k+1,k+2,k+3,m,i);}
 // tapered tube through points, smooth normals. uv = (angle, length)
 void tube(const vector<V3>&p,const vector<float>&r,int seg,Mat m,V3 c=V3(1),u32 i=0,float bump=0,bool cap=true){int n=p.size();if(n<2)return;V3 t,b;basis(norm(p[1]-p[0]),t,b);int base=P.size();float L=0;
  for(int k=0;k<n;k++){V3 d=norm(p[min(k+1,n-1)]-p[max(k-1,0)]);t=norm(t-d*dot(t,d));b=cross(d,t);if(k)L+=len(p[k]-p[k-1]);
   for(int s=0;s<=seg;s++){float a=2*PI*s/seg;V3 o=t*cosf(a)+b*sinf(a);float rr=r[k];if(bump>0){rr*=1+bump*(fbm(p[k]*3.f+o*2.2f+V3(i%97),3)*2-1);}v(p[k]+o*rr,{a/(2*PI),L},c,o);}}
  for(int k=0;k+1<n;k++)for(int s=0;s<seg;s++){int a=base+k*(seg+1)+s;quad(a,a+1,a+seg+2,a+seg+1,m,i);}
  if(cap){for(int e=0;e<2;e++){int k=e?n-1:0;int c0=v(p[k],{0,0},c);for(int s=0;s<seg;s++){int a=base+k*(seg+1)+s;e?tri(c0,a,a+1,m,i):tri(c0,a+1,a,m,i);}}}}
 void sphere(V3 o,V3 r,int nu,int nv,Mat m,V3 c=V3(1),u32 i=0){int b=P.size();for(int y=0;y<=nv;y++)for(int x=0;x<=nu;x++){float a=2*PI*x/nu,t=PI*y/nv;V3 d(cosf(a)*sinf(t),sinf(a)*sinf(t),cosf(t));v(o+d*r,{(float)x/nu,(float)y/nv},c,norm(V3(d.x/r.x,d.y/r.y,d.z/r.z)));}
  for(int y=0;y<nv;y++)for(int x=0;x<nu;x++){int a=b+y*(nu+1)+x;quad(a,a+nu+1,a+nu+2,a+1,m,i);}}
};
