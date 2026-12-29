"""Scene 25 (and the town of 20): python birds.py <folder with 25.npy> [shot]
Noah's window with nobody in it is made from the dove GIF itself: she never stays in one place, so the brightest of her 19 flying drawings is mostly empty sky."""
import sys,numpy as np,cv2
from shut import film,put,cam,ease,region
D=sys.argv[1]; F=24
a=np.load(D+'/25.npy',mmap_mode='r'); H,W=a.shape[1:]
def run(name,T,fn):
    w=film(name)
    for i in range(int(round(T*F))): put(w,fn(i/F,i))
    w.stdin.close(); w.wait(); print(name,T)
def empty():
    m=np.percentile(np.array(a[0:19]),85,axis=0).astype('float32'); sky=a[27].astype('float32')                    # where she sits, the sky above her is clean; the rest is mirrored from the clean sky and sea at the right
    box=np.zeros((H,W),'float32'); box[505:1125,1312:1905]=1; mi=sky.copy(); xs=np.arange(1312,1905); k=(1905-xs)%600; k=np.where(k>300,600-k,k); mi[:,xs]=sky[:,1912+k]
    g=cv2.GaussianBlur(box,(0,0),9); g[:,:1312]=0; g[520:1100,1312:1345]=1; sky=sky*(1-g)+mi*g; o=np.zeros((H,W),'float32'); cv2.fillPoly(o,[np.array([(1314,246),(2249,70),(2249,1238),(1314,1128)])],1.); y=m*(1-o)+sky*o
    h=a[8].astype('float32'); keep=np.zeros((H,W),'uint8'); cv2.fillPoly(keep,[np.array([(1440,890),(1500,878),(1555,850),(1575,785),(1655,785),(1672,830),(1650,890),(1845,885),(1860,955),(1765,1035),(1685,1085),(1560,1080),(1440,1060)])],1)
    dark=((cv2.GaussianBlur(h,(0,0),1.)<140)&(keep>0)).astype('uint8'); dark=cv2.morphologyEx(dark,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15))); dark[930:1060,1436:1452]=1     # the cuff closes it on the left
    f=cv2.copyMakeBorder(dark,1,1,1,1,cv2.BORDER_CONSTANT,value=0); _,l=cv2.connectedComponents(1-f,connectivity=4); q=(l!=l[0,0]).astype('uint8')[1:-1,1:-1]; _,l,t,_=cv2.connectedComponentsWithStats(q); q=(l==1+int(np.argmax(t[1:,4]))).astype('uint8')
    arm=np.zeros((H,W),'uint8'); cv2.fillPoly(arm,[np.array([(1290,945),(1330,936),(1405,915),(1440,905),(1475,960),(1485,1060),(1478,1130),(1440,1190),(1290,1190)])],1); arm=((arm>0)&(m<205)|(cv2.erode(arm,np.ones((41,41)))>0)).astype('uint8'); arm=cv2.morphologyEx(arm,cv2.MORPH_CLOSE,np.ones((9,9)))
    A=cv2.GaussianBlur(q.astype('float32'),(0,0),.8); y=y*(1-A)+h*A; B=cv2.GaussianBlur((arm*(1-q)).astype('float32'),(0,0),.8); return y*(1-B)+m*B,(q|arm)>0
P,HAND=empty()
OPEN=np.zeros((H,W),'float32'); cv2.fillPoly(OPEN,[np.array([(1312,238),(2246,62),(2246,1244),(1312,1130)])],1.)
FRONT=HAND
ST=cv2.GaussianBlur((OPEN*(1-FRONT.astype('float32'))),(0,0),1.)         # 1 where the sky and the sea are
CYC=(2,3,4,5,6,7,6,5,4,3); BEAK={2:(178,195),3:(172,195),4:(168,187),5:(165,180),6:(160,168),7:(156,168)}
BX=(1200,240,2240,960)
def lift(k,leaf):
    x0,yy,x1,y1=BX; p=a[k][yy:y1,x0:x1].copy(); h=cv2.dilate(HAND[yy:y1,x0:x1].astype('uint8'),np.ones((13,13))); ink=(cv2.GaussianBlur(p,(0,0),1.)<175).astype('uint8'); ink[h>0]=0; ink[:,:130]=0
    ink=cv2.morphologyEx(ink,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))); f=cv2.copyMakeBorder(ink,1,1,1,1,cv2.BORDER_CONSTANT,value=0); _,l=cv2.connectedComponents(1-f,connectivity=4); m=(l!=l[0,0]).astype('uint8')[1:-1,1:-1]
    m=cv2.erode(m,np.ones((3,3)))
    if not leaf: bx,by=[int(v*2.1667) for v in BEAK[k]]; m[by-115:by+22,:bx-2]=0
    _,l,s,_=cv2.connectedComponentsWithStats(m); m=(l==1+int(np.argmax(s[1:,4]))).astype('float32'); return p.astype('float32'),cv2.GaussianBlur(m,(0,0),1.)
DOVE={(k,f):lift(k,f) for k in set(CYC) for f in (0,1)}
def bird(y,i,x,h,z,clip=None,right=True,leaf=0,raven=False,fps=11,tilt=0,lit=1.):       # z = her width against the drawing's; x,h = her middle
    p,m=DOVE[CYC[int(i/F*fps)%len(CYC)],leaf]; p=p*lit
    if raven: p=np.where(p>150,46+(p-150)*.25,14.).astype('float32')
    s=-1 if right else 1; c,q=np.cos(np.radians(tilt)),np.sin(np.radians(tilt)); L=np.float32([[z*s*c,-z*q,0],[z*s*q,z*c,0]]); L[:,2]=(x-L[0]@np.float32([590,430,0]),h-L[1]@np.float32([590,430,0]))
    n=max(1.,.45/z); u=cv2.GaussianBlur(m,(0,0),n) if z<.4 else m; v=cv2.GaussianBlur(p,(0,0),n) if z<.4 else p
    A=cv2.warpAffine(u,L,(y.shape[1],y.shape[0]),flags=cv2.INTER_LINEAR); V=cv2.warpAffine(v,L,(y.shape[1],y.shape[0]),flags=cv2.INTER_LINEAR); A=A if clip is None else A*clip
    return y*(1-A)+V*A
def noah(k):                                      # his living face and his empty hand
    y=P.copy(); y[:,:1285]=a[k][:,:1285]; return y
def bounce(n,k): k%=2*n-2; return k if k<n else 2*n-2-k
def shutter():
    r=np.random.default_rng(4); t=np.zeros((H,W),'float32'); n=6
    for k in range(n): p,q=62+k*197,62+(k+1)*197; t[p:q]=66+r.normal(0,4); g=cv2.GaussianBlur(r.normal(0,1,(q-p,W)).astype('float32'),(0,0),50,sigmaY=1.3); t[p:q]+=g/g.std()*4; t[p:p+5]=14
    for x in (1400,2080): t[:,x:x+70]=t[:,x:x+70]*.7+26; t[:,x:x+5]=15; t[:,x+65:x+70]=15
    return t
def s25a():
    B=shutter(); X,Y=np.meshgrid(np.arange(W),np.arange(H)); top=238-(X-1312)*.188
    def f(t,i):
        y=noah(bounce(19,int(t*7))); o=ease((t-.9)/1.3); edge=(1185-1150*o)+(top-160)*(1 if o>0 else 1)*0+(-.188*(X-1780))*o+.12*(X-1780)*(1-o)
        if t>2.75: u=(t-2.75)/2.; y=bird(y,i,1790+250*u,760-420*ease(u),.62*(1-u*.86)+.02,ST,raven=True,tilt=-12) if u<1 else y
        if t>4.2: u=(t-4.2)/2.6; y=bird(y,i,1770+230*u,770-330*ease(u),.62*(1-u*.8),ST,tilt=-10)
        c=(ST*(Y<edge)).astype('float32'); y=y*(1-c)+np.roll(B,int(-1150*o),0)*c if o<1 else y
        l=.36+.64*o; y=y*np.where(c>.5,.62,l) if o<1 else y
        if 0<o<1: s=np.exp(-np.abs(Y-edge)/9.)*ST*(Y>edge); y=y+s*60
        e=ease((t-2.2)/3.6); return cam(y,1280+260*e,720-70*e,2540-640*e)
    run('25a-the-window',6.4,f)
def s25b():
    b=cv2.imread('sheets/art/33.jpg',0).astype('float32')
    def f(t,i):
        u=t/4.6; y=b.copy()                                  # out over the water: nothing under her but her own reflection
        x=560+900*u; h=430-60*np.sin(u*2.6)-40*u; z=.36-.17*u; v=np.zeros_like(y)+0; r=bird(np.full_like(y,-1),i,x,1.0*(1040-.36*h),z*.8); r=cv2.flip(r,0) if False else r
        g=(cv2.GaussianBlur((r>=0).astype('float32'),(0,0),7,sigmaY=3)); y=y*(1-.22*g)+240*.22*g
        y=bird(y,i,x,h,z,tilt=-4); return cam(y,1000+110*ease(u),560-20*u,1840-220*ease(u))
    run('25b-over-the-water',4.6,f)
def rest(k):                                      # she sits on his hand; no leaf yet
    y=a[k].astype('float32').copy(); m=np.zeros((H,W),'float32'); cv2.fillPoly(m,[np.array([(1270,520),(1400,520),(1445,600),(1433,650),(1470,672),(1490,745),(1452,745),(1425,680),(1290,680)])],1.); m=cv2.GaussianBlur(m,(0,0),1.5); return y*(1-m)+P*m
def s25out(n):                                    # Chris's raven and dove (gif/25-raven.gif, gif/25-dove-out.gif), ten drawings a second
    v=np.load(f'{D}/25-{n}.npy',mmap_mode='r'); pic=lambda t: v[min(len(v)-1,int(t*10))].astype('float32')
    if n=='raven': run('25e-the-raven',2.7,lambda t,i: cam(pic(t+.25),1520,700,2020+60*ease(t/2.7)))
    else: run('25f-the-dove',2.9,lambda t,i: cam(pic(t+.1),1280+90*ease(t/2.9),720-30*ease(t/2.9),2540-300*ease(t/2.9)))
def s25c():
    v=np.load(D+'/25-dove-out.npy',mmap_mode='r')
    def f(t,i):
        if t<3.35: y=rest(27); q=.0035*np.sin(t*4.2); M=np.float32([[1,0,0],[0,1+q,-930*q]]); z=cv2.warpAffine(y,M,(W,H),borderMode=cv2.BORDER_REPLICATE); g=np.zeros((H,W),'float32'); g[500:930,1345:1900]=1; g=cv2.GaussianBlur(g,(0,0),14); y=y*(1-g)+z*g; y[:,:1285]=a[bounce(19,int(t*7))][:,:1285]
        else: return cam(v[int((t-3.35)*10)+4].astype('float32'),1500,700,2160-60*ease((t-3.35)/1.5))      # Chris's dove: mine still had a trace of the leaf in her beak
        d=.72+.28*(.5+.5*np.cos(2*np.pi*min(t,3.)/1.5)); y=y*d; return cam(y,1560,700,2000-160*ease(t/4.8))
    run('25c-again',4.9,f)
def s25d():
    X,Y=np.meshgrid(np.arange(W),np.arange(H))
    def f(t,i):
        y=noah(bounce(19,int(t*6))); u=t/5.7; sx=1250+1080*min(1,u/.74); sy=660-430*np.sin(np.pi*min(1,.06+u/.74*.88)); L=.60+.40*np.sin(np.pi*min(1,.12+u/.74*.80)); r=np.hypot(X-sx,Y-sy)     # morning, noon, evening
        y=y*(ST*L+(1-ST)*(.42+.58*L)); s=ST*(Y<744)*(np.clip((64-r)/3,0,1)+.55*np.exp(-np.maximum(0,r-60)/70)); y=y+(255-y)*np.clip(s,0,1)
        if t>3.8: v=(t-3.8)/2.; y=bird(y,i,1960-150*v,430+60*v+10*np.sin(t*5),.035+.13*v*v,ST,right=False,leaf=1,lit=.95)
        e=ease((t-3.)/2.7); return cam(y,1500+190*e,700-120*e,2060-760*e)
    run('25d-waiting',5.9,f)
def town():
    b=cv2.imread('sheets/art/20.jpg',0); w=(cv2.GaussianBlur(b,(0,0),1.)>205).astype('uint8'); n,l,s,c=cv2.connectedComponentsWithStats(w); L=[k for k in range(1,n) if 18<s[k,4]<900 and s[k,4]>.45*s[k,2]*s[k,3] and s[k,2]<1.6*s[k,3] and s[k,3]<3*s[k,2] and c[k][1]>480 and c[k][1]<860]; print('lit windows',len(L)); return b.astype('float32'),l,L,s,c
def rain(y,i,n,seed,k=.4):
    r=np.random.default_rng(seed*1000+i//2); m=np.zeros(y.shape[:2],'uint8')
    for _ in range(n): x=int(r.integers(-20,1300)); h=int(r.integers(-60,720)); q=int(r.integers(26,64)); cv2.line(m,(x,h),(x-q//7,h+q),255,1 if r.random()<.6 else 2,cv2.LINE_AA)
    g=m.astype('float32')/255*k; return y*(1-g)+215*g
def s20(which='ab'):
    b,l,L,s,c=town(); b=255*np.clip(b/255,0,1)**.86; Z=np.random.default_rng(5).permutation(len(L)); far=int(np.argmin([np.hypot(c[k][0]-1180,c[k][1]-790)/s[k,4]**.5 for k in L])); Z=[z for z in Z if z!=far]+[far]
    R=np.zeros(b.shape,'uint8')
    for j,k in enumerate(L): R[cv2.dilate((l==k).astype('uint8'),np.ones((7,7)))>0]=j+1
    q=cv2.GaussianBlur((R>0).astype('float32'),(0,0),1.4); near=np.zeros(b.shape,'uint8')
    for j in range(len(L)): near[cv2.dilate((R==j+1).astype('uint8'),np.ones((13,13)))>0]=j+1
    def pic(on,i):
        o=np.r_[0,on].astype('float32'); y=b*(1-q*(1-o[near]))+30*q*(1-o[near]); fl=o*(1+.12*np.sin(i*.8+np.arange(len(o))*7)); g=cv2.resize(cv2.GaussianBlur(cv2.resize(fl[R],(500,281),interpolation=cv2.INTER_AREA),(0,0),4.5),(b.shape[1],b.shape[0])); return y+g*150*(1-q)
    T=5.3; t0=np.zeros(len(L))
    for j,z in enumerate(Z): t0[z]=.9+2.3*(j/(len(L)-1))**.85 if j<len(L)-1 else 4.05                      # one by one; the last a while after the rest
    if 'a' in which: run('20a-one-by-one',T,lambda t,i:rain(cam(pic([1-ease((t-z)/.3) for z in t0],i),1090,680,1640-330*ease(t/T)),i,160,5))
    if 'b' in which:                                                                                     # and then only water
        w=cv2.imread('sheets/art/01.jpg',0).astype('float32'); w=255*(w/255)**1.25*.72; h,n=w.shape; X,Y=np.meshgrid(np.arange(n,dtype='float32'),np.arange(h,dtype='float32')); d=np.clip((Y-566)/500,0,1)
        def sea(t,i): return rain(cam(cv2.remap(w,X+d*13*np.sin(t*1.5+Y/85),Y+d*(15*np.sin(t*1.9+X/210+Y/140)+6*np.sin(t*2.7-X/120)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),1000,640,1500+260*ease(t/6.8)),i,210,6)
        run('20c-only-water',6.8,sea)
ALL=dict(s25a=s25a,s25raven=lambda:s25out('raven'),s25dove=lambda:s25out('dove-out'),s25b=s25b,s25c=s25c,s25d=s25d,s20a=lambda:s20('a'),s20b=lambda:s20('b'))
if __name__=='__main__':
    for n in sys.argv[2:] or ALL: ALL[n]()
