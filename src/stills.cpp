// stills — look-development views of the world
#include "world.h"
#include <chrono>
TexSet TX;
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
inline void loadProbes(World&w,const char*f){Scene&S=w.S;FILE*F=fopen(f,"rb");if(F){Probes&p=S.pb;int k[3];float o[4];if(fread(k,4,3,F)==3&&fread(o,4,4,F)==4){p.nx=k[0];p.ny=k[1];p.nz=k[2];p.o=V3(o[0],o[1],o[2]);p.cell=o[3];p.c.resize((size_t)4*k[0]*k[1]*k[2]);if(fread(p.c.data(),12,p.c.size(),F)==p.c.size())p.ok=true;}fclose(F);if(p.ok)return;}
 S.bakeProbes(V3(-112,-9,-7),V3(120,9,19),1.f,80,2);Probes&p=S.pb;F=fopen(f,"wb");int k[3]={p.nx,p.ny,p.nz};float o[4]={p.o.x,p.o.y,p.o.z,p.cell};fwrite(k,4,3,F);fwrite(o,4,4,F);fwrite(p.c.data(),12,p.c.size(),F);fclose(F);}
int main(int ac,char**av){int W=atoi(av[1]),H=atoi(av[2]),spp=atoi(av[3]);bool town=atoi(av[4]);World w;Scene&S=w.S;S.sun=sunDir();S.pano.load("assets/dome.pano");static Pano far;far.load("assets/far.pano");S.live=[&](V3 d){float e=asinf(d.z);if(e<far.e1-.002f){float o[4];far.at(d,o);return V3(o[0],o[1],o[2]);}return S.sky(d);};
 double t=now();w.full=false;w.build(town,1);printf("build %.1fs protos %zu trees %zu town %zu\n",now()-t,S.pr.size(),w.ti.size(),w.town.n());t=now();w.update(0,.02f,V3(0,0,5));printf("update %.2f\n",now()-t);t=now();loadProbes(w,"assets/probes.bin");printf("probes %.1f\n",now()-t);
 struct Vw{V3 p,t;float fov,ap,fo;};vector<Vw>vs;for(int i=5;i<ac;i++){Vw v;float a[9];sscanf(av[i],"%f,%f,%f,%f,%f,%f,%f,%f,%f",a,a+1,a+2,a+3,a+4,a+5,a+6,a+7,a+8);v={V3(a[0],a[1],a[2]),V3(a[3],a[4],a[5]),a[6],a[7],a[8]};vs.push_back(v);}
 Film F;Denoiser D;for(size_t k=0;k<vs.size();k++){auto&v=vs[k];Camera c;c.p0=c.p1=v.p;c.f0=c.f1=norm(v.t-v.p);c.r0=c.r1=norm(cross(c.f0,V3(0,0,1)));c.fov=v.fov;c.aper=v.ap;c.focus=v.fo;F.init(W,H);t=now();Shaft sh;shafts(S,c,W,H,sh,16,1);double t1=now();renderFrame(S,c,F,sh,spp,k);double t2=now();D.run(F);printf("view %zu shaft %.2f render %.2f dn %.2f\n",k,t1-t,t2-t1,now()-t2);char f[99];sprintf(f,"out/s%zu.f32",k);FILE*o=fopen(f,"wb");fwrite(&W,4,1,o);fwrite(&H,4,1,o);fwrite(F.c.data(),12,F.c.size(),o);fclose(o);}
}
