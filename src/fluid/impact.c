// Drop entering the pool: adaptive two-phase Navier–Stokes in (z,r).
// metres, seconds, kg. A small axisymmetric neighbourhood with an open top.
// The moving interface is represented by volume fractions. Local impact model.
#include "axi.h"
#include "navier-stokes/centered.h"
#define mu(f) (1./(clamp(f,0.,1.)*(1./mu1-1./mu2)+1./mu2))
#include "two-phase.h"
#include "navier-stokes/conserving.h"
#include "tension.h"
#include "reduced.h"
#include "fractions.h"
#include <sys/stat.h>
static double Ddrop=0.003, Vdrop=4, depth0=.0165, stop_at=.092;
static double frame_dt=.0005;
static int resolution=9;
static int k=0;
static char dir[600];
static double mass0=0;
u.n[right]=neumann(0);
u.t[right]=neumann(0);
p[right]=dirichlet(0);
pf[right]=dirichlet(0);
u.n[left]=dirichlet(0);
u.t[left]=dirichlet(0);
u.n[top]=dirichlet(0);
u.t[top]=neumann(0);

int main(int argc, char **argv){
  if(argc<6)return 2;
  snprintf(dir,sizeof(dir),"%s",argv[1]); mkdir(dir,0755);
  Ddrop=atof(argv[2])/1000.; Vdrop=atof(argv[3]);
  resolution=atoi(argv[4]);stop_at=atof(argv[5]);
  if(argc>6)frame_dt=atof(argv[6]);
  size(.056);
  origin(-depth0,0.);
  init_grid(64);
  rho1=998.2;rho2=1.204;
  mu1=1.002e-3;mu2=1.81e-5;f.sigma=.0728;
  G.x=-9.80665;
  NITERMAX=160;TOLERANCE=1.e-7;CFL=.31;
  fprintf(stderr,"drop %.2f mm at %.3f m/s. Re %.2f We %.2f Fr %.2f levels %d voxel %.3f um\n",
    1000.*Ddrop,Vdrop,rho1*Vdrop*Ddrop/mu1,rho1*Vdrop*Vdrop*Ddrop/f.sigma,
    Vdrop/sqrt(-G.x*Ddrop),resolution,L0/(1<<resolution)*1.e6);
  run();
}
event init(t=0){
  double r0=Ddrop*.5,at=r0+.00090;
  refine (level<resolution && ((fabs(x-at)<r0+.0012&&y<r0+.0018)||(fabs(x)<.00074&&y<.008)));
  fraction(f,max(-x,r0-sqrt(sq(x-at)+sq(y))));
  foreach(){
    double factor=x>.00045 && sqrt(sq(x-at)+sq(y))<=r0+.00044;
    u.x[]= -Vdrop*factor;
    u.y[]=0.;
  }
  boundary({f,u.x,u.y});
}
event solver(i+=190){
  fprintf(stderr,"iter %d %.9g dt=%.7g mg=%d\n",i,t,dt,mgp.i);fflush(stderr);
  if(dt<1.e-10 && i>20 && t<stop_at-1.e-8)return 1;
}
event adapt(i++){
  adapt_wavelet({f,u.x,u.y},(double[]){.00175,.041,.041},resolution,5);
}
event interface_output(t=0;t+=frame_dt;t<=stop_at){
  char path[768];
  if(k%10==0 || k<4){
    double mass=0,umax=0,zmax=-1;long n=0;
    foreach(reduction(+:mass) reduction(+:n) reduction(max:umax) reduction(max:zmax)){
      mass+=f[]*dv();n++;
      if(f[]>.5){
        umax=max(umax,sqrt(sq(u.x[])+sq(u.y[])));
        if(y<.033)zmax=max(zmax,x);
      }
    }
    mass*=2.*pi;
    if(k==0)mass0=mass;
    fprintf(stderr,"t=%.6f n=%ld steps=%d h=%.7f vmax=%.4f water=%.12g drift/drop=%+.6g pressure=%d\n",
      t,n,i,zmax,umax,mass,(mass-mass0)/(pi*Ddrop*Ddrop*Ddrop/6.),mgp.i);
    fflush(stderr);
  }
  snprintf(path,sizeof(path),"%s/%05d.dat",dir,k++);
  FILE *fp=fopen(path,"w");if(!fp)return 1;
  output_facets(f,fp);fclose(fp);
}
event finish(t=stop_at){fprintf(stderr,"COMPLETE %d %.6f\n",k,t);return 1;}
