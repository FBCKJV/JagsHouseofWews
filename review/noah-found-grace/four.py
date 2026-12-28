"""Scenes 09, 14, 19 and 26 from Chris's Flow clips: python four.py <folder> [shot] .  Close-ups come from flow.py; everything else is drawn here.
09 Noah and his three sons · 14 preaching (only the first 46 frames: after that Flow brought rain, years too soon) · 19 the first drop, then the deep · 26 the door comes down and the light comes in."""
import sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from shut import film,put,cam,ease,cut
from flow import clip
D=sys.argv[1]; F=24; A='sheets/art/'
def bounce(n,k): k%=2*n-2; return k if k<n else 2*n-2-k
def run(name,T,fn):
    w=film(name)
    for i in range(int(round(T*F))): put(w,fn(i/F,i))
    w.stdin.close(); w.wait(); print(name,T)
def plain(v,t,t0,t1,T): return v[min(len(v)-1,int(round((t0+(t1-t0)*t/T)*F))//2*2)]
def tag(t):
    f=ImageFont.truetype('crimson-pro-700.ttf',34); w=int(f.getlength(t))+44; im=Image.new('LA',(w+8,58),(0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((3,3,w+4,54),9,fill=(236,255),outline=(30,255),width=3); d.text((w/2+4,28),t,font=f,fill=(24,255),anchor='mm'); return np.asarray(im).astype('float32')
def man(sheet,x0,x1,y0,y1,eyes):
    p=cv2.imread(A+sheet+'.jpg',0)[y0:y1,x0:x1]; k=(cv2.GaussianBlur(p,(0,0),.8)<120).astype('uint8'); k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((5,5))); k=cv2.copyMakeBorder(k,1,1,1,1,cv2.BORDER_CONSTANT,value=0)
    _,l=cv2.connectedComponents(1-k,connectivity=4); m=(l!=l[0,0]).astype('uint8')[1:-1,1:-1]; _,l,s,_=cv2.connectedComponentsWithStats(m); m=(l==1+int(np.argmax(s[1:,4]))).astype('float32'); p=p.astype('float32'); q=p.copy()
    for ex,ey in eyes: ex-=x0; ey-=y0; sk=float(np.median(p[ey+24:ey+30,ex-8:ex+8])); cv2.ellipse(q,(ex,ey),(13,20),0,0,360,sk,-1,cv2.LINE_AA); cv2.ellipse(q,(ex,ey+4),(12,7),0,10,170,35,3,cv2.LINE_AA)
    return p,q,m
def stand(y,p,m,cx,fy,z):
    ys,xs=np.nonzero(m); M=np.float32([[z,0,cx-z*(xs.min()+xs.max())/2],[0,z,fy-z*ys.max()]]); s=(y.shape[1],y.shape[0]); a=cv2.GaussianBlur(cv2.warpAffine(cv2.erode(m,np.ones((3,3))),M,s,flags=cv2.INTER_AREA),(0,0),.8)
    sh=np.zeros(y.shape,'uint8'); cv2.ellipse(sh,(int(cx),int(fy-6)),(int(z*165),int(z*26)),0,0,360,255,-1); y=y*(1-cv2.GaussianBlur(sh,(0,0),6).astype('float32')/255*.45); return y*(1-a)+cv2.warpAffine(p,M,s)*a
# ---- 09
def n09a(): a=np.load(D+'/09n.npy',mmap_mode='r'); run('09a-who-was-noah',4.3,lambda t,i:cam(a[bounce(len(a),int(t*8))],1120-60*ease(t/4.3),640,2060-420*ease(t/4.3)))
def sons():
    b=cv2.imread(A+'08.jpg',0).astype('float32'); b=np.clip((b-12)/(np.percentile(b,97)-12),0,1.15)**.75*150+78; b=cv2.GaussianBlur(b,(0,0),1.4); ME=[man('sons',120,560,80,1070,[(312,215),(363,215)]),man('sons',750,1250,110,1070,[(973,240),(1027,240)]),man('sons',1470,1860,140,1070,[(1641,271),(1694,271)])]
    X=[560,1010,1430]; Z=[.80,.80,.80]; N=['Shem','Ham','Japheth']; ON=[1.6,2.1,2.8]; T=4.1; TG=[tag(n) for n in N]; BL=[2.7,1.2,3.3]
    def f(t,i):
        y=b.copy()
        for k in range(3): p,q,m=ME[k]; y=stand(y,q if BL[k]<t<BL[k]+.16 else p,m,X[k],955,Z[k]*.92*(1+.0035*np.sin(t*2.4+k)))
        e=ease(t/T); wd=1600-60*e; o=cam(y,1000,620,wd); q=1280/wd; h=wd*9/16; y0=min(max(620-h/2,0),1125-h); x0=1000-wd/2
        for k in range(3):
            a=ease((t-ON[k])/.3); g=TG[k]; H,W=g.shape[:2]; cx=int((X[k]-x0)*q-W/2); cy=int((1003-y0)*q-H/2); r=o[cy:cy+H,cx:cx+W].astype('float32'); al=g[...,1]/255*a; o=o.astype('float32'); o[cy:cy+H,cx:cx+W]=r*(1-al)+g[...,0]*al
        return o
    run('09b-three-sons',T,f)
def n09c(): v=clip('09'); run('09c-walking',3.6,lambda t,i:plain(v,t,0,2.95,3.6))
def n09d(): a=np.load(D+'/09n.npy',mmap_mode='r'); run('09d-not-sinless',3.1,lambda t,i:cam(a[bounce(len(a),int(t*8)+3)],1080,560+20*t,1500-60*t))
def n09e(): a=np.load(D+'/09c.npy',mmap_mode='r'); run('09e-his-own-time',2.4,lambda t,i:cam(a[min(23,int(t*8))],1060+110*t,640,2050))
def n09f(): v=clip('09'); run('09f-a-believer',4.6,lambda t,i:cam(plain(v,t,0,2.95,4.6),640-330*ease(t/4.4),360-60*ease(t/4.4),1280-600*ease(t/4.4)))
# ---- 14
def n14a(): v=clip('14'); run('14a-he-preached',3.7,lambda t,i:plain(v,t,0,1.88,3.7))
def n14b(): a=np.load(D+'/14n.npy',mmap_mode='r'); run('14b-pleading',4.,lambda t,i:cam(a[bounce(len(a),int(t*9))],1060,600,2150-250*ease(t/4)))
def n14c(): v=clip('14'); run('14c-the-crowd',2.6,lambda t,i:cam(plain(v,t,.5,1.88,2.6),640,440,1080-60*t))
def n14d():
    y=cv2.imread(A+'14.jpg',0).astype('float32'); run('14d-still-open',5.,lambda t,i:cam(y,1085+130*ease(t/5),500,1000-300*ease(t/5)))
# ---- 19
def wet(y,L):                                 # water as this film draws it: a white bead with a thin dark edge
    a=np.zeros(y.shape,'uint8'); b=a.copy()
    for p,q,w in L:
        p,q=[tuple(int(round(v*16)) for v in z) for z in (p,q)]; cv2.line(a,p,q,255,w+3,cv2.LINE_AA,4); cv2.line(b,p,q,255,w,cv2.LINE_AA,4)
    a=cv2.GaussianBlur(a,(0,0),.7).astype('float32')/255*.6; b=cv2.GaussianBlur(b,(0,0),.5).astype('float32')/255; y=y*(1-a)+55*a; return y*(1-b)+250*b
def drop():
    y0=cv2.imread(A+'19.jpg',0).astype('float32'); y0=255*(y0/255)**1.1*.88; T=5.5; r=np.random.default_rng(2)
    FALL=[(1.35,1330,935,1.),(3.0,1560,1010,.9),(3.9,1250,1040,.8),(4.3,1690,930,.8),(4.65,1430,1060,.9),(4.9,1590,900,.7),(5.05,1340,1000,.8),(5.2,1700,1040,.8)]
    def f(t,i):
        y=y0.copy()
        for t0,x,g,s in FALL:
            u=t-t0
            if -.24<u<0: h=int(g-430*(-u/.24)); y=wet(y,[((x,h-int(44*s)),(x,h),4)])
            if u>=0:
                w=np.zeros(y.shape,'float32'); R=(1-np.exp(-u*6))*30*s; cv2.ellipse(w,(x,g),(int(R*1.35)+1,int(R*.55)+1),0,0,360,1.,-1,cv2.LINE_AA)
                for a in range(9): an=a*.7+x; cv2.ellipse(w,(int(x+np.cos(an)*R*1.65),int(g+np.sin(an)*R*.72)),(5,3),0,0,360,1.,-1,cv2.LINE_AA)
                w=cv2.GaussianBlur(w,(0,0),1.2); y=y*(1-w*.55)
                if u<.42:
                    L=[]
                    for j,a in enumerate((-1.1,-.62,-.12,.35,.8,1.2)): v=1-u/.42; k=(1.,.72,1.15,.8,1.05,.66)[j]; px=x+np.sin(a)*u*190*s*k; py=min(g,g-(np.cos(a*.8)*u*330*k-u*u*760)*s); q=5*v*k; L.append(((px,py),(px-np.sin(a)*q*.5,py+q),max(1,int(3.4*v*k+.8))))
                    y=wet(y,L)
        return cam(y,1450,905,760-30*t/T)
    run('19a-the-first-drop',T,f)
def rain(y,i,n,seed,k=.5):
    r=np.random.default_rng(seed*1000+i//2); m=np.zeros(y.shape[:2],'uint8')
    for _ in range(n): x=int(r.integers(-20,1300)); h=int(r.integers(-60,720)); L=int(r.integers(26,64)); cv2.line(m,(x,h),(x-L//7,h+L),255,1 if r.random()<.6 else 2,cv2.LINE_AA)
    a=m.astype('float32')/255*k; return y*(1-a)+235*a
def n19b(): v=clip('19'); run('19b-the-deep-broken-up',5.,lambda t,i:rain(cam(v[min(71,int(t*14.6))],640,360,1230),i,int(60*ease((t-1)/2)),1,.35))
def n19c():
    v=clip('19'); L=list(range(26,40,2))
    def f(t,i): k=int(t*12)%len(L); return rain(cam(v[L[k]].astype('float32')*.93,560+60*ease(t/3.8),250,900+80*ease(t/3.8)),i,190,2,.5)
    run('19c-windows-of-heaven',3.8,f)
def n19d():
    v=clip('19').astype('float32'); a,b,o=59,72,4; n=b-a-o                     # the last columns of water, going round, each end melted into the other
    C=[v[a+k] if k>=o else v[a+k]*(k+1)/(o+1)+v[b-o+k]*(1-(k+1)/(o+1)) for k in range(n)]
    def f(t,i): return rain(cam(C[int(t*13)%n],655+4*np.sin(i*2.3)*(1-t/6),350+3*np.cos(i*1.9),1130-230*ease(t/5.6)),i,150,3,.42)*(1-.9*ease((t-4.6)/.9))
    run('19d-like-a-fountain',5.6,f)
# ---- 26
def people(f):
    m=np.full(f.shape,cv2.GC_BGD,'uint8'); B=cv2.GaussianBlur(f,(0,0),2)
    for x,top,w in ((250,322,58),(355,356,42),(475,336,56),(588,364,42),(688,350,42),(790,361,44),(905,363,46),(1028,325,58)):       # where each one is allowed to be
        cv2.ellipse(m,(x,top+40),(36 if w<50 else 32,46),0,0,360,cv2.GC_PR_FGD,-1); cv2.fillPoly(m,[np.array([(x-w+8,top+92),(x-22,top+68),(x+22,top+68),(x+w-8,top+92),(x+w+22,535),(x+w+4,600),(x-w-4,600),(x-w-22,535)])],cv2.GC_PR_FGD)
    m[505:538,300:980]=cv2.GC_PR_FGD; m[(m==3)&(B>205)&(np.arange(720)[:,None]>440)]=cv2.GC_BGD
    for x,top in ((250,322),(355,356),(475,336),(588,364),(688,350),(790,361),(905,363),(1028,325)): cv2.ellipse(m,(x,top+40),(21,32),0,0,360,cv2.GC_FGD,-1); cv2.rectangle(m,(x-24,top+84),(x+24,600),cv2.GC_FGD,-1)
    m[545:]=np.where(m[545:]==0,0,m[545:]); cv2.grabCut(cv2.merge([f,f,f]),m,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK); g=((m==1)|(m==3)).astype('uint8'); g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((5,5))); return cv2.GaussianBlur(g.astype('float32'),(0,0),.9)
HOLE=np.float32([[314,130],[967,130],[966,585],[890,545],[410,545],[318,585]])
def boards(h):                                # the great door seen from inside, h tall
    r=np.random.default_rng(8); t=np.zeros((430,660),'float32'); n=9
    for k in range(n): a,b=k*660//n,(k+1)*660//n; t[:,a:b]=58+r.normal(0,4); g=cv2.GaussianBlur(r.normal(0,1,(430,b-a)).astype('float32'),(0,0),1,sigmaY=40); t[:,a:b]+=g/g.std()*3; t[:,a:a+2]=14
    for q in (70,330): t[q:q+34]=t[q:q+34]*.75+18; t[q:q+3]=16; t[q+31:q+34]=16
    return cv2.resize(t,(660,max(2,int(h))),interpolation=cv2.INTER_AREA)
def inside_door():
    v=clip('26'); hole=np.zeros((720,1280),'float32'); cv2.fillPoly(hole,[HOLE.astype('int32')],1.); hole=cv2.GaussianBlur(hole,(0,0),.8); P=[people(v[k]) for k in (0,2,4,6)]
    def pic(k,a):                             # a: 0 shut .. 1 down
        f=v[k*2].astype('float32'); m=hole*(1-P[k]); top=130+455*a; d=np.full(f.shape,20.,'float32'); h=int(585-top)
        if h>2: d[int(top):int(top)+h,311:971]=boards(h); d[int(top):int(top)+5,311:971]=20
        cover=np.zeros(f.shape,'float32'); cover[int(top):]=1; lit=np.where(cover>0,d,f)
        if a<.02: s=np.zeros(f.shape,'uint8'); cv2.line(s,(314,131),(967,131),255,3); cv2.line(s,(315,131),(315,560),255,2); cv2.line(s,(966,131),(966,560),255,2); s=s.astype('float32')/255; lit=lit*(1-s)+225*s; lit=lit+cv2.GaussianBlur(s,(0,0),9)*150
        room=f*(.40+.60*ease(a)) if True else f; y=room*(1-m)+lit*m
        if a>0: y=y+cv2.GaussianBlur(m*(1-cover)*1.,(0,0),42)*95*np.sin(np.pi*min(1,a))        # the first dazzle of it
        return y
    run('26a-waiting-inside',7.4,lambda t,i:cam(pic(bounce(4,int(t*2.2)),0),640,385+10*ease(t/7.4),1230-240*ease(t/7.4)))
    run('26b-the-door-comes-down',3.1,lambda t,i:cam(pic(bounce(4,int(t*2.2)),ease((t-.35)/2.5)),640,360,1240))
def n26c(): v=clip('26'); run('26c-go-forth',5.,lambda t,i:cam(plain(v,t,0,2.95,5.),640,360+16*ease(t/5),1240-330*ease(t/5)).astype('float32')*1.+255*ease((t-3.9)/1.1)*.9)
ALL=dict(n09a=n09a,sons=sons,n09c=n09c,n09d=n09d,n09e=n09e,n09f=n09f,n14a=n14a,n14b=n14b,n14c=n14c,n14d=n14d,drop=drop,n19b=n19b,n19c=n19c,n19d=n19d,inside_door=inside_door,n26c=n26c)
if __name__=='__main__':
    for n in sys.argv[2:] or ALL: ALL[n]()
