// Anisotropic particle kernels and sparse surface nets.
// World coordinates are metres. PCA is evaluated on particle neighbours,
// independent of the resolution of the isosurface. Each block is visited once.
// Yu & Turk, "Reconstructing surfaces of particle-based fluids using
// anisotropic kernels", ACM TOG 32(1). Our support lengths, centroid blending,
// smoothing and spray regularisation are calibration parameters.
#include <pybind11/pybind11.h>
#include <pybind11/numpy.h>
#include <vector>
#include <array>
#include <algorithm>
#include <cmath>
#include <cstring>
#include <memory>
#include <stdexcept>
namespace py=pybind11;
using std::max; using std::min;
constexpr int B=8;
struct P{
    float x,y,z;
    P operator+(P b)const{return {x+b.x,y+b.y,z+b.z};}
    P operator-(P b)const{return {x-b.x,y-b.y,z-b.z};}
    P operator*(float s)const{return {x*s,y*s,z*s};}
    P &operator+=(P b){x+=b.x;y+=b.y;z+=b.z;return *this;}
    float dot(P a)const{return x*a.x+y*a.y+z*a.z;}
    float &operator[](int i){return i==0?x:i==1?y:z;}
    float operator[](int i)const{return i==0?x:i==1?y:z;}
};
float clip(float u,float l=0.f,float r=1.f){return max(l,min(r,u));}
using Face=std::array<int,4>;
struct K{
    P c,r;
    float A[3][3],s;
};
struct Grid{
    int nx,ny,nz,slab,blocks;float h,inv;P o;
    Grid(P lo,P hi,float dx,int stride=1): h(dx),inv(1.f/dx),o(lo){
        auto count=[&](float e){return (int(std::ceil(e*inv/stride))+1)*stride;};
        nx=count(hi.x-lo.x);ny=count(hi.y-lo.y);nz=count(hi.z-lo.z);slab=nx*ny;
        if(int64_t(slab)*nz>=1950000000LL)throw std::runtime_error("grid too large");
        blocks=slab*nz;
    }
    int index(P p)const{
        P x=(p-o)*inv;
        return int(x.x)+nx*int(x.y)+slab*int(x.z);
    }
};
struct Cloud{
    P *p;int n;
    Grid g;
    std::vector<int> head,next;
    float dp;
    Cloud(P *ps,int sz,P lo,P hi,float d):p(ps),n(sz),g(lo,hi,3.38f*d),head(g.blocks,-1),next(n),dp(d){
        for(int i=0;i<n;i++){int j=g.index(p[i]);next[i]=head[j];head[j]=i;}
    }
    K kernel(int i,float voxel)const{
        float r2=g.inv*g.inv;
        float a[3][3]={};P u={0,0,0};
        int home=g.index(p[i]),near=0;float sum=0;
        for(int dz=-g.slab;dz<=g.slab;dz+=g.slab)for(int dy=-g.nx;dy<=g.nx;dy+=g.nx)
        for(int dx=-1;dx<=1;dx++)for(int k=head[home+dz+dy+dx];k>=0;k=next[k]){
            P d=p[k]-p[i];float q=d.dot(d)*r2;if(q>1)continue;
            float w=1.f-q*sqrtf(q);P f=d*g.inv;
            u+=f*w;sum+=w;near++;
            a[0][0]+=f.x*f.x*w;a[0][1]+=f.x*f.y*w;a[0][2]+=f.x*f.z*w;
            a[1][1]+=f.y*f.y*w;a[1][2]+=f.y*f.z*w;a[2][2]+=f.z*f.z*w;
        }
        u=u*(1.f/sum);
        for(int j=0;j<3;j++)for(int k=j;k<3;k++)
            a[k][j]=a[j][k]=a[j][k]/sum-u[j]*u[k];
        // Jacobi rotations for a symmetric, positive semi-definite matrix.
        float V[3][3]={{1,0,0},{0,1,0},{0,0,1}};
        for(int t=0;t<4;t++)for(int j=0;j<2;j++)for(int k=j+1;k<3;k++){
            float cross=a[j][k];if(fabsf(cross)<1e-7f)continue;
            float u0=(a[k][k]-a[j][j])/(2*cross);
            float v=copysignf(1.f,u0)/(fabsf(u0)+sqrtf(1+u0*u0));
            float c=1.f/sqrtf(1.f+v*v),s=c*v;
            a[j][j]-=v*cross;a[k][k]+=v*cross;a[j][k]=a[k][j]=0;
            int l=3-j-k;
            float x=a[l][j],y=a[l][k];
            a[j][l]=a[l][j]=c*x-s*y;a[k][l]=a[l][k]=s*x+c*y;
            for(int b=0;b<3;b++){
                float v0=V[b][j],v1=V[b][k];
                V[b][j]=c*v0-s*v1;V[b][k]=s*v0+c*v1;
            }
        }
        float alpha=clip((near-7)/38.f);
        float big=max(.0001f,max(max(a[0][0],a[1][1]),a[2][2]));
        float lambda[3],product=1;
        for(int j=0;j<3;j++){
            lambda[j]=1+alpha*(sqrtf(max(.108f*big,a[j][j])/big)-1);
            product*=lambda[j];
        }
        const float h=(1.155f+1.085f*clip((near-1)/62.f))*dp;
        float factor=h/cbrtf(product),vol=1.f;
        for(int j=0;j<3;j++){
            float radius=max(.98f*voxel,clip(lambda[j]*factor,h*.514f,h*1.68f));
            lambda[j]=radius;vol*=radius;
        }
        K k{};
        k.c=p[i]+u*(g.h*(.26f+.31f*alpha));
        k.s=1.566681471f*dp*dp*dp/vol;
        for(int j=0;j<3;j++){
            float rr=0;
            for(int b=0;b<3;b++){
                float x=V[j][b]*lambda[b];rr+=x*x;
                for(int z=0;z<3;z++)k.A[j][z]+=V[j][b]*V[z][b]/(lambda[b]*lambda[b]);
            }
            k.r[j]=sqrtf(rr);
        }
        return k;
    }
};
// Allocate scalar and vertex-id pages lazily (jets occupy little of the box).
struct Surface{
    Grid g;
    using Ptr=std::unique_ptr<float,decltype(&free)>;
    Ptr value;std::unique_ptr<int[]> ids;
    std::vector<unsigned char> flags;
    std::vector<int> active;
    std::vector<P> verts;std::vector<Face> faces;
    Surface(P lo,P hi,float dx):g(lo,hi,dx,B),
       value(static_cast<float*>(std::calloc(g.blocks,sizeof(float))),&free),
       ids(new int[g.blocks]),flags(g.blocks/(B*B*B),0){
       if(!value)throw std::bad_alloc();
    }
    void paint(const K& f){
        int lo[3],hi[3];
        P center=(f.c-g.o)*g.inv;
        for(int i=0;i<3;i++){
            lo[i]=int(ceilf(center[i]-g.inv*f.r[i]));
            hi[i]=int(floorf(center[i]+g.inv*f.r[i]));
        }
        for(int z=(lo[2]-1)/B;z<=hi[2]/B;z++)
        for(int y=(lo[1]-1)/B;y<=hi[1]/B;y++)for(int x=(lo[0]-1)/B;x<=hi[0]/B;x++){
            int b=x+g.nx/B*y+g.slab/(B*B)*z;
            if(!flags[b]){flags[b]=1;active.push_back(B*(x+y*g.nx+z*g.slab));}
        }
        const auto& a=f.A;
        const float xx=a[0][0]*g.h*g.h;
        for(int iz=lo[2];iz<=hi[2];iz++){
            float z=(iz-center.z)*g.h;
            for(int iy=lo[1];iy<=hi[1];iy++){
                float y=(iy-center.y)*g.h;
                float d=1.f-a[1][1]*y*y-a[2][2]*z*z-2*a[1][2]*y*z;
                float b=-2*g.h*(a[0][1]*y+a[0][2]*z);
                float *v=value.get()+g.slab*iz+g.nx*iy;
                for(int ix=lo[0];ix<=hi[0];ix++){
                    float x=ix-center.x;
                    float q=d+x*(b-x*xx);
                    if(q>0)v[ix]+=f.s*q*q*q;
                }
            }
        }
    }
    void mesh(float iso){
        float *V=value.get();
        const int e[3]={1,g.nx,g.slab};
        const int offsets[8]={0,1,e[1],e[1]+1,e[2],e[2]+1,e[2]+e[1],e[2]+e[1]+1};
        std::sort(active.begin(),active.end());
        std::vector<std::pair<int,int>> crossed;
        for(int h:active){
            int rx=h%g.nx,ry=h/g.nx%g.ny,rz=h/g.slab;
            for(int z=0;z<B;z++)for(int y=0;y<B;y++)for(int x=0;x<B;x++){
                int id=h+z*g.slab+y*g.nx+x;
                float d[8];int mask=0;
                for(int b=0;b<8;b++){d[b]=V[id+offsets[b]]-iso;mask|=int(d[b]>0)<<b;}
                if(!mask||mask==255)continue;
                P avg{0,0,0};int n=0;
                for(int side=0;side<3;side++){
                    int bit=1<<side;
                    for(int b=0;b<8;b++)if(!(b&bit)&&((mask>>b ^ mask>>(b+bit))&1)){
                        float f=d[b]/(d[b]-d[b+bit]);
                        P pos{float(b&1),float(b>>1&1),float(b>>2&1)};
                        pos[side]+=f;avg+=pos;n++;
                        if(!b)crossed.emplace_back(id,side+3*(mask&1));
                    }
                }
                P cell{float(rx+x),float(ry+y),float(rz+z)};
                ids[id]=int(verts.size());verts.push_back(g.o+(cell+avg*(1.f/n))*g.h);
            }
        }
        faces.reserve(crossed.size());
        for(auto [id,a]:crossed){
            int b=e[(a+1)%3],c=e[(a+2)%3];
            if(a<3)std::swap(b,c);
            faces.push_back({ids[id],ids[id-b],ids[id-b-c],ids[id-c]});
        }
    }
    void smooth(int times){
        std::vector<P> sump(verts.size());std::vector<int> n(verts.size(),0);
        for(auto f:faces)for(int i:f)n[i]+=2;
        for(int t=0;t<2*times;t++){
            std::fill(sump.begin(),sump.end(),P{0,0,0});
            for(auto f:faces)for(int i=0;i<4;i++)sump[f[i]]+=verts[f[(i+1)&3]]+verts[f[(i+3)&3]];
            const float c=t%2==0?.58f:-.563f;
            for(size_t j=0;j<verts.size();j++)if(n[j])verts[j]+=(sump[j]*(1.f/n[j])-verts[j])*c;
        }
    }
};
py::tuple mesh(py::array_t<float,py::array::c_style|py::array::forcecast> pp,float dp,float voxel,float iso,int smooth){
    if(pp.ndim()!=2||pp.shape(1)!=3||pp.shape(0)<1||voxel<=0||dp<=0||iso<=0)throw std::runtime_error("invalid particle data");
    int count=pp.shape(0);
    auto p=(P*)pp.mutable_data();P lo=p[0],hi=p[0];
    for(int i=0;i<count;i++)for(int j=0;j<3;j++){lo[j]=min(lo[j],p[i][j]);hi[j]=max(hi[j],p[i][j]);}
    float pad=max(8*dp,4*voxel);P margin={pad,pad,pad};lo=lo-margin;hi=hi+margin;
    Cloud cloud(p,count,lo,hi,dp);
    Surface surf(lo,hi,voxel);
    {
        py::gil_scoped_release release;
        for(int i=0;i<count;i++)surf.paint(cloud.kernel(i,voxel));
        surf.mesh(iso);
        surf.smooth(smooth);
    }
    py::array_t<float> v({int(surf.verts.size()),3});
    py::array_t<int> f({int(surf.faces.size()),4});
    std::memcpy(v.mutable_data(),surf.verts.data(),sizeof(P)*surf.verts.size());
    std::memcpy(f.mutable_data(),surf.faces.data(),sizeof(Face)*surf.faces.size());
    return py::make_tuple(v,f);
}
PYBIND11_MODULE(surface,m){m.def("mesh",&mesh);}
