// Building-scale wind lookup. Coordinates in model metres, directions FROM true north.
// Regularised D3Q19, Smagorinsky SGS, iMEM ground stress, building bounce-back and crown drag.
// Usage: wind obstacles.bin output.f32 from_degrees [spinup] [averageSteps] [stride]
// Data output is cell-major float4 (mean x,y,z; mean kinetic speed squared) in U10 units.
#include <cuda_runtime.h>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <string>
#include <algorithm>
#include <chrono>
using byte=uint8_t;
struct Box{int nx,ny,nz;float dx,x0,y0;};
struct Run{Box box;float ex,ey,u10,z0;int n;};
#define CU(F) do{cudaError_t rc=(F);if(rc!=cudaSuccess){fprintf(stderr,"CUDA failure at %d, %s\n",__LINE__,cudaGetErrorString(rc));exit(2);}}while(0)
constexpr int Q=19;
__device__ __forceinline__ int cx(int k){
    const int x[Q]={0,1,-1,0,0,0,0,1,-1,1,-1,1,-1,1,-1,0,0,0,0};
    return x[k];
}
__device__ __forceinline__ int cy(int k){
    const int y[Q]={0,0,0,1,-1,0,0,1,-1,-1,1,0,0,0,0,1,-1,1,-1};
    return y[k];
}
__device__ __forceinline__ int cz(int k){
    const int z[Q]={0,0,0,0,0,1,-1,0,0,0,0,1,-1,-1,1,1,-1,-1,1};
    return z[k];
}
__device__ __forceinline__ float w(int k){return k==0?1.f/3:k<7?1.f/18:1.f/36;}
__device__ __forceinline__ int opp(int k){return k?(((k-1)^1)+1):0;}
__device__ __forceinline__ float speed10(Run a,int z){
    return a.u10*logf(1+(z+.5f)*a.box.dx/a.z0)/logf(1+10.f/a.z0);
}
__device__ __forceinline__ float eq(int k,float x,float y,float z,float base){
    float cu=cx(k)*x+cy(k)*y+cz(k)*z;
    return w(k)*(base+cu*(3.f+4.5f*cu));
}
__global__ void initial(Run a,float* __restrict__ pop,const byte* __restrict__ mask){
    int i=blockIdx.x*blockDim.x+threadIdx.x;if(i>=a.n)return;
    int z=i/(a.box.nx*a.box.ny);
    float u=mask[i]==255?0:speed10(a,z)*.04f;
    #pragma unroll
    for(int k=0;k<Q;++k)pop[i+k*a.n]=eq(k,u*a.ex,u*a.ey,0,1-1.5f*u*u);
}
__global__ void advance(Run a,const float* __restrict__ src,float* __restrict__ dest,
                    const byte* __restrict__  mask,float ramp,float2* __restrict__ ground){
    int i=blockIdx.x*blockDim.x+threadIdx.x;
    if(i>=a.n||mask[i]==255)return;
    const int nx=a.box.nx,ny=a.box.ny,xy=nx*ny,N=a.n;
    int x=i%nx,y=i/nx%ny,z=i/xy;
    int edge=min(min(x,nx-1-x),min(y,ny-1-y));
    int lid=a.box.nz-1-z;
    if(edge==0||!lid){
        float s=ramp*speed10(a,z);
        #pragma unroll
        for(int k=0;k<Q;++k)dest[i+k*N]=eq(k,s*a.ex,s*a.ey,0,1-1.5f*s*s);
        return;
    }
    // Stream and reduce the retained Hermite moments.
    float r=0,mx=0,my=0,mz=0,xx=0,yy=0,zz=0,sxy=0,sxz=0,syz=0;
    #pragma unroll
    for(int k=0;k<Q;++k){
        int j=i-cx(k)-cy(k)*nx-cz(k)*xy;
        bool blocked=(z==0&&cz(k)>0)||mask[max(j,0)]==255;
        float f=blocked?src[i+opp(k)*N]:src[j+k*N];
        r+=f;mx+=f*cx(k);my+=f*cy(k);mz+=f*cz(k);
        xx+=f*cx(k)*cx(k);yy+=f*cy(k)*cy(k);zz+=f*cz(k)*cz(k);
        sxy+=f*cx(k)*cy(k);sxz+=f*cx(k)*cz(k);syz+=f*cy(k)*cz(k);
    }
    // Invert the tangential momentum exchange for the 4 oblique ground links.
    // Neutral surface layer iMEM. See the engineering notes, Eqs 25-27.
    // The response is reconstructed in moment space, before regularisation.
    if(z==0){
        const float bx=2*(src[i+12*N]-src[i+13*N]);
        const float by=2*(src[i+16*N]-src[i+17*N]);
        const int j=i+xy;
        float u=0,v=0,r2=0;
        if(mask[j]!=255){
            #pragma unroll
            for(int k=0;k<Q;k++){
                const float f=src[j+k*N]; u+=cx(k)*f;v+=cy(k)*f;r2+=f;
            }
            u/=r2;v/=r2;
        }
        float2 a0=ground[i];
        a0.x+=(u-a0.x)*.038f;a0.y+=(v-a0.y)*.038f;
        ground[i]=a0;
        // Neutral roughness scale for paving and short grass. Resolved buildings
        // and trees already extract momentum at their respective heights.
        const float alpha=.41f/logf(1+1.5f*a.box.dx/.026f);
        float d=-r*alpha*alpha*hypotf(a0.x,a0.y);
        float fx=d*a0.x-bx,fy=d*a0.y-by;
        mx+=fx;my+=fy;sxz+=fx;syz+=fy;
    }
    const float inv=1/r;
    float ux=mx*inv,uy=my*inv,uz=mz*inv;
    xx-=r/3+mx*ux;yy-=r/3+my*uy;zz-=r/3+mz*uz;
    sxy-=mx*uy;sxz-=mx*uz;syz-=my*uz;
    // Filter non-hydrodynamic modes before relaxing the stress.
    float norm=xx*xx+yy*yy+zz*zz+2*(sxy*sxy+sxz*sxz+syz*syz);
    constexpr float tau0=.508f,Cs=.154f;
    float tau=.5f*(tau0+sqrtf(tau0*tau0+18.f*Cs*Cs*inv*sqrtf(2*norm)));
    float visc=4.5f*(1-1/tau);
    // Distributed drag. a_l = 1.8 m^2 m^-3 in the densest part, C_d=.20.
    if(mask[i]!=0){
        float drag=1/(1+(.20f*1.8f/103.f)*a.box.dx*mask[i]*sqrtf(ux*ux+uy*uy+uz*uz));
        ux*=drag;uy*=drag;uz*=drag;
    }
    if(edge<16||lid<13){
        float b=fmaxf(1.f-edge/16.f,1.f-lid/13.f);
        b=b*b*.51f;
        float u=ramp*speed10(a,z);
        r+=(1-r)*b;ux+=(u*a.ex-ux)*b;uy+=(u*a.ey-uy)*b;uz*=1-b;visc*=1-b;
    }
    float base=1-1.5f*(ux*ux+uy*uy+uz*uz);
    float tr=(xx+yy+zz)/3;
    #pragma unroll
    for(int k=0;k<Q;++k){
        float g=xx*cx(k)*cx(k)+yy*cy(k)*cy(k)+zz*cz(k)*cz(k)
             +2*(sxy*cx(k)*cy(k)+sxz*cx(k)*cz(k)+syz*cy(k)*cz(k))-tr;
        dest[i+k*N]=r*eq(k,ux,uy,uz,base)+w(k)*visc*g;
    }
}
__global__ void sample(Run a,const float* __restrict__ pop,const byte* __restrict__ mask,
                    float4* __restrict__ out,float fraction,int *stats){
    int i=blockIdx.x*blockDim.x+threadIdx.x;
    if(i>=a.n||mask[i]==255)return;
    float r=0,x=0,y=0,z=0;
    #pragma unroll
    for(int k=0;k<Q;++k){float f=pop[i+k*a.n];r+=f;x+=f*cx(k);y+=f*cy(k);z+=f*cz(k);}
    float inv=1/(a.u10*r);x*=inv;y*=inv;z*=inv;
    float v2=x*x+y*y+z*z;
    if(fraction>0){float4 p=out[i];out[i]=make_float4(p.x+x*fraction,p.y+y*fraction,p.z+z*fraction,p.w+v2*fraction);}
    if(stats){
        int bad=(!isfinite(v2)||!isfinite(r)||r<.4f||r>1.6f);
        int vmax=int(10000*sqrtf(v2)),rmax=int(1.e6f*fabsf(r-1.f));
        for(int mask=16;mask>0;mask>>=1){
            vmax=max(vmax,__shfl_xor_sync(__activemask(),vmax,mask));
            rmax=max(rmax,__shfl_xor_sync(__activemask(),rmax,mask));
        }
        if(bad)atomicAdd(stats,1);
        if((__activemask()&((1U<<(threadIdx.x%32))-1))==0){
            atomicMax(stats+1,vmax);atomicMax(stats+2,rmax);
        }
    }
}
static double elapsed(){static auto t=std::chrono::steady_clock::now();return std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count();}
int main(int argc,char** argv){
    if(argc<4)return 1;
    setbuf(stdout,nullptr);
    int warm=argc>4?atoi(argv[4]):12500,tail=argc>5?atoi(argv[5]):3500,stride=argc>6?atoi(argv[6]):25;
    int total=warm+tail,samples=tail/stride;
    if(samples<1)return 1;
    FILE *in=fopen(argv[1],"rb");Box b;
    if(!in||fread(&b,sizeof(b),1,in)!=1)return 1;
    int N=b.nx*b.ny*b.nz;
    std::vector<byte> h(N);if(fread(h.data(),1,N,in)!=N)return 1;fclose(in);
    double theta=(atof(argv[3])+180.-151.7)*M_PI/180.;
    Run a{b,float(cos(M_PI/2-theta)),float(cos(theta)),.046f,.12f,N};
    printf("grid=%dx%dx%d dx=%.2fm from=%s unit=%.4f,%.4f Uref=%.3f steps=%d+%d samples=%d\n",b.nx,b.ny,b.nz,b.dx,argv[3],a.ex,a.ey,a.u10,warm,tail,samples);
    byte* mask;float *f,*g;float4* out;float2* ground;int *st;
    CU(cudaMalloc(&mask,N));CU(cudaMemcpy(mask,h.data(),N,cudaMemcpyHostToDevice));
    CU(cudaMalloc(&f,size_t(N)*Q*sizeof(float)));CU(cudaMalloc(&g,size_t(N)*Q*sizeof(float)));
    CU(cudaMalloc(&out,N*sizeof(float4)));CU(cudaMemset(out,0,N*sizeof(float4)));CU(cudaMalloc(&st,3*sizeof(int)));
    CU(cudaMalloc(&ground,sizeof(float2)*b.nx*b.ny));
    CU(cudaMemset(ground,0,sizeof(float2)*b.nx*b.ny));
    int blocks=(N+255)/256;
    initial<<<blocks,256>>>(a,f,mask);
    CU(cudaDeviceSynchronize());elapsed();int count=0;
    for(int j=1;j<=total;j++){
        float t=std::min(1.f,j/480.f);
        advance<<<blocks,256>>>(a,f,g,mask,.04f+.96f*t*t*(3-2*t),ground);std::swap(f,g);
        bool report=j==1||j==200||j%1000==0||j==total;
        bool add=j>warm&&((j-warm)%stride==0);
        if(report)CU(cudaMemset(st,0,3*sizeof(int)));
        if(add||report)sample<<<blocks,256>>>(a,f,mask,out,add?1.f/samples:0.f,report?st:nullptr);
        count+=add;
        if(report){
            int stats[3];CU(cudaMemcpy(stats,st,sizeof(stats),cudaMemcpyDeviceToHost));
            double sec=elapsed();
            printf("step %5d/%d %.3f GLUPS  %.1f s eta %.0f s | max speed/U10 %.4f  max dr %.5f  invalid %d\n",j,total,1.e-9*N*j/sec,sec,(total-j)*sec/j,stats[1]/1.e4,stats[2]/1.e6,stats[0]);
            if(stats[0])return 2;
        }
    }
    if(count!=samples)return 2;
    std::vector<float4> host(N);
    CU(cudaMemcpy(host.data(),out,sizeof(float4)*N,cudaMemcpyDeviceToHost));
    printf("profile at centre u/Uref:");
    for(int k: {0,1,3,5,8,10,15,20,28,38,50}){
        if(k>=b.nz)continue;
        auto v=host[N/b.nz*k+b.nx*(b.ny/2)+b.nx/2];
        float theory=logf(1+(k+.5f)*b.dx/a.z0)/logf(1+10.f/a.z0);
        printf(" h%.1f %.3f/%.3f",(k+.5f)*b.dx,hypotf(v.x,v.y),theory);
    } puts("");
    std::string temp=std::string(argv[2])+".part";
    FILE *fp=fopen(temp.c_str(),"wb");if(!fp)return 3;
    if(fwrite(&b,sizeof(b),1,fp)!=1||fwrite(host.data(),sizeof(float4),N,fp)!=N||fclose(fp))return 3;
    if(rename(temp.c_str(),argv[2]))return 3;
    printf("complete %s\n",argv[2]);return 0;
}
