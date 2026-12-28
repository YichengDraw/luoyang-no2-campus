"""Procedural branching trees, saplings, broadleaf hedges and ground cover.
Produces instanced geometry for the Cycles scene and the sprite baker."""
from math import sin,cos,pi,sqrt,acos
import math,random,numpy as np,pickle,time
from pathlib import Path
import itertools
TAU=2*pi
def unit(x):
    l=sqrt(x[0]**2+x[1]**2+x[2]**2)
    return (x[0]/l,x[1]/l,x[2]/l)
def pp(a,b,d):return (a[0]+b[0]*d,a[1]+b[1]*d,a[2]+b[2]*d)
def crossing(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def _sprays(pairs,rod,seed):
    """Short branchlets on the two gate trees. The close view shows light
    coming through the crown, alternating leaflets and some bare tips."""
    rng=random.Random(seed*33+271)
    u=rng.uniform
    leaf=[]
    for i,(p,q,d) in enumerate(pairs):
        # Place stalks on the actual woody segment. Alternate their angle
        # round it so the pairs don't line up across a whole branch.
        a=unit(crossing(d,(.23,.04,1.)))
        b=unit(crossing(d,a))
        ph=i*2.398+u(-.42,.42)
        for side,t in [(-1,u(.18,.49)),(1,u(.66,.97))]:
            o=tuple(m+(n-m)*t for m,n in zip(p,q))
            r=pp(tuple(x*cos(ph) for x in a),b,sin(ph))
            z=unit(pp(pp(d,r,side*u(.63,1.68)),(0,0,1),u(-.36,.47)))
            w=unit(crossing(z,(.196,.301,1.)))
            length=u(.116,.235)
            m=pp(o,z,.49*length)
            end=pp(m,unit(pp(z,(0.,0.,1.),u(-.32,.21))),.51*length)
            rod(o,m,.00225,.00139,4)
            rod(m,end,.00139,.00057,4)
            # Leave occasional exposed shoots, increasingly near the tips.
            if rng.random()<(.11+.065*(i%3)):continue
            size=u(.043,.067)
            for j,along in enumerate((.30,.55,.8)):
                start=pp(o,z,along*length) if along<.49 else pp(m,unit(tuple(e-h for h,e in zip(m,end))),(along-.49)*length)
                for sign in (-1,1):
                    if rng.random()<.071:continue
                    direction=unit(pp(pp(z,w,sign*u(1.09,2.33)),(0.,0.,1.),u(-.55,.56)))
                    leaf.append((start,direction,size*u(.82,1.22)))
            leaf.append((end,unit(pp(z,(0.,0.,1.),u(-.24,.41))),size*u(.78,1.17)))
    return leaf

def mesh(species,seed):
    fine=species=='locust'
    if fine:species='crown'
    rng=random.Random(seed);r=rng.random;u=rng.uniform
    R=np.random.default_rng(seed)
    verts=[];faces=[];mats=[];uvs=[];smooth=[]
    def v(x,y,z):verts.append((x,y,z));return len(verts)-1
    def rod(a,b,r1,r2,n=6,previous=None):
        d=unit(tuple(j-i for i,j in zip(a,b)))
        side=unit(crossing(d,(1.,.23,0.)))
        off=crossing(d,side)
        a0=len(verts)
        st=u(0,TAU)
        if fine and n in (12,7,6):
            # Continue the previous section's bark at the next fork. The
            # trunk and the larger boughs used to have a dark ring at each
            # hand-off between two separate open cylinders.
            trunk=n==12
            scale=.724 if trunk else .681
            if trunk:n=24
            if previous:
                last,side,st=previous
                off=unit(crossing(d,side))
                side=unit(crossing(off,d))
            def section(o,radius):
                first=len(verts)
                for j in range(n):
                    t=TAU*j/n+st
                    w=pp(tuple(i*cos(t) for i in side),off,sin(t))
                    # Small flutes run up the length of the bark.
                    k=1+.034*sin(5*t+o[2]*.84)+.026*cos(9*t+.39*o[2])
                    v(*pp(o,w,scale*radius*k))
                return first
            if not previous:last=section(a,r1)
            curr=section(b,r2)
            for j in range(n):
                k=(j+1)%n
                faces.append((last+j,last+k,curr+k,curr+j))
                mats.append(0);smooth.append(True)
            return (curr,side,st)
        for j in range(n):
            t=TAU*j/n+st
            vec=pp([i*cos(t) for i in side],off,sin(t))
            for p,rad in [(a,r1),(b,r2)]:v(*pp(p,vec,rad))
        for j in range(n):
            q=a0+j*2;w=a0+((j+1)%n)*2
            faces.append((q,w,w+1,q+1));mats.append(0);smooth.append(True)
    # Build a forked trunk and curved branches with a strongly varying silhouette.
    ends=[];shoots=[]
    def shoot(o,theta,phi,length,rad,depth,form=1):
        p=o;segs=4 if depth>0 else 3;previous=None
        for i in range(segs):
            theta+=u(-.225,.225)
            phi+=u(-.18,.13)+( .028 if i==0 else -.09 )*form
            d=(cos(theta)*sin(phi),sin(theta)*sin(phi),cos(phi))
            p2=pp(p,d,length*u(.86,1.17)/segs)
            r0=rad*(1-.69*i/segs)
            previous=rod(p,p2,r0,rad*(1-.69*(i+1)/segs),n=7 if depth>0 else 4,previous=previous)
            if depth>=1 and (i>0 or depth==1):
                for direction in range(1+int(i==segs-1)):
                    a=theta+(.66+i*.05+u(-.24,.40))*(-1 if (i+direction)%2 else 1)
                    ph=max(.21,phi+u(-.66,.64))
                    shoot(p2,a,ph,length*u(.34,.60),max(.0018,r0*.49),depth-1,form)
            elif depth==0:
                if fine:shoots.append((p,p2,d))
                for j in range(2 if species in ['crown','ash','oak','hedge','red','cloud'] else 1):
                    ends.append((p2,d,length,u(.4,1)))
            p=p2
    if species in ['sap','crown','ash','oak','column','cloud']:
        H=7.2
        start={'sap':.34,'crown':.27,'ash':.34,'oak':.30,'column':.19,'cloud':.10}[species]
        width={'sap':1.10,'crown':1.6,'ash':1.7,'oak':2.2,'column':.92,'cloud':2.34}[species]
        rad={'sap':.081,'crown':.132,'ash':.113,'oak':.154,'column':.089,'cloud':.143}[species]
        n={'sap':18,'column':25,'crown':23,'ash':24,'oak':29,'cloud':26}[species]
        a=(0.,0.,-.055)
        for j in range(7):
            th=j*TAU/7
            rod((0,0,.215),(.225*cos(th),.225*sin(th),-.037),.064,.032,n=6)
        t0=u(0,TAU);previous=None
        for i in range(n+1):
            f=i/n
            b=(a[0]+u(-.055,.055)*(.31+f),a[1]+u(-.065,.065)*(.38+f),(start+f*(.96-start))*H)
            previous=rod(a,b,(1-f*.86)*rad*1.055,(1-(f+1/n)*.86)*rad,12,previous=previous)
            a=b
            angle=t0+i*2.398+u(-.47,.47)
            phi=u(.83,1.34)-f*.52
            amp=max(.35,1-.35*f-.27*f**5)
            size=width*u(.63,1.21)*amp
            if i==n:phi=.20;size=.515
            shoot(a,angle,phi,size,max(.012,rad*.59*(1-f*.82)),2)
    elif species in ['hedge','red','boxwood']:
        for j in range(14):
            th=j*TAU/14
            shoot((.028*cos(th),.028*sin(th),0),th,u(.28,1.1),u(.40,.605),.013,1)
    if species in ['tuft','sedge','border','grassfield','flower','grassd']:
        field=species in ['grassfield','grassd']
        patches=4000 if field else 4
        ns=6 if field else 26
        nt=patches*ns
        pts=R.uniform(-1.5,1.5,(patches,3)) if field else R.uniform(-.067,.067,(patches,3));pts[:,2]=-.014
        pts=np.repeat(pts,ns,axis=0);pts[:,:2]+=R.normal(0,.013,(nt,2))
        az=R.random(nt)*TAU
        alt=R.uniform(.09,1.16,nt)
        length=R.uniform(.047,.133,nt) if field else R.uniform(.18,.49,nt)
        wide=R.uniform(.004,.014,nt) if field else R.uniform(.007,.018,nt)
        side=np.stack([np.sin(az),-np.cos(az),np.zeros(nt)],1)*wide[:,None]/2
        d=np.stack([np.cos(az)*np.sin(alt),np.sin(az)*np.sin(alt),np.cos(alt)],1)*length[:,None]
        q=pts+d*.61;q[:,2]+=.16*length
        tips=pts+d;tips[:,0]+=length*.09
        if not field:
            tips[:,2]-=.36*length*np.sin(alt)
        vtx=np.stack([pts-side,pts+side,q+side*.81,tips,q-side*.81],axis=1)
        m=1+R.integers(0,4,nt,dtype=np.int32)
        vs=vtx.reshape(-1,3);fs=(np.arange(nt,dtype='i')[:,None,None]*5+np.asarray([[[0,1,2,4],[4,2,3,3]]])).reshape(-1,4)
        vtx=vs;ma=m.repeat(2)
        # Degenerate edges avoided via triangular tip faces.
        off=np.tile([4,3],nt);co=fs[:,[0,1,2,3]].reshape(-1,8)[:,:7].ravel()
        return vs.astype('f'),off.astype('i'),co.astype('i'),ma,np.zeros(len(off),'?')
    if not ends:return
    if fine:ends=_sprays(shoots,rod,seed)
    vtx=np.asarray(verts,'f')
    # Terminal shoots and paired, gently folded blades. The light/dark palette
    # shifts towards yellow on young shoots and the sunlit rim of each tree.
    E=np.array([e[0] for e in ends]);dr=np.array([e[1] for e in ends]);l=np.array([e[2] for e in ends])
    count={'sap':4,'column':7,'crown':7,'ash':8,'cloud':9,'oak':9,'hedge':6,'boxwood':10,'red':6}[species]
    L0={'sap':.155,'column':.184,'crown':.177,'ash':.173,'cloud':.235,'oak':.169,'hedge':.086,'boxwood':.098,'red':.081}[species]
    if fine:
        o=E;d=dr;N=len(o)
    else:
        o=np.repeat(E,count,axis=0)
        dr=dr.repeat(count,axis=0)
        l=l.repeat(count);N=len(o)
        o-=dr*R.uniform(0,.35,(N,1))*l[:,None]
        o+=R.normal(0,L0*.18,(N,3))
        a=R.uniform(0,TAU,N)
        p=R.uniform(-.82,.84,N)
        d=np.stack([np.cos(a)*np.cos(p),np.sin(a)*np.cos(p),np.sin(p)],-1)
        d+=dr*.62
        d=d/np.linalg.norm(d,axis=1)[:,None]
    normal=R.normal(0,.68,(N,3));normal[:,2]+=.75
    cross=np.cross(normal,d)
    cross/=np.maximum(np.linalg.norm(cross,axis=1)[:,None],1.e-5)
    l=l[:,None] if fine else R.uniform(.63,1.41,(N,1))*L0
    w=l*(R.uniform(.15,.264,(N,1)) if fine else R.uniform(.151,.376,(N,1)))
    base=o+d*l*.004;tip=o+d*l
    tip[:,2]-=l[:,0]*R.uniform(.02,.37,N)
    h=o+d*l*.41
    h[:,2]+=l[:,0]*.068
    extra=h.copy();extra[:,2]+=w[:,0]*.369
    leafv=np.stack([base,h+cross*w,tip,h-cross*w,extra],1)
    if fine:
        # Gently arched blades with a central crease and rounded tip, visible from the entrance.
        leafv=[base]
        for f in [.215,.446,.709,.86]:
            q=o+d*l*f
            q[:,2]+=l[:,0]*.068*np.sin(np.pi*f)+f*f*(tip[:,2]-(o+d*l)[:,2])
            height=q.copy();height[:,2]+=w[:,0]*.193
            wd=cross*w*(np.sin(np.pi*f)**.583)
            leafv.extend([q+wd,height,q-wd])
        leafv=np.stack(leafv+[tip],axis=1)
        mid=np.arange(N,dtype='i')[:,None,None]*14+len(vtx)
        cells=[[0,3,2],[0,2,1]]
        for f in [1,4,7]:
            cells.extend([[f,f+1,f+4],[f,f+4,f+3],[f+1,f+2,f+5],[f+1,f+5,f+4]])
        cells.extend([[10,11,13],[11,12,13]])
        leaff=mid+np.array(cells)[None,:,:]
    else:
        mid=np.arange(N,dtype='i')[:,None,None]*5+len(vtx)
        leaff=mid+np.asarray([[[0,3,4],[3,2,4],[2,1,4],[1,0,4]]])
    lum=R.random(N)
    lum+=np.clip((o[:,2]/o[:,2].max()-.73)*.29,-.15,.18)
    mc=np.where(lum<.16,1,np.where(lum<.55,2,np.where(lum<.89,3,4))).astype('i')
    vtx=np.vstack([vtx,leafv.reshape(-1,3).astype('f')])
    nf=leaff.shape[1]
    off=np.r_[np.full(len(faces),4,'i'),np.full(nf*N,3,'i')]
    co=np.r_[np.asarray(faces,'i').ravel(),leaff.ravel().astype('i')]
    ma=np.r_[np.array(mats,'i'),mc.repeat(nf)]
    sm=np.r_[np.asarray(smooth,'?'),np.zeros(nf*N,'?')]
    return vtx,off,co,ma,sm
names=['sap','column','crown','ash','oak','cloud','hedge','red','boxwood','tuft','sedge','border','grassfield','grassd','locust']
if __name__=='__main__':
    import sys
    files=sys.argv[1:] or names
    dest=Path('maps/trees');dest.mkdir(exist_ok=True)
    for s in files:
        t=time.time()
        v,n,c,m,smo=mesh(s,99111+names.index('crown' if s=='locust' else s)*1253)
        print(s,round(time.time()-t,2),'v',len(v),'f',len(n),'extents',v.min(0).round(2),v.max(0).round(2))
        np.savez(dest/(s+'.npz'),v=v,n=n,c=c,m=m,s=smo)
