// Cosine-weighted geometric form factors and progressive diffuse radiosity.
// Positions are in the same metre-scale frame as the live application and
// physical cameras. Rays terminate at the actual occluding face. The diffuse
// transfer operator is reused for each bounce and every lighting condition.
#include <pybind11/pybind11.h>
#include <pybind11/numpy.h>
#include <embree4/rtcore.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <cstdio>
#include <vector>
#include <ctime>
#include <omp.h>
namespace py=pybind11;
using namespace std;
using A=py::array_t<float,py::array::c_style|py::array::forcecast>;
constexpr float pi=3.14159265359f;
struct V{
    float x,y,z;
    V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
    V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
    V operator*(float f)const{return {x*f,y*f,z*f};}
};
static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static V v(const float*a){return {a[0],a[1],a[2]};}
static V unit(V a){return a*(1.f/sqrtf(max(dot(a,a),1.e-26f)));}
static V sunRay(float az,float el){az*=pi/180.f;el*=pi/180.f;return {cosf(az)*cosf(el),sinf(az)*cosf(el),sinf(el)};}
static float lum(float x){return min(1.f,max(0.f,x));}
static uint32_t perm(uint32_t a){a^=a>>16;a*=0x7feb352du;a^=a>>15;a*=0x846ca68bu;a^=a>>16;return a;}
static float rnd(uint32_t a){return float(perm(a)>>8)*(1.f/16777216.f);}
struct Quad{float sky,sun,on,night;};
static Quad madd(Quad a,float f,Quad b){return {a.sky+f*b.sky,a.sun+f*b.sun,a.on+f*b.on,a.night+f*b.night};}
struct Face{
    int w,h,idx;
    V center,u,v,normal,dx,dy;
    float su,sv;
};
struct Lamp{
    V p,n,u,w;
    float power,cosMax,s2;
    bool lit;
};
struct Task{int k,y0,y1;};
struct Cell{V p;unsigned face;};
inline RTCRay ray(V p,V d,float farT=400.f){
    return {p.x,p.y,p.z,.00091f,d.x,d.y,d.z,0.f,farT,0xffffffffu,0,0};
}
inline bool clear(RTCScene sc,V p,V d,float z=400.f){
    RTCRay r=ray(p,d,z);
    rtcOccluded1(sc,&r);return r.tfar>=0.f;
}
static A bake(A tris,A props,A rows,A lights,int total,int rays,int lampSteps,int repeats,int threads){
    if(rays<=0||total<=0||rows.shape(1)!=20||props.shape(1)!=2||lights.shape(1)!=20||tris.shape(0)!=props.shape(0))throw invalid_argument("layout");
    A result(vector<py::ssize_t>{total,4});
    if(total>=0xffffff)throw invalid_argument("24-bit form factor indices require < 16.77M surface samples");
    Quad *out=(Quad*)result.mutable_data();
    float *attr=props.mutable_data();
    const int nt=tris.shape(0),nf=rows.shape(0),nl=lights.shape(0);
    RTCDevice device=rtcNewDevice(("threads="+to_string(threads)).c_str());
    if(!device)throw runtime_error("no Embree");
    RTCScene sc=rtcNewScene(device);
    RTCGeometry mesh=rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
    auto *verts=(V*)rtcSetNewGeometryBuffer(mesh,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,sizeof(V),3*nt);
    auto *inds=(uint32_t*)rtcSetNewGeometryBuffer(mesh,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,nt);
    memcpy(verts,tris.data(),nt*3*sizeof(V));for(int j=0;j<nt*3;j++)inds[j]=j;
    rtcCommitGeometry(mesh);rtcAttachGeometry(sc,mesh);rtcReleaseGeometry(mesh);rtcCommitScene(sc);
    if(rtcGetDeviceError(device)!=RTC_ERROR_NONE)throw runtime_error("Embree commit failed");
    vector<Face> faces(nf);
    vector<vector<int>> near(nf);
    vector<Lamp> lamps(nl);vector<Task> jobs;
    for(int i=0;i<nl;i++){
        const float* a=lights.data(i,0);
        lamps[i]={v(a),v(a+4),v(a+8),v(a+12),a[3],a[7],a[11]*a[15],bool(a[16]>.5)};
    }
    for(int i=0;i<nf;i++){
        auto a=rows.data(i,0);
        V u=v(a+8),w=v(a+11),n=v(a+14);
        int width=int(a[3]),height=int(a[4]);
        Face f={width,height,int(a[17]),v(a+5),u,w,n,unit(u),unit(w),width/dot(u,u),height/dot(w,w)};
        if(f.idx<0||f.idx+f.w*f.h>total)throw runtime_error("indices");
        faces[i]=f;
        int lines=max(1,416/width);
        for(int k=0;k<height;k+=lines)jobs.push_back({i,k,min(height,k+lines)});
        float r=.5f*sqrtf(dot(f.u,f.u)+dot(f.v,f.v));
        for(int j=0;j<nl;j++){
            auto& l=lamps[j];V d=l.p-f.center;
            if(dot(n,d)<-.016f||dot(l.n,d)>r+.01f)continue;
            float lim=min(130.f,max(7.f,sqrtf(l.power*3.55f)))+r;
            if(dot(d,d)>lim*lim)continue;
            near[i].push_back(j);
        }
    }
    double start=omp_get_wtime();
    auto log=[&](const char*name,long k){printf("%.2fs %s %ld\n",omp_get_wtime()-start,name,k);fflush(stdout);};
    vector<uint32_t> factors(size_t(total)*rays);
    vector<Quad> incident(total),prev(total),next(total);
    V sun[2]={sunRay(-33,43),sunRay(-21,19)};
    log("tracing",total);
    vector<V> samples(rays);
    for(int j=0;j<rays;j++){
        float z=(j+.5f)/rays,r=sqrtf(z),a=j*2.39996323f;
        samples[j]={r*cosf(a),r*sinf(a),sqrtf(1-z)};
    }
    size_t reached=0,shadowRays=0;
    #pragma omp parallel for num_threads(threads) schedule(dynamic,2) reduction(+:reached,shadowRays)
    for(int it=0;it<int(jobs.size());it++){
        auto job=jobs[it];int k=job.k;
        const Face& f=faces[k];V n=f.normal;
        for(int y=job.y0;y<job.y1;y++)for(int x=0;x<f.w;x++){
            const int id=f.idx+x+f.w*y;
            V p=f.center+f.u*((x+.5f)/f.w-.5f)+f.v*((y+.5f)/f.h-.5f)+n*.0028f;
            float spin=rnd(id*7u+2)*2*pi,c=cosf(spin),s=sinf(spin);
            V dx=f.dx*c+f.dy*s,dy=f.dx*(-s)+f.dy*c;
            int taps=0;
            auto buf=&factors[size_t(rays)*id];Quad q={};
            for(V pt:samples){
                V d=dx*pt.x+dy*pt.y+n*pt.z;
                // Leave sufficient tail space for Embree builds with instance arrays.
                struct alignas(32) Slot{RTCRayHit rh;unsigned int spare[64];} slot;
                RTCRayHit& hit=slot.rh;hit.ray=ray(p,d);
                hit.hit.geomID=RTC_INVALID_GEOMETRY_ID;
                rtcIntersect1(sc,&hit);
                if(hit.hit.geomID==RTC_INVALID_GEOMETRY_ID){
                    if(d.z>0.f)q.sky+=(.683f+.51f*d.z)/rays;
                    continue;
                }
                unsigned int tri=hit.hit.primID;
                if((int)tri>=nt)continue;
                int face=int(attr[tri*2+1]);float albedo=attr[tri*2];
                V X=p+d*hit.ray.tfar;
                if(face<0){
                    // Small trims without a chart still occlude illumination.
                    // Approximate their diffuse return by a nearby sample field.
                    V H=unit({hit.hit.Ng_x,hit.hit.Ng_y,hit.hit.Ng_z});
                    if(dot(d,H)>0)H=H*(-1.f);
                    if(H.z>.2f&&d.z<0&&clear(sc,X+H*.0022f,{.1314f,.336f,.932f})){
                        q.sky+=H.z*.72f*albedo/rays;
                        if(clear(sc,X+H*.0022f,sun[0]))q.sun+=max(0.f,dot(H,sun[0]))*albedo/rays;
                    }
                    continue;
                }
                const Face& T=faces[face];
                if(dot(T.normal,d)>-.00001f)continue;
                V b=X-T.center;
                int tx=clamp(int(dot(b,T.u)*T.su+.5f*T.w),0,T.w-1),ty=clamp(int(dot(b,T.v)*T.sv+.5f*T.h),0,T.h-1);
                unsigned int index=T.idx+tx+ty*T.w;
                uint32_t w=uint32_t(255.f*albedo+.5f);
                buf[taps++]=(w<<24)|index;
            }
            reached+=taps;
            float direct=0;
            for(V d:sun){
                float cosN=dot(n,d);
                if(cosN<=0)continue;
                if(clear(sc,p,d))direct+=.5f*cosN;
            }
            for(int j:near[k]){
                const Lamp& l=lamps[j];
                V L=l.p-p;
                float ds=dot(L,L);
                float cn=dot(n,L);
                if(cn<-.1f||ds>l.power*3.9f+1.f||dot(L,l.n)>0.f)continue;
                int ns=ds>29.f+l.s2*3.f?max(1,lampSteps/4):lampSteps;
                float a=rnd((id+1u)*113u+j),b=rnd((id+2u)*207u+j);
                float power=0;
                for(int q=0;q<ns;q++){
                    float r=a+q*.754877666f,s=b+q*.569840291f;
                    V d=L+l.u*(r-floorf(r)-.5f)+l.w*(s-floorf(s)-.5f);
                    float r2=dot(d,d),dist=sqrtf(r2);
                    if(dist<.018f)continue;
                    d=d*(1.f/dist);
                    float cosL=-dot(d,l.n),cosS=dot(d,n);
                    if(cosS<=0.f||cosL<l.cosMax)continue;
                    float fall=lum((cosL-l.cosMax)/max(.001f,1.f-l.cosMax));
                    fall=lum(fall*5.f);fall=fall*fall*(3-2*fall);
                    float k=cosL*cosS*fall/(r2+.0021f+l.s2*.008f);
                    shadowRays++;
                    if(clear(sc,p,d,max(.001f,dist-.052f)))power+=k;
                }
                power*=l.power/(ns*pi*pi*max(.25f,1.f-l.cosMax*l.cosMax));
                if(l.lit)q.on+=power;else q.night+=power;
            }
            // Finite emitter area. Limit isolated contacts with panel casings
            // to control numerical variance in subsequent iterations.
            q.on=min(q.on,8.f);q.night=min(q.night,10.f);
            out[id]=q;prev[id]=incident[id]=q;prev[id].sun+=direct;
        }
    }
    log("form factors",reached);log("shadow rays",shadowRays);
    for(int n=0;n<repeats;n++){
        #pragma omp parallel for num_threads(threads) schedule(dynamic,256)
        for(int i=0;i<total;i++){
            const auto p=&factors[size_t(i)*rays];
            Quad add={};
            for(int j=0;j<rays;j++){
                unsigned m=p[j];if(!m)break;
                add=madd(add,float(m>>24),prev[m&0xffffffu]);
            }
            next[i]=madd({},1.f/(255.f*rays),add);
            out[i]=madd(out[i],1.f,next[i]);
        }
        prev.swap(next);log("bounces",n+1);
    }
    rtcReleaseScene(sc);rtcReleaseDevice(device);
    return result;
}
PYBIND11_MODULE(radiosity,m){m.def("bake",&bake);}
