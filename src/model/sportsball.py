"""Cupped panels and recessed seams for the movable sports balls.

Coordinates and unfolded texture coordinates are in metres. These are generic
school sports props. Surface finish, valve position and wear are approximations.
"""
from itertools import combinations
from math import acos, atan2, cos, hypot, pi, sin, sqrt
from geom import S, add, lerp, mat, mesh, proto, rod, vec

def dot(a,b): return sum(x*y for x,y in zip(a,b))
def mul(p,s): return tuple(x*s for x in p)
def unit(p): return mul(p,1/hypot(*p))
def cross(a,b):
    x,y,z=a;u,v,w=b
    return (y*w-z*v,z*u-x*w,x*v-y*u)
def tangent(n):
    u=unit(cross(n,(0,0,1) if abs(n[2])<.87 else (0,1,0)))
    return u,cross(n,u)

class Skin:
    def __init__(self):
        self.parts={}

    def polygon(self,key,*verts):
        # Winding and shared indexed vertices keep the normal continuous across
        # the main panel. Material boundaries break at the folded channel.
        xyz,uv,faces,lookup=self.parts.setdefault(key,([],[],[],{}))
        row=[]
        for p,t in verts:
            k=lookup.get((p,t))
            if k is None:
                k=len(xyz);xyz.append(p);uv.append(t);lookup[p,t]=k
            row.append(k)
        a,b,c=(xyz[k] for k in row[:3])
        if dot(cross(vec(a,b),vec(a,c)),a)<0:row.reverse()
        faces.append(row)

    def finish(self):
        for key,(xyz,uv,faces,_) in self.parts.items():
            mesh(key,xyz,faces,smooth=True,uv=uv)

def valve(n,r):
    def disk(key,a,b,size):
        rod(key,mul(n,r+a),mul(n,r+b),size,22,detail=2)
    disk('sp_valve',-.00072,.00017,.00392)
    disk('sp_seal',.00013,.00025,.00317)
    disk('sp_hole',.00023,.00031,.00102)

def axis(n):
    # Each seam is modelled as a cross-section instead of a painted stripe.
    side=[(-1,d) for d in [0,.0012,.00188,.00257,.00355,.0058]]
    return side+[(0,i/n) for i in range(1,n)]+[(1,d) for _,d in reversed(side)]
def offset(item,lo,hi,left,right):
    sign,v=item
    lo+=.0058*left if not sign else 0
    hi-=.0058*right if not sign else 0
    return lo+(hi-lo)*v if not sign else lo+left*v if sign<0 else hi-right*v

def basketball():
    r=.120
    skin=Skin()
    # Preserve the previous ball's two great circles and paired curved channels.
    # Each of the four sectors is parameterised across the three leather bands.
    for quadrant in range(4):
        lo=quadrant*pi*.5;hi=lo+pi*.5
        for band in (-1,0,1):
            col=('sp_hide','sp_hide_b','sp_hide_c')[(quadrant+band)%3]
            uu,vv=axis(17),axis(12 if band else 16)
            if band<0:vv=vv[5:]
            if band>0:vv=vv[:-5]
            centre=lo+pi*.25
            seam=.49+.29*cos(2*centre)
            tilt=band*(seam+pi*.5)*.5
            U=(-sin(centre),0,cos(centre))
            V=(-cos(centre)*sin(tilt),cos(tilt),-sin(centre)*sin(tilt))
            def sample(u,v):
                th=offset(u,lo,hi,1/r,1/r)
                for _ in range(5):
                    beta=.49+.29*cos(2*th)
                    slope=sqrt(1+(.58*sin(2*th)/cos(beta))**2)/r
                    cap=pi*.5-.035
                    phi=offset(v,(-cap,-beta,beta)[band+1],(-beta,beta,cap)[band+1],
                               slope if band>=0 else 1/r,slope if band<=0 else 1/r)
                    if band<0 and v == vv[0]:phi=-cap
                    if band>0 and v == vv[-1]:phi=cap
                    k=1/(r*max(.103,cos(phi)))
                    th=offset(u,lo,hi,k,k)
                du=u[1] if u[0] else 1
                dv=v[1] if v[0] else 1
                d=min(du,dv)
                if (band<0 and v == vv[0]) or (band>0 and v == vv[-1]):d=0
                f=max(0,min(1,(d-.00072)/.00302))
                R=r-.00155*(1-f*f*(3-2*f))
                normal=(cos(phi)*cos(th),sin(phi),cos(phi)*sin(th))
                return mul(normal,R),(dot(normal,U)*r,dot(normal,V)*r)
            grid=[[sample(i,j) for i in uu] for j in vv]
            for j,(lower,upper) in enumerate(zip(grid,grid[1:])):
                for i in range(len(uu)-1):
                    edge=(i<2 or i>=len(uu)-3 or (band>=0 and j<2) or (band<=0 and j>=len(vv)-3))
                    skin.polygon('sp_channel' if edge else col,lower[i],lower[i+1],upper[i+1],upper[i])
            if band:
                row=grid[0] if band<0 else grid[-1]
                pole=((0,band*(r-.00155),0),(0,0))
                for a,b in zip(row,row[1:]):skin.polygon('sp_channel',a,b,pole)
    skin.finish()
    valve(unit((.38,-.82,.42)),r)

def football():
    r=.1099
    skin=Skin()
    # One cut on each directed edge of the icosahedron. Both neighbouring
    # panels use the same spherical edge so all ninety seams meet exactly.
    k=(1+sqrt(5))/2
    corners=[unit(v) for a in (-1,1) for b in (-k,k)
             for v in [(0,a,b),(a,b,0),(b,0,a)]]
    nbr=[[j for j,q in enumerate(corners) if .44<dot(p,q)<.45] for p in corners]
    cut={(i,j):unit(add(mul(p,2),corners[j])) for i,p in enumerate(corners) for j in nbr[i]}
    faces=[]
    for i,n in enumerate(corners):
        u,v=tangent(n)
        loop=sorted([cut[i,j] for j in nbr[i]],key=lambda p:atan2(dot(p,v),dot(p,u)))
        faces.append(('sp_navy',loop))
    for i,j,k in combinations(range(12),3):
        if j in nbr[i] and k in nbr[i] and k in nbr[j]:
            key=('sp_chalk','sp_chalk_b','sp_chalk_c')[len(faces)%3]
            faces.append((key,[cut[i,j],cut[j,i],cut[j,k],cut[k,j],cut[k,i],cut[i,k]]))
    assert len(faces)==32
    for key,loop in faces:
        n=unit(tuple(sum(c) for c in zip(*loop)))
        U,V=tangent(n)
        sections=[[] for _ in range(9)]
        for a,b in zip(loop,loop[1:]+loop[:1]):
            # Arc length measured from a face centre to the edge. The last
            # rings turn down 1.1 mm into the gap between bonded panels.
            for s in range(5):
                p=unit(lerp(a,b,s/5))
                angle=acos(min(1,dot(p,n)))
                q=unit(vec(mul(n,cos(angle)),p))
                for row,(fraction,d,h) in zip(sections,[
                    (.19,0,.00009),(.39,0,.00008),(.59,0,.00006),(.77,0,.00004),
                    (1,.0048,0),(1,.0023,-.00006),(1,.00122,-.00030),(1,.00045,-.00086),(1,0,-.0011)]):
                    phi=angle*fraction-d/r
                    point=p if fraction==1 and not d else add(mul(n,cos(phi)),mul(q,sin(phi)))
                    row.append((mul(point,r+h),(r*phi*dot(q,U),r*phi*dot(q,V))))
        apex=(mul(n,r+.00010),(0,0))
        for i,row in enumerate(sections):
            for a,v in enumerate(row):
                j=(a+1)%len(row)
                if i==0:skin.polygon(key,apex,v,row[j])
                else:skin.polygon('sp_groove' if i==8 else key,sections[i-1][a],v,row[j],sections[i-1][j])
    skin.finish()
    valve(unit((0,-1,-(1+sqrt(5))/2)),r)

def attach():
    # Keep the lower-density prototype on the equipment shelves. Live balls
    # share one mesh per sport in both renderers.
    for key,color in [('sp_hide','C05C25'),('sp_hide_b','BD5722'),('sp_hide_c','C15C27')]:
        mat(key,color,.705,scale=.169)
    for key,color in [('sp_chalk','E6E3DB'),('sp_chalk_b','E3E1D9'),('sp_chalk_c','E6E5DE'),('sp_navy','243244')]:
        mat(key,color,.585,scale=.317)
    mat('sp_channel','24201D',.80)
    mat('sp_groove','595954',.73)
    mat('sp_valve','28211D',.66)
    mat('sp_seal','38322D',.64)
    mat('sp_hole','100F0E',.92)
    with proto('sp_basketball'):basketball()
    with proto('sp_football'):football()
    for a in S['actions']:
        if a['kind'] in ('basketball','football'):a['proto']='sp_'+a['kind']
