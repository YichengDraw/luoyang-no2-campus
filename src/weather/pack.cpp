// Convert simulated wind statistics to a small, regular grid. All ratios refer to U10.
// Usage: g++ -O3 -std=c++17 pack.cpp -o pack && ./pack FIELD_DIRECTORY PREFIX [directions]
#include <algorithm>
#include <vector>
#include <string>
#include <cmath>
#include <cstdio>
#include <cstdint>
struct Box{int nx,ny,nz;float dx,x0,baseY;};
struct V{float x,y,z,v2;};
using std::min;using std::max;
constexpr int nx=144,ny=176,nz=9;
constexpr float spacing=2.4f,x0=-135.6f,baseY=-27.6f,H[nz]={.6f,1.8f,3.6f,6,9.6f,14.4f,20.4f,28.8f,45.6f};
static int8_t quant(float a,float factor=68.f){return int8_t(max(-127,min(127,int(lrintf(factor*a)))));}
int main(int argc,char** argv){
    if(argc<3)return 1;
    std::string base=argv[1];
    const int angles=argc>=4?atoi(argv[3]):8;
    const int bytes=nx*ny*nz*4;
    std::vector<int8_t> buf(bytes);
    std::string fn=argv[2];FILE *stream=fopen((fn+".tmp").c_str(),"wb");if(!stream)return 1;
    int32_t n[]={nx,ny,nz,angles};fwrite(n,sizeof(n),1,stream);float par[]={spacing,x0,baseY,68.f,192.f};
    fwrite(par,sizeof(par),1,stream);fwrite(H,sizeof(H),1,stream);
    int first=argc>=5?atoi(argv[4]):0;
    int last=argc>=5?first+1:angles;
    for(int a=first;a<last;a++){
        char id[20];snprintf(id,sizeof(id),"/q%g.bin",a*(360./angles));
        FILE *f=fopen((base+id).c_str(),"rb");if(!f){fprintf(stderr,"missing %s\n",id);return 2;}
        Box b;if(fread(&b,sizeof(b),1,f)!=1)return 3;
        std::vector<V> data(b.nx*b.ny*b.nz);
        if(fread(data.data(),sizeof(V),data.size(),f)!=data.size())return 4;fclose(f);
        auto index=[&](int i,int j,int k){return i+b.nx*(j+b.ny*k);};
        auto sample=[&](float x,float y,float z){
            int i=floorf((x-b.x0)/b.dx),j=floorf((y-b.baseY)/b.dx),k=floorf(z/b.dx);return data.at(index(i,j,k));};
        double error=0;int count=0,clips=0,nans=0;
        for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){
            float xx=x0+i*spacing,yy=baseY+j*spacing,zz=H[k];
            // Symmetric, conservative box filter. Includes solid-cell volume, softens wall jumps.
            float x=0,y=0,z=0,v=0;
            float zf=max(0.f,zz/b.dx-.5f);int k0=int(zf);zf-=k0;
            int ns=std::max(2,int(lrintf(spacing/b.dx)));
            for(int u=0;u<ns;u++)for(int t=0;t<ns;t++)for(int o=0;o<2;o++){
                float wt=(o==0?1-zf:zf)/(ns*ns);
                auto r=sample(xx+spacing*((u+.5f)/ns-.5f),yy+spacing*((t+.5f)/ns-.5f),(k0+o+.5f)*b.dx);
                x+=wt*r.x;y+=wt*r.y;z+=wt*r.z;v+=wt*sqrtf(max(0.f,r.v2-r.x*r.x-r.y*r.y-r.z*r.z));
            }
            if(!std::isfinite(x+y+z+v)){nans++;continue;}
            int l=4*(i+nx*(j+ny*k));
            buf[l+0]=quant(x);buf[l+1]=quant(y);buf[l+2]=quant(z);buf[l+3]=quant(v,192.f);
            float vals[]={x,y,z,v};
            for(int c=0;c<4;c++){
                float d=buf[l+c]/(c==3?192.f:68.f)-vals[c];
                error+=d*d;count++;
                clips+=abs(int(buf[l+c]))==127;
            }
        }
        printf("%4g° rmse %.5f saturation %d/%d bad %d |",a*360./angles,sqrt(error/count),clips,count,nans);
        for(auto c:std::vector<V>{{0,12.76,1.6},{0,12.76,.53},{84,183,1.6},{-17,59,1.6},{70,220,10},{86,244,23}}){
            auto r=sample(c.x,c.y,c.z);
            printf(" %.3f",sqrtf(r.x*r.x+r.y*r.y+r.z*r.z));
        }
        puts("");
        if(nans)return 5;
        // Store planar x differences for better lossless compression.
        for(int c=0;c<4;c++)for(int l=0;l<bytes;l+=4){
            uint8_t v=(int(buf[l+c])-(l%(4*nx)==0?0:int(buf[l+c-4])))&255;
            fputc(v,stream);
        }
    }
    if(fclose(stream))return 6;
    return rename((fn+".tmp").c_str(),fn.c_str());
}
