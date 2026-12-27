#include "render.h"
#include "plants.h"
#include <chrono>
TexSet TX;
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
int main(int ac,char**av){int W=atoi(av[1]),H=atoi(av[2]),spp=atoi(av[3]);string td="assets/tex/";TX.bark.load(td+"bark.rtx");TX.barkD.load(td+"barkD.rtx");TX.granite.load(td+"granite.rtx");TX.plaster.load(td+"plaster.rtx");TX.wood.load(td+"wood.rtx");TX.rock.load(td+"rock.rtx");
 Scene S;vector<Twig>tw(20);vector<int>tp;for(int i=0;i<20;i++){tw[i].build(100+i,1,7,3);}
 printf("twig tris %zu leaves %zu\n",tw[0].mesh.tris(),tw[0].lv.size());
 vector<Tree>tr;for(int i=0;i<4;i++){tr.push_back(makeTree(7+i,20,10.5f+i*.6f,3.0f,3.6f));}
 for(auto&t:tr){t.proto=S.addProto(&t.trunk);size_t n=0;t.skin.resize(t.limb.size());for(size_t q=0;q<t.limb.size();q++){auto&l=t.limb[q];t.skin[q].build(l,tw,q*17+3);l.proto=S.addProto(&t.skin[q].m,true);n+=l.tw.size();}printf("limbs %zu twigs %zu\n",t.limb.size(),n);}
 Mesh g;g.quadP(V3(-60,-20,0),V3(60,-20,0),V3(60,20,0),V3(-60,20,0),M_PAVE);int gp=S.addProto(&g);Group st;st.moving=false;st.mask=3;st.add(gp,M34(),1);
 Mesh wl;wl.box(V3(-60,7.5f,0),V3(60,8,6),M_PLASTER);int wp=S.addProto(&wl);st.add(wp,M34(),2);
 Group dy;dy.mask=3;dy.moving=false;Rng r(5);for(int i=0;i<16;i++){int k=r.i(4);V3 p(-28+(i/2)*7.f+r.r(-.6f,.6f),(i&1)?4.6f:-4.6f,0);M34 X;float s=r.r(.9f,1.1f);X=T(p)*Rz(r.r(0,6.28f))*::S(s);auto&t=tr[k];dy.add(t.proto,X,i);for(auto&l:t.limb){M34 L=X*T(l.base);dy.add(l.proto,L,r.n());}}
 S.gr={&st,&dy};double t0=now();S.commit();printf("inst %zu commit %.2fs\n",dy.n(),now()-t0);S.sun=norm(V3(cosf(.45f)*cosf(-.56f),cosf(.45f)*sinf(-.56f),sinf(.45f)));
 t0=now();{double t1=now();for(auto&T:tw)T.pose(1,.5f);for(auto&t:tr)pfor(t.skin.size(),[&](int i){t.skin[i].pose(1.f,.5f);S.refit(t.limb[i].proto);});printf("pose+refit %.2fs\n",now()-t1);S.commit();}
 t0=now();S.bakeProbes(V3(-35,-9,0),V3(35,9,14),1.f,96,2);printf("probes %.2fs\n",now()-t0);
 struct Vw{V3 p,t;float fov,ap,fo;}vs[]={{V3(-26,-1,1.7f),V3(10,0,6),75,.004f,12},{V3(-12,1,6.8f),V3(20,-6,8.5f),80,.003f,5},{V3(-3.2f,4.0f,6.0f),V3(6,1,6.2f),55,.004f,.9f}};
 Film F;Denoiser D;for(int k=0;k<3;k++){auto&v=vs[k];Camera c;c.p0=c.p1=v.p;c.f0=c.f1=norm(v.t-v.p);c.r0=c.r1=norm(cross(c.f0,V3(0,0,1)));c.fov=v.fov;c.aper=v.ap;c.focus=v.fo;F.init(W,H);t0=now();renderFrame(S,c,F,spp,k);double a=now()-t0;t0=now();D.run(F);double b=now()-t0;t0=now();volumetrics(S,c,F,20,1,.0035f,60);printf("view %d render %.2fs denoise %.2f vol %.2f\n",k,a,b,now()-t0);
  char f[99];sprintf(f,"out/t%d.f32",k);FILE*o=fopen(f,"wb");fwrite(&W,4,1,o);fwrite(&H,4,1,o);fwrite(F.c.data(),12,F.c.size(),o);fclose(o);}
}
