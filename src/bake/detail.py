"""Fine-scale measured samples and broken joint masks for the campus paving."""
from materials import *
def built():
    # Vary the binder colour over several stone sizes.
    a=norm(gray(source('clean_asphalt')))
    b=norm(gray(source('asphalt_02')))
    fleck=norm(noise(2048)*.62+noise(512)*.56+noise(1024)*.55)
    z=.72*a+.47*b+fleck*.53
    tone=a*.153+b*.068+fleck*.134
    stain=-np.maximum(0,noise(16)-.45)*.049+noise(8)*.039
    write('asphalt',1+tone+stain,normal(z*1.02),.48+np.clip(.049*z,-.11,.19)+noise(128)*.046,.793)
    # Axial walkway 600 x 300 mm, slightly rounded joints and cut edges.
    k=norm(gray(source('concrete_floor_02')))
    h=norm(gray(source('granite_tile')))
    y,x=np.indices((N,N),dtype=f);x/=N;y/=N;u=y*8;row=np.int32(u);v=x*4+.5*(row%2)
    tooth=dist=np.minimum((.5-np.abs((v%1)-.5))*N/4,(.5-np.abs((u%1)-.5))*N/8)
    grain=noise(1024)*.65+noise(2048)*.91
    c=norm(.61*k+.5*h+.50*grain)
    tone=rng.normal(0,1,size=(8,4)).astype(f)[row%8,np.int32(v)%4]
    seal=np.clip((tooth-.08+grain*.31-.13*c)/2.17,0,1)
    edge=np.clip(1.-tooth/5,0,1)
    worn=norm(noise(16)*.66+noise(64)*.26+noise(128)*.15+noise(8)*.55)*.027
    albedo=(1+tone*.065+c*.072+k*.044+grain*.033+worn)*(.43+.57*seal)
    level=(1-edge)*2.75+seal*.91+grain*.151+c*.091
    write('paving',albedo,normal(level),.45+tone*.065+c*.05+(1-seal)*.315+worn,.835)
    # The spherical granite bollards have a peppered surface in close-ups.
    stone=norm(noise(256)*.58+noise(512)*.84+noise(1024)*.59+noise(2048)*.33)
    white=np.maximum(stone-.51,0);black=np.maximum(-stone-.52,0)
    write('granite',1+white*.391-black*.509+grain*.091+worn,normal(stone*.079+grain*.041),.53+stone*.045,.793)
    # An independent low-frequency field for driveways, roofs and pavements.
    wear=norm(noise(8)*.98+noise(32)*.65+noise(128)*.42+noise(512)*.28+noise(2048)*.162)
    black=np.clip(-wear-.62,0,1.73)
    trail=np.clip(.51+wear*.139-black*.052+norm(scipy_lowpass(a))*0.04,.05,.955)
    Image.fromarray(np.uint8(trail*255)).save(out/'variety.jpg',quality=95)
def scipy_lowpass(a):return gaussian_filter(a,9,mode='wrap')
if __name__=='__main__':built()
