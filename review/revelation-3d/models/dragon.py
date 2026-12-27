# The great red dragon, shaped and skinned from the author's own picture (Revelation 12:3).
#   python dragon.py <picture.jpg>   ->  dragon.json (body), dragonw.json (one wing), dragon.jpg (skin).  Needs numpy pillow scikit-image scipy
import sys,os,json,base64,math
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
from skimage import measure
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
I=Image.open(sys.argv[1]).convert('RGB');K=I.size[0]/2000
crop=lambda b:I.crop([int(v*K) for v in b])
A=Image.new('RGB',(1024,1024),(90,20,18));S=1024
# ---- skin sheet: wing, head, neck, flank, plain colours
WB=(1150,55,1930,700);w=crop(WB);W,Hh=w.size;q=np.asarray(w).astype(int)
m=(q[...,0]>=q[...,2]+5);m=nd.binary_opening(nd.binary_fill_holes(nd.binary_closing(m,iterations=2)),iterations=1);lab,n=nd.label(m);m=lab==np.argmax(np.bincount(lab.ravel())[1:])+1
# the head and neck in front of the wing are covered with membrane from beside them
cv=Image.new('L',w.size,0);d=ImageDraw.Draw(cv);d.polygon([(x*W/490,y*Hh/405) for x,y in [(0,300),(45,240),(62,205),(90,195),(118,190),(150,195),(160,150),(182,150),(186,230),(172,322),(150,330),(118,300),(98,310),(66,405),(0,405)]],fill=255)
src=w.crop([int(.44*W),int(.30*Hh),int(.60*W),int(.56*Hh)]).resize((int(.42*W),int(.66*Hh)),Image.LANCZOS);pt=Image.new('RGB',w.size,(95,28,24));pt.paste(src,(0,int(.36*Hh)));w.paste(pt,(0,0),cv.filter(ImageFilter.GaussianBlur(7)))
yy,xx=np.mgrid[0:Hh,0:W];cva=np.asarray(cv)>0;low=(yy/Hh>.80-.0*xx)&(xx/W<.36);m=(m|cva)&~((xx/W<.36)&(yy/Hh>.84))&~((xx/W>.40)&(yy/Hh>.93))
wa=np.asarray(w).copy();edge=nd.distance_transform_edt(~m,return_indices=True)[1];wa=wa[edge[0],edge[1]]  # bleed colour past the edge
A.paste(Image.fromarray(wa).resize((640,528),Image.LANCZOS),(0,0));wm=np.asarray(Image.fromarray((m*255).astype('u1')).resize((640,528)))>127
head=crop((420,320,660,620));A.paste(head,(650,0));HW,HH=head.size
nk=crop((775,590,915,860));NW,NH=nk.size;a=np.asarray(nk);half=np.stack([a[r,np.clip(np.linspace(62-18*r/NH,(62-18*r/NH)+84,90).astype(int),0,NW-1)] for r in range(NH)]);back=half[:,::-1][:,:46];strip=np.concatenate([half,np.clip(back*.8,0,255).astype('u1')],1);A.paste(Image.fromarray(strip.astype('u1')).resize((180,420),Image.LANCZOS),(0,540))
sc=strip[:,56:104].astype('u1');fl=Image.fromarray(np.concatenate([sc,sc[:,::-1]],1)).resize((180,420),Image.LANCZOS);A.paste(fl,(190,540))
SW={'bone':(176,156,124),'spike':(74,60,54),'claw':(48,42,42),'gold':(214,166,62),'eye':(255,190,40),'mouth':(70,12,14)}
dr=ImageDraw.Draw(A)
for i,(k,c) in enumerate(SW.items()):
    for y in range(40):dr.line([(400+i*50,560+y),(440+i*50,560+y)],fill=tuple(int(v*(.62+.5*y/40)) if v*(.62+.5*y/40)<255 else 255 for v in c))
A=A.point(lambda v:min(255,int(v*1.16)));A.save(HERE+'dragon.jpg',quality=86)
uv=lambda x,y:np.stack([np.asarray(x,float)/S,1-np.asarray(y,float)/S],1)
P=[] # (verts,faces,uvs)
V=lambda *a:np.array(a,float);nrm=lambda v:v/max(np.linalg.norm(v),1e-9)
def curve(c,n):
    c=np.array(c,float);c=np.vstack([2*c[0]-c[1],c,2*c[-1]-c[-2]]);o=[]
    for i in range(n+1):
        t=i/n*(len(c)-3);k=min(int(t),len(c)-4);t-=k;p=c[k:k+4];o.append(.5*(2*p[1]+(p[2]-p[0])*t+(2*p[0]-5*p[1]+4*p[2]-p[3])*t*t+(3*p[1]-p[0]-3*p[2]+p[3])*t**3))
    return np.array(o)
def tube(c,rad,belly,n=20,seg=16,tex='neck',per=.95,sx=1):
    """skin wraps from the belly line round to the back; it runs up and down the strip so it never shows a seam"""
    p=curve(c,n);vs=[];us=[];fs=[];L=0;bk=[]
    for i in range(n+1):
        t=nrm(p[min(i+1,n)]-p[max(i-1,0)]);b=np.array(belly(i/n) if callable(belly) else belly,float);b=nrm(b-t*np.dot(b,t));s=np.cross(t,b);r=rad(i/n);L+=np.linalg.norm(p[i]-p[i-1]) if i else 0
        f=L/per/max(.45,min(r*1.7,1.25));f=abs((f%2)-1)
        for j in range(seg+1):
            g=j/seg*2*math.pi;vs.append(p[i]+(b*math.cos(g)+s*math.sin(g)*sx)*r);h=1-abs(j/seg*2-1)
            us.append((4+172*h,546+408*f) if tex=='neck' else (196+168*h,546+408*f) if tex=='flank' else (405+50*list(SW).index(tex)+30*h,562+36*(1-i/n)))
        bk.append((p[i]-b*r,-b,t,r))
        if i:
            for j in range(seg):a=(i-1)*(seg+1)+j;e=a+seg+1;fs+=[(a,e,a+1),(a+1,e,e+1)]
    us=np.array(us);P.append((np.array(vs),np.array(fs),uv(us[:,0],us[:,1])));return p,bk
def spike(b,d,l,r,k='spike',bend=None):
    d=nrm(np.array(d,float));bend=np.zeros(3) if bend is None else np.array(bend,float);b=np.array(b,float);tube([b,b+d*l*.5+bend*l*.12,b+d*l+bend*l*.45],lambda t:max(r*(1-t),.003),(0.3,.2,1),4,5,k)
def spikes(bk,step,l,f=0,to=1):
    n=len(bk)
    for i in range(int(f*n),int(to*n),step):p,o,t,r=bk[i];spike(p-o*.03,o+t*(-.55),l*(.55+r),.055+.06*r,'spike',-t)
def ball(c,r,rot=0):
    n,k=14,10;vs=[];us=[];fs=[]
    for i in range(k+1):
        for j in range(n+1):a=i/k*math.pi;b=j/n*2*math.pi;vs.append(np.array(c)+V(math.sin(a)*math.cos(b),math.cos(a),math.sin(a)*math.sin(b))*r);us.append((196+168*abs(j/n*2-1),546+408*i/k))
    for i in range(k):
        for j in range(n):a=i*(n+1)+j;e=a+n+1;fs+=[(a,a+1,e),(a+1,e+1,e)]
    us=np.array(us);P.append((np.array(vs),np.array(fs),uv(us[:,0],us[:,1])))
# ---- the head: the picture's side view, given thickness
poly=[(18,186),(20,172),(34,160),(52,160),(78,142),(104,130),(140,130),(172,136),(200,150),(212,176),(206,206),(188,236),(162,256),(138,268),(116,288),(98,298),(78,330),(66,304),(50,296),(47,268),(74,262),(98,240),(104,206),(74,204),(58,226),(50,206),(28,216)]
mouth=[(56,204),(112,196),(116,214),(104,244),(84,266),(54,276),(70,250)]
k=HW/277;im=Image.new('L',(HW,HH),0);ImageDraw.Draw(im).polygon([(x*k,y*k) for x,y in poly],fill=255);mo=Image.new('L',(HW,HH),0);ImageDraw.Draw(mo).polygon([(x*k,y*k) for x,y in mouth],fill=255)
ms=np.asarray(im)>0;D=nd.distance_transform_edt(ms)/k;R0=38.;th=np.sqrt(np.clip(1-(1-np.clip(D/R0,0,1))**2,0,1))*44;xg=np.arange(HW)/k;th*=np.interp(xg,[15,60,120,215],[.62,.72,1.08,1.0])[None,:];th*=1-.5*nd.gaussian_filter((np.asarray(mo)>0).astype(float),3);th=nd.gaussian_filter(th,1.6);th[~ms]=-6;st=7;g=np.pad(th[::st,::st],2,constant_values=-6)
z=np.arange(-60,61,10.);f=g[:,:,None]-np.abs(z)[None,None,:];hv,hf,_,_=measure.marching_cubes(f,0);px=(hv[:,1]-2)*st/k;py=(hv[:,0]-2)*st/k;pz=z[0]+hv[:,2]*10;s=.0060;HV=np.stack([pz*s,(205-py)*s,(178-px)*s],1);HU=uv(650+np.clip(px*k,1,HW-2),np.clip(py*k,1,HH-2))
def Ry(a):c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
vol=lambda v,f:np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()
if vol(HV,hf)<0:hf=hf[:,::-1]
def crown(c,R,r):
    n=16;vs=[];fs=[];us=[]
    for i in range(n+1):
        a=i/n*2*math.pi;h=[.62,.95][i%2]*r*1.25*(1.18 if i%4==1 else 1)
        for y,q,t in((0,1,0),(h,1.16,1)):vs.append(np.array(c)+R@V(math.cos(a)*r*q,y,math.sin(a)*r*q));us.append((570,564+34*t))
    for i in range(n):a=i*2;fs+=[(a,a+1,a+2),(a+1,a+3,a+2),(a,a+2,a+1),(a+1,a+2,a+3)]
    us=np.array(us);P.append((np.array(vs),np.array(fs),uv(us[:,0],us[:,1])))
# ---- body, legs, tail
_,tb=tube([(0,2.2,1.72),(0,2.2,1.5),(0,2.1,.9),(0,1.95,.1),(0,1.95,-.8),(0,1.75,-1.7),(.25,1.2,-2.7),(1.0,.55,-3.6),(2.2,.24,-3.7),(3.2,.2,-2.9),(3.5,.17,-2.0)],lambda t:float(np.interp(t,[0,.05,.1,.18,.28,.4,.5,.63,.82,1],[.02,.5,.72,.9,.92,.84,.58,.34,.19,.02])),(0,-1,.05),52,22,'neck',1.0);spikes(tb,2,.42,.2,.97)
tube([(0,2.75,1.1),(0,2.25,1.42),(0,1.7,1.36),(0,1.35,.8),(0,1.25,0)],lambda t:float(np.interp(t,[0,.3,.6,1],[.45,.64,.62,.3])),lambda t:(0,-.9*t,1-t),18,18,'neck',1.0,1.15) # the breast
for sx in(-1,1):
    for hip,knee,ank,ft in(((.72,1.85,.75),(1.12,1.15,1.05),(1.0,.45,.72),(1.08,.1,1.0)),((.66,1.8,-1.05),(1.1,1.2,-.8),(1.0,.5,-1.5),(1.05,.1,-1.2))):
        M=lambda p:(p[0]*sx,p[1],p[2]);tube([M(hip),M(knee),M(ank),M(ft)],lambda t:float(np.interp(t,[0,.25,.45,.75,1],[.52,.44,.29,.2,.22])),(0,0,-1),14,14,'flank',.9);ball(M((hip[0]*.95,hip[1]+.02,hip[2])),(.44,.62,.6))
        for a in(-.5,0,.5):
            d=V(math.sin(a+.12*sx),0,math.cos(a+.12*sx));b=V(*M(ft));tube([b+V(0,.08,0),b+d*.28+V(0,.1,0),b+d*.46+V(0,.05,0)],lambda t:.12-.045*t,(0,-1,0),5,8,'flank',.5);spike(b+d*.42+V(0,.06,0),d+V(0,-.12,0),.24,.055,'claw',(0,-.6,0))
# ---- seven heads, ten horns, seven crowns, placed as in the picture
HD=[(-1.75,3.85,.95,-.85,1),(0,4.05,1.35,0,2),(1.85,3.95,.95,.85,1),(-2.85,2.7,1.45,-1.15,1),(-1.45,2.2,2.35,-.5,2),(1.2,2.95,2.2,.4,2),(2.8,2.45,1.6,1.1,1)];tips=[]
for x,y,zz,yaw,h in HD:
    R=Ry(yaw)@Rx(.10);o=V(x,y,zz);fwd=R@V(0,0,1);root=V(x*.17,2.2+(y-2.9)*.14,1.02);up=y>3.5
    c=[root,root+V(x*.28,.42+.2*(y-2.2),.42 if up else .3),o-fwd*(.62)+V(0,.12 if up else .42,-.05),o-fwd*.02+V(0,-.03,0)]
    if not up:c[1]=root+V(x*.3,.75 if y>2.6 else .62,.35)
    _,bk=tube(c,lambda t:float(np.interp(t,[0,.3,.75,1],[.47,.34,.255,.235])),lambda t,f=fwd:(f*t+V(0,-.35,1)*(1-t)+V(0,-1.1*t,0)),24,16,'neck',.8);spikes(bk,3,.26,.22,.95)
    P.append(((R@HV.T).T+o,hf,HU));at=lambda a,b,q=0:o+R@V(q,(205-b)*s,(178-a)*s)
    for sx in(-1,1):
        P_=at(94,163,sx*.215);spike(P_-R@V(sx*.03,0,0),R@V(sx,0,.3),.05,.035,'eye')
        for a,b,l in((196,168,.32),(204,196,.27),(190,226,.22)):spike(at(a,b,sx*.17),R@V(sx*.75,.25,-1),l,.05,'spike')
    for j in range(h):
        sx=0 if h==1 else(-1,1)[j];b=at(118 if h==2 else 84,146 if h==2 else 148,sx*.17)
        if h==2:tube([b,b+R@V(sx*.17,.2,-.1),b+R@V(sx*.27,.48,-.05),b+R@V(sx*.17,.74,.02),b+R@V(sx*.2,.95,.0)],lambda t:.085*(1-t)+.006,(0,0,1),12,8,'bone')
        else:tube([b,b+R@V(0,.3,.02),b+R@V(0,.62,.13),b+R@V(0,.92,.34)],lambda t:.095*(1-t)+.006,(0,0,1),12,8,'bone')
    c=at(134,136);crown(c,R,.17);tips.append([round(float(v),3) for v in c+V(0,.2,0)])
b64=lambda a:base64.b64encode(a.tobytes()).decode()
def save(n,P,extra={}):
    v=np.concatenate([p[0] for p in P]);off=np.cumsum([0]+[len(p[0]) for p in P]);f=np.concatenate([p[1]+o for p,o in zip(P,off)]);u=np.concatenate([p[2] for p in P]);assert len(v)<65535;k=float(np.abs(v).max())
    json.dump({'s':k/32000,'p':[b64(np.round(v/k*32000).astype('<i2'))],'i':b64(f.astype('<u2')),'c':b64(np.full((len(v),3),255,'u1')),'uv':b64(u.astype('<f4')),**extra},open(HERE+n+'.json','w'));print(n,len(v),'verts',len(f),'tris',os.path.getsize(HERE+n+'.json')//1024,'KB',v.min(0).round(2),v.max(0).round(2))
save('dragon',P,{'tips':tips})
# ---- one wing, cut from the picture and cupped; its root is at 0,0,0
nx,ny=54,44;vs=[];us=[];fs=[];ok=nd.binary_dilation(wm,iterations=2)
for i in range(ny+1):
    for j in range(nx+1):x=j/nx*639;y=i/ny*527;X=(x-30)/640*4.6;Y=(415-y)/528*3.8;vs.append((X,Y,-.9*(X/4.6)**2-.10*math.sin(X*2.6+Y)+.12*(Y/3)));us.append((x+.5,y+.5))
for i in range(ny):
    for j in range(nx):
        if ok[int(i/ny*527):int((i+1)/ny*527)+1,int(j/nx*639):int((j+1)/nx*639)+1].any():a=i*(nx+1)+j;e=a+nx+1;fs+=[(a,e,a+1),(a+1,e,e+1)]
us=np.array(us);save('dragonw',[(np.array(vs),np.array(fs),uv(us[:,0],us[:,1]))])
Image.fromarray((wm*255).astype('u1')).resize((320,264),Image.LANCZOS).save(HERE+'dragonw.png',optimize=True)
