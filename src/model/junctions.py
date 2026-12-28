"""Kerbs and markings for the four roads around the campus.
Widths follow the road schedule. Turns, crossing locations and paint are inferred.
"""
from geom import mesh, part, lerp, dist, hypot, vec, atan2, cos, sin
from bisect import bisect_right
from collections import defaultdict


def _left(a):
    return -a[1],a[0]


def _cross(a,b):
    return a[0]*b[1]-a[1]*b[0]


def _between(A,B,d=0,e=0):
    """Intersection of two surveyed alignments offset to their respective kerbs."""
    for i,(a,b) in enumerate(A.lines(d)):
        u=vec(a,b)
        for j,(c,f) in enumerate(B.lines(e)):
            v=vec(c,f); det=_cross(u,v)
            if abs(det)<1.e-7:continue
            w=vec(a,c);s=_cross(w,v)/det;t=_cross(w,u)/det
            if 0<=s<=1 and 0<=t<=1:return A.at(i,s),B.at(j,t),lerp(a,b,s)
    raise ValueError((A.name,B.name,d,e))


def _keep(end,gaps):
    pos=0.
    for a,b in sorted(gaps):
        if a-pos>.001:yield pos,a
        pos=max(pos,b)
    if end-pos>.001:yield pos,end


class Road:
    def __init__(self,name,line,width,lanes,walk):
        self.name=name;self.line=line;self.half=width*.5;self.count=lanes
        self.walk=walk;self.stations=[0.]
        normals=[]
        for a,b in zip(line,line[1:]):
            d=dist(a,b);self.stations.append(self.stations[-1]+d)
            normals.append(_left(((b[0]-a[0])/d,(b[1]-a[1])/d)))
        # A shared mitre at each change of bearing keeps lane edges continuous.
        self.joints=[normals[0]]
        for (x,y),(u,v) in zip(normals,normals[1:]):
            scale=1./(1.+x*u+y*v)
            self.joints.append(((x+u)*scale,(y+v)*scale))
        self.joints.append(normals[-1])
        self.step=width/lanes;self.marks=[];self.curb={-1:[],1:[]}
        self.paint=defaultdict(lambda:([],[]));self.exits={-1:[],1:[]}

    def lines(self,d):
        p=[(x+d*a,y+d*b) for (x,y),(a,b) in zip(self.line,self.joints)]
        return zip(p,p[1:])

    def at(self,i,t):
        return self.stations[i]+t*(self.stations[i+1]-self.stations[i])

    def point(self,s,d=0):
        i=max(0,min(len(self.line)-2,bisect_right(self.stations,s)-1))
        a,b=self.stations[i:i+2];t=(s-a)/(b-a)
        x,y=lerp(self.line[i],self.line[i+1],t)
        u,v=lerp(self.joints[i],self.joints[i+1],t)
        return x+d*u,y+d*v

    def face(self,m,z,*p):
        if _cross(vec(p[0],p[1]),vec(p[0],p[2]))<0:p=p[::-1]
        vs,fs=self.paint[m];a=len(vs)
        vs.extend((x,y,z) for x,y in p);fs.append(tuple(range(a,a+len(p))))

    def strip(self,m,z,s,t,d,e):
        knots=[s,*(q for q in self.stations if s<q<t),t]
        for i,j in zip(knots,knots[1:]):
            self.face(m,z,self.point(i,d),self.point(j,d),self.point(j,e),self.point(i,e))

    def edge(self,a,b,c):
        """Top of coping, front riser and pavement outside it."""
        for u,v in zip(zip(a,b,c),zip(a[1:],b[1:],c[1:])):
            self.face('edgekerb',.0175,u[0],v[0],v[1],u[1])
            self.face('campusWalk',-.0085,u[1],v[1],v[2],u[2])
            for k,z0,z1,m in [(0,-.026,.0175,'edgekerb'),(1,-.009,.0175,'edgekerb'),
                              (2,-.159,-.0085,'campusWalk')]:
                vs,fs=self.paint[m];o=len(vs)
                vs.extend([(*u[k],z0),(*v[k],z0),(*v[k],z1),(*u[k],z1)])
                fs.append((o,o+1,o+2,o+3))

    def entrance(self,side,along,a,b,near,z,m):
        # Stop the gate apron at the actual edge of the carriageway.
        def station(q):
            for i,(x,y) in enumerate(self.lines(side*self.half)):
                if x[along]<=q<=y[along]:
                    return self.at(i,(q-x[along])/(y[along]-x[along]))
        left,right=station(a),station(b)
        self.curb[side].append((left,right));self.exits[side].append((left,right))
        points=[left,*(s for s in self.stations if left<s<right),right]
        def end(p):return (p[0],near) if along==0 else (near,p[1])
        for u,v in zip(points,points[1:]):
            p=self.point(u,side*self.half);q=self.point(v,side*self.half)
            self.face(m,z,p,q,end(q),end(p))
        # Dashed edge at the kerb drop, clear of the zebra crossings.
        for j in range(int((right-left)/4.1)):
            s=left+.61+4.1*j
            self.strip('roadLine',-.0033,s,s+1.72,side*(self.half-.37),side*(self.half-.25))

    def crossing(self,sign,s):
        # Zebra bars run in the direction of traffic. Stop bars extend
        # across only the incoming lanes of this right-hand traffic road.
        n=round((2*self.half-.88)/.85);step=(2*self.half-.88)/n
        for j in range(n):
            y=(j+.5-.5*n)*step
            self.strip('roadLine',-.001,s-1.98,s+1.98,y-.221,y+.221)
        stop=s+sign*2.988
        self.strip('roadLine',-.002,stop-.188,stop+.188,sign*.216,sign*(self.half-.33))
        at=stop+sign*7.27
        for i in range(self.count//2):
            mid=sign*(i+.5)*self.step
            def arrow(*q):
                pts=[self.point(at-sign*x,mid-sign*y) for x,y in q]
                self.face('roadLine',.001,*pts)
            turn=1 if i==0 else -1 if i==self.count//2-1 else 0
            straight=turn==0 or self.count==4
            end=1.06 if straight else .398
            arrow((-2.83,-.145),(end,-.145),(end,.145),(-2.83,.145))
            if straight:arrow((end,-.553),(2.92,0),(end,.553))
            if turn:
                x=-.664 if straight else .108
                arrow((x,.145*turn),(x+.29,.145*turn),(x+.29,.613*turn),(x,.613*turn))
                arrow((x-.317,.613*turn),(x+.592,.613*turn),(x+.14,1.392*turn))
        return stop

    def draw(self):
        part('周边 · '+self.name)
        end=self.stations[-1]
        for side in (-1,1):
            for a,b in _keep(end,self.curb[side]):
                stations=[a,*(s for s in self.stations if a<s<b),b]
                self.edge(*[[self.point(t,side*(self.half+d)) for t in stations] for d in (-.031,.136,self.walk)])
            for a,b in _keep(end,self.marks+self.exits[side]):
                self.strip('roadLine',-.004,a,b,side*(self.half-.375),side*(self.half-.257))
        for a,b in _keep(end,self.marks):
            for side in (-1,1):
                self.strip('roadStripe',-.004,a,b,side*.085,side*.197)
                for j in range(1,self.count//2):
                    y=side*j*self.step
                    # Lane boundaries turn solid ahead of a stop bar.
                    head=26.4 if a>0 and side>0 else 0
                    tail=26.4 if b<end and side<0 else 0
                    for u,v in [(a,a+head),(b-tail,b)]:
                        if v>u:self.strip('roadLine',-.004,u,v,y-.069,y+.069)
                    x=a+head+2.86
                    while x+4.836<b-tail:
                        self.strip('roadLine',-.004,x,x+4.836,y-.069,y+.069)
                        x+=10.73
        for m,(vs,fs) in self.paint.items():mesh(m,vs,fs)


def _turns(A,B):
    ca,cb,_=_between(A,B)
    limits={A:{},B:{}}
    for i in (-1,1):
        for j in (-1,1):
            # Join the corner of the two offset kerbs by a tangent curve.
            # One corner can straddle a bend, notably south of the field.
            qa,qb,origin=_between(A,B,j*(A.half-.031),-i*(B.half-.031))
            a,b=qa+i*8.656,qb+j*8.656
            limits[A][i,j]=a;limits[B][j,-i]=b
            tracks=[]
            for wa,wb in [(-.031,-.031),(.136,.136),(A.walk,B.walk)]:
                u=j*(A.half+wa);v=-i*(B.half+wb)
                p=A.point(a,u);q=B.point(b,v);r=_between(A,B,u,v)[2]
                def fillet(t):return lerp(lerp(p,r,t),lerp(r,q,t),t)
                tracks.append([fillet(k/16) for k in range(17)])
            A.edge(*tracks)
            for p,q in zip(tracks[0],tracks[0][1:]):
                A.face('road2',-.00975,origin,p,q)
    for road,center in [(A,ca),(B,cb)]:
        cuts=limits[road]
        for side in (-1,1):
            road.curb[side].append((cuts[-1,side],cuts[1,side]))
        stop=[]
        for sign in (-1,1):
            run=max(sign*(cuts[sign,d]-center) for d in (-1,1))
            stop.append(road.crossing(sign,center+sign*(run+2.685)))
        road.marks.append(tuple(stop))


def draw(roads):
    widths={'丰北路':4.,'龙山大道':2.5,'东坡路':2.,'伊洛西路':3.55}
    a,b,c,d=[Road(*row,widths[row[0]]) for row in roads]
    _turns(a,c);_turns(a,d);_turns(b,c);_turns(b,d)
    a.entrance(1,0,-30.965,22.305,-10.7,-.0005,'asphalt')
    b.entrance(-1,0,-11.695,9.175,374.,-.007,'pave')
    c.entrance(-1,1,167.415,188.605,-133.5,-.01,'pave')
    for road in (a,b,c,d):road.draw()

