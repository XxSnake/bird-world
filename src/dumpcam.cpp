// dumpcam — writes the flight as numbers for the sound and for motion analysis
#include "flight.h"
TexSet TX;
int main(){Flight f;f.build();Wind W;W.g=f.gusts();FILE*o=fopen("out/flight.csv","w");fprintf(o,"t,world,x,y,z,h,dx,dy,dz,roll,flap,fold,burst,lx,ly,lz,fov,focus,wind\n");for(int i=0;i<=108*96;i++){float t=i/96.f;V3 p=f.smp(f.P,t),d=f.smp(f.D,t),l=f.leafC(t);float a,b;f.wings(t,a,b);fprintf(o,"%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.5f,%.5f,%.5f,%.4f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.2f,%.3f,%.4f\n",t,f.world(t),p.x,p.y,p.z,p.z-G(p.x),d.x,d.y,d.z,f.smp(f.Rl,t),a,b,f.flapE.at(t),l.x,l.y,l.z,f.fov.at(t),f.foc.logAt(t),W.at(p.x,f.world(t)));}fclose(o);}
