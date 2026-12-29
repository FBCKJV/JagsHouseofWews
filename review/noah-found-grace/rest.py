"""Everything that was left, 01 to 33, from Chris's pictures and GIFs: python rest.py <folder with the enlarged GIFs> [shot...]
All places are given in the pictures' own 2000 x 1125."""
import sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from shut import film,put,cam,ease
cv2.setNumThreads(1); D=sys.argv[1]; F=24; A='sheets/art/'; W,H=2000,1125
X,Y=np.meshgrid(np.arange(W,dtype='float32'),np.arange(H,dtype='float32'))
def art(n,p=A): y=cv2.imread(p+n+'.jpg',0); return (cv2.resize(y,(W,H),interpolation=cv2.INTER_AREA) if y.shape!=(H,W) else y).astype('float32')
def gif(n): return np.load(f'{D}/{n}.npy',mmap_mode='r')
def run(name,T,fn):
    w=film(name)
    for i in range(int(round(T*F))): put(w,fn(i/F,i))
    w.stdin.close(); w.wait(); print(name,T)
def bounce(n,k): k%=2*n-2; return k if k<n else 2*n-2-k
def spot(x,y,rx,ry,p=1.): return np.exp(-(((X-x)/rx)**2+((Y-y)/ry)**2)**p)
def gold(y,m,s=1.):                                          # soft gold, only for grace and for Christ
    m=np.clip(m*s,0,1)[...,None]; y=y[...,None]; return y*(1-m)+np.clip(y*np.array([1.10,.90,.50],'float32'),0,255)*m
def rain(y,i,n,seed,k=.5):
    if n<=0: return y
    r=np.random.default_rng(seed*1000+i//2); m=np.zeros(y.shape[:2],'uint8')
    for _ in range(n): x=int(r.integers(-20,1300)); h=int(r.integers(-60,720)); q=int(r.integers(26,64)); cv2.line(m,(x,h),(x-q//7,h+q),255,1 if r.random()<.6 else 2,cv2.LINE_AA)
    g=m.astype('float32')/255*k; g=g if y.ndim==2 else g[...,None]; return y*(1-g)+225*g
def snow(y,t,n=130):
    r=np.random.default_rng(9); m=np.zeros(y.shape[:2],'uint8')
    for _ in range(n): x,h,s,z=r.random(4); cv2.circle(m,(int((x*1300+22*np.sin(t*1.3+h*9))*16)%(1300*16),int(((h*760+t*(55+75*s))%760-20)*16)),int((2+3*z)*16),255,-1,cv2.LINE_AA,4)
    g=cv2.GaussianBlur(m,(0,0),1.2).astype('float32')/255*.9; return y*(1-g)+250*g
def warp(y,dx,dy): return cv2.remap(np.asarray(y,'float32'),(X+dx).astype('float32'),(Y+dy).astype('float32'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def sky(t,h0,v=9): u=np.clip((h0-Y)/h0,0,1); return u**.7*(v*8*np.sin(t/14)+4*np.sin(t*.5+X/300)),u*3*np.sin(t*.6+X/240)      # clouds
def water(t,h0=566,a=1.): d=np.clip((Y-h0)/500,0,1); return a*d*13*np.sin(t*1.5+Y/85),a*d*(15*np.sin(t*1.9+X/210+Y/140)+6*np.sin(t*2.7-X/120))
def sea(b,t,a=1.,v=6): p,q=sky(t,560,v); r,s=water(t,566,a); return warp(b,p+r,q+s)
def breathe(y,t,L):                                          # x,y,half width,half height,how far,how slow
    dy=np.zeros((H,W),'float32')
    for j,(x,h,w,k,a,s) in enumerate(L): dy+=a*spot(x,h,w,k,1.5)*np.sin(2*np.pi*t/s+j*1.7)
    return warp(y,0,dy)
STORM=lambda: 255*(art('01')/255)**1.25*.72
_ark=None
def ark():
    global _ark
    if _ark is None:
        p=cv2.imread(A+'ark-shut.jpg'); P=np.array([(172,499),(224,398),(297,398),(308,427),(381,422),(524,253),(1661,477),(1773,559),(1793,548),(1822,552),(1848,581),(1837,724),(1804,790),(1694,845),(1320,889),(396,911),(286,812),(198,614)]); m=np.zeros((H,W),'uint8'); cv2.fillPoly(m,[P],1)
        g=np.full((H,W),cv2.GC_BGD,'uint8'); g[cv2.dilate(m,np.ones((25,25)))>0]=cv2.GC_PR_BGD; g[m>0]=cv2.GC_PR_FGD; g[cv2.erode(m,np.ones((31,31)))>0]=cv2.GC_FGD; cv2.grabCut(p,g,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK)
        k=((g==1)|(g==3)).astype('uint8'); k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((9,9))); k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((5,5))); _,l,s,_=cv2.connectedComponentsWithStats(k); k=(l==1+int(np.argmax(s[1:,4]))).astype('float32'); _ark=(art('ark-shut'),cv2.GaussianBlur(k,(0,0),1.))
    return _ark
def afloat(y,t,cx,wl,z,light=.6,depth=800,roll=1.1,glow=0):  # the ark riding on y; wl = the waterline, depth = how much of the hull the water hides
    p,m=ark(); b=9*z*np.sin(t*1.25); a=np.radians(roll*np.sin(t*.9+.6)); c,s=z*np.cos(a),z*np.sin(a); M=np.float32([[c,-s,cx-c*1010+s*depth],[s,c,wl+b-s*1010-c*depth]]); n=max(.1,.42/z)
    P=cv2.warpAffine(cv2.GaussianBlur(p,(0,0),n) if z<.7 else p,M,(W,H)); K=cv2.warpAffine(cv2.GaussianBlur(m,(0,0),n) if z<.7 else m,M,(W,H)); line=wl+z*(16*np.sin(X/(95*z+20)+t*1.7)+9*np.sin(X/(41*z+12)-t*2.3)); up=np.clip((line-Y)/(3*z+1)+.5,0,1)
    sh=cv2.warpAffine(m,np.float32([[z,0,cx-z*1010],[0,-z*.5,wl+z*.5*depth]]),(W,H)); sh=cv2.GaussianBlur(sh,(0,0),14*z+1)*(1-up)*np.clip(1-(Y-wl)/(300*z),0,1); y=y*(1-.45*sh); K=K*up
    y=y*(1-K)+P*light*K; near=cv2.GaussianBlur((cv2.warpAffine(m,M,(W,H))>.5).astype('float32'),(0,0),7*z+1); f=np.exp(-((Y-line)/(6*z+1.2))**2)*near; return y*(1-f*.75)+215*f*.75
def tag(o,t,x,y,a,size=34):                                  # on the finished picture
    if a<=0: return o
    f=ImageFont.truetype('crimson-pro-700.ttf',size); w=int(f.getlength(t))+44; h=size+24; im=Image.new('LA',(w+8,h),(0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((3,3,w+4,h-4),9,fill=(236,255),outline=(30,255),width=3); d.text((w/2+4,h/2-1),t,font=f,fill=(24,255),anchor='mm'); g=np.asarray(im).astype('float32')
    x=int(np.clip(x-w/2,20,1250-w)); y=int(y-h/2); o=np.asarray(o).astype('float32'); r=o[y:y+h,x:x+w+8]; al=g[...,1]/255*min(1,a); o[y:y+h,x:x+w+8]=r*(1-al)+g[...,0]*al; return o
N={}
def shot(name,T): return lambda fn: N.__setitem__(name,(T,fn))
# ---- 01
@shot('01a-only-water',10.4)
def _():
    b=STORM()*.92; return lambda t,i: rain(cam(sea(b,t),1000,650,1880-240*ease(t/10.4)),i,230,1)
@shot('01b-one-ark',17.6)
def _():
    b=STORM(); return lambda t,i: rain(cam(afloat(sea(b,t),t,1120,612,.115+.0025*t,.62,roll=2),1040+60*ease(t/16),600,1840-900*ease(t/17)),i,int(230-60*t/17),2)*(1-.9*ease((t-14.6)/2.8))
# ---- 02
@shot('02a-heaven-and-earth',4.6)
def _():
    b=art('33'); return lambda t,i: cam(sea(b,t,.6),1000,560,1900-160*t/4.6)*(.05+.95*ease(t/2.6))
def eden():
    b=art('02')
    def f(t): d=np.clip((Y-560)/300,0,1)*spot(1450,820,430,330,2); y=warp(b,sky(t,300,1)[0]*.6+4*spot(230,230,330,260)*np.sin(t*1.1)+4*spot(1860,250,260,260)*np.sin(t*1.0+1)+d*4*np.sin(t*2+Y/18),0); return breathe(y,t,[(560,770,190,130,3.2,3.4),(860,860,110,90,2.4,2.6)])
    return f
@shot('02b-every-living-thing',7.6)
def _(): f=eden(); return lambda t,i: cam(f(t),1330-560*ease(t/7),430+230*ease(t/7),1150+60*ease(t/7))
@shot('02c-very-good',5.9)
def _(): f=eden(); return lambda t,i: cam(f(t+8),1180-180*ease(t/6),620-50*ease(t/6),1100+840*ease(t/6))
# ---- 03
@shot('03a-the-garden',5.6)
def _(): f=eden(); return lambda t,i: cam(f(t+20),420+180*t/5.6,300,950)
@shot('03b-one-commandment',5.4)
def _():
    b=art('03'); return lambda t,i: cam(warp(b,3*spot(200,200,300,260)*np.sin(t*1.2),2*spot(200,200,300,260)*np.sin(t*1.5)),270-10*ease(t/5.4),215-15*ease(t/5.4),500-70*ease(t/5.4))*1.25
@shot('03c-out',4.4)
def _(): v=gif('03'); return lambda t,i: cam(v[min(29,int(t*7))],1000+100*ease(t/4.4),562,1960-120*t/4.4,1.28)
@shot('03d-the-sword',7.8)
def _(): v=gif('03'); return lambda t,i: cam(v[8+bounce(22,int(t*9))],640,380+40*t/7.8,1000-190*ease(t/7.8),1.28)
@shot('03e-far-away',2.3)
def _(): v=gif('03'); return lambda t,i: cam(v[24+min(5,int(t*2.6))],1330,560,1330+120*t,1.28)
# ---- 04
def cain():
    b=art('04')
    def f(t): p,q=sky(t,740,7); s=np.exp(-((X-385)/70)**2)*np.clip((650-Y)/300,0,1)*(Y>120); k=1-spot(815,740,190,360,3); p=p*k; q=q*k; g=np.clip((Y-900)/200,0,1); y=warp(b,p*(1-s)+s*20*np.sin(Y/55+t*2.4)+g*5*np.sin(t*1.6+X/60),q*(1-s)); return y
    return f
@shot('04a-two-brothers',9.6)
def _(): f=cain(); return lambda t,i: cam(f(t),1000+40*ease(t/9),600,1900-330*ease(t/9))
@shot('04b-murder',9.1)
def _(): f=cain(); return lambda t,i: cam(f(t+9),850+560*ease((t-3.2)/4.6),700+140*ease((t-3.2)/4.6),960-60*ease((t-3.2)/4.6))
@shot('04c-the-ground',4.0)
def _(): f=cain(); return lambda t,i: cam(f(t+18),1430,900-180*ease(t/4),980+300*ease(t/4))*(1-.35*ease((t-2)/2))
# ---- 05
def men():
    b=art('08'); b=np.clip((b-12)/(np.percentile(b,97)-12),0,1.1)**.75*120+58; b=cv2.GaussianBlur(b,(0,0),2.2); t=b[:,60:900]; row=np.hstack([t,t[:,::-1]]*3)[:,:4900].copy()
    P=[]
    for n,k in (('05a',5),('05b',4)):
        y=art(n); g=(cv2.GaussianBlur(y,(0,0),1.)<226).astype('uint8'); g[985:]=0 if n=='05a' else g[985:]; g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((7,7))); c=cv2.copyMakeBorder(1-g,1,1,1,1,cv2.BORDER_CONSTANT,value=1); _,l=cv2.connectedComponents(c,connectivity=4); m=(l!=l[0,0]).astype('uint8')[1:-1,1:-1]; _,l,s,c=cv2.connectedComponentsWithStats(m)
        for j in sorted(1+np.argsort(-s[1:,4])[:k],key=lambda j:c[j][0]): x0,y0,w,h,_=s[j]; P.append((y[y0:y0+h,x0:x0+w],(l==j)[y0:y0+h,x0:x0+w].astype('float32')))
    y=art('noah'); g=(cv2.GaussianBlur(y,(0,0),1.)<226).astype('uint8'); g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((7,7))); _,l=cv2.connectedComponents(cv2.copyMakeBorder(1-g,1,1,1,1,cv2.BORDER_CONSTANT,value=1),connectivity=4); m=(l!=l[0,0]).astype('uint8')[1:-1,1:-1]; _,l,s,c=cv2.connectedComponentsWithStats(m); j=min(range(1,len(s)),key=lambda j:(s[j,4]<40000,s[j,0])); x0,y0,w,h,_=s[j]; P.append((y[y0:y0+h,x0:x0+w],(l==j)[y0:y0+h,x0:x0+w].astype('float32')))
    print('men',[p.shape for p,_ in P]); out=[]
    for j,(p,m) in enumerate(P):
        z=(720+(18 if j in (1,3) else 0))/p.shape[0]; q=(int(p.shape[1]*z),int(p.shape[0]*z)); p=cv2.resize(p,q,interpolation=cv2.INTER_AREA); m=cv2.GaussianBlur(cv2.resize(cv2.erode(m,np.ones((3,3))),q,interpolation=cv2.INTER_AREA),(0,0),.8); cx=280+j*480; x=cx-q[0]//2; h=985-q[1]
        s=np.zeros(row.shape,'uint8'); cv2.ellipse(s,(cx,978),(150,22),0,0,360,255,-1); row=row*(1-cv2.GaussianBlur(s,(0,0),6).astype('float32')/255*.45); out.append((x,h,p.astype('float32'),m,cx))
    return row.astype('float32'),out
def line(row,M,dark):
    y=row.copy()
    for j,(x,h,p,m,_) in enumerate(M): r=y[h:h+p.shape[0],x:x+p.shape[1]]; k=dark(j); r[:]=r*(1-m)+(p*(1-k)+9*k)*m
    return y
@shot('05a-ten-men',10.4)
def _(): R,M=men(); y=line(R,M,lambda j:0); return lambda t,i: cam(y,620+3700*ease(t/10.2),545,1130)
@shot('05b-adam-and-lamech',7.2)
def _():
    R,M=men(); y=line(R,M,lambda j:0)
    def f(t,i):                                              # Adam, then Lamech: one melts into the other
        u=ease((t-2.9)/1.); g=lambda q: np.asarray(q).astype('float32'); o=g(cam(y,M[0][4]+150-6*t,488,890-14*t))*(1-u)+g(cam(y,M[8][4]-150+6*(t-3),488,890-14*(t-3)))*u
        return tag(tag(o,'Adam',427,640,min(t/.4,1)*(1-ease((t-2.6)/.4)),40),'Lamech, Noah’s father',853,640,ease((t-4.1)/.4),40)
    return f
@shot('05c-one-by-one',7.2)
def _():
    R,M=men()
    def f(t,i): c=900+3420*ease(t/5.6); return cam(line(R*(1-.35*ease(t/5)),M,lambda j:ease((c-(M[j][4]-430))/330)*.97 if j<9 else 0),c,560-10*ease(t/5.6),1850-760*ease((t-2)/4))
    return f
# ---- 06
@shot('06a-the-street',3.8)
def _(): v=gif('06'); return lambda t,i: cam(v[bounce(30,int(t*10))],1000,562,1960-90*t,1.28)
@shot('06b-shadows',4.6)
def _(): v=gif('06'); return lambda t,i: cam(v[bounce(30,int(t*10)+4)],420,430,900-20*t,1.28)
@shot('06c-fire',6.2)
def _(): v=gif('06'); return lambda t,i: cam(v[bounce(30,int(t*10))],1480-60*ease(t/6),430+70*ease(t/6),900+420*ease(t/6),1.28)
# ---- 07
def earth():
    b=art('07'); b=np.clip(b*1.35,0,255)
    return lambda t: warp(b,5*np.clip((700-Y)/500,0,1)*np.sin(Y/22+t*1.7),0)
@shot('07a-the-dark-earth',6.4)
def _(): f=earth(); return lambda t,i: cam(f(t),1000,560,1940-150*t/6.4)
@shot('07b-from-above',11.8)
def _():
    f=earth(); s=spot(1000,-120,620,900,1.2)
    def g(t,i): k=.95*ease((t-.8)/4.5)*(1+.04*np.sin(t*1.3)); y=f(t+7); y=y*(1+1.5*s*k)+95*s*k*np.clip((520-Y)/520,.12,1); return cam(y,1000,540,1780-220*ease(t/11.8))
    return g
@shot('07c-whose-fault',6.6)
def _(): v=gif('06'); return lambda t,i: cam(v[bounce(30,int(t*8))],800+420*ease(t/6.4),560+170*ease(t/6.4),1500-420*ease(t/6.4),1.28)*(1-.25*ease(t/6))
@shot('07d-his-own-wickedness',6.4)
def _(): f=cain(); return lambda t,i: cam(f(t+3),850,680,1300-420*ease(t/6.4))
@shot('07e-our-own',6.6)
def _(): f=earth(); s=spot(1000,-120,620,900,1.2); return lambda t,i: cam(f(t+20)*(1+.9*s*(1-ease(t/4)))+60*s*(1-ease(t/4)),1000,560,1560+340*ease(t/6.2))*(1-.3*ease(t/6))
# ---- 08
def tent(t,k,seed=0):
    b=TENT; s=spot(1010,720,330,250,1.1); y=np.clip(b*(.30+.0*t)+b*2.6*s*k+36*spot(1010,770,190,120)*k,0,255); return gold(y,s*.9,k)
TENT=None
def loadtent():
    global TENT; TENT=art('08')
@shot('08a-a-small-light',3.4)
def _(): loadtent(); return lambda t,i: cam(tent(t,ease((t-.8)/1.8)*(1+.03*np.sin(t*7)))*ease((t-.7)/1.4)*1.,1000,640,1900-60*t)
@shot('08b-grace',9.8)
def _(): loadtent(); return lambda t,i: cam(tent(t,1+.05*np.sin(t*2.1)+.02*np.sin(t*7.3)),1000,650+60*ease(t/9),1700-820*ease(t/9.4))
# ---- 10, 11
def lid(y,E):
    y=y.copy()
    for x,h,rx,ry in E: sk=float(np.median(y[int(h+ry+3):int(h+ry+7),int(x-5):int(x+5)])); cv2.ellipse(y,(int(x*16),int(h*16)),(int(rx*16),int(ry*16)),0,0,360,sk,-1,cv2.LINE_AA,4); cv2.ellipse(y,(int(x*16),int(h*16)),(int(rx*15),int(ry*8)),0,15,165,25,3,cv2.LINE_AA,4)
    return y
E10=[(783.5,382,14.5,16),(830.5,376.5,13.5,14)]; E11=[(820,249,14.5,12),(859,250,9.5,12)]
shutat=lambda t,L:any(a<t<a+.17 for a in L)
def kneel(L):
    b=art('10'); c=lid(b,E10); return lambda t: breathe(c if shutat(t,L) else b,t,[(800,560,170,150,3.,3.6)])
@shot('10a-alone',6.3)
def _(): f=kneel((2.5,)); return lambda t,i: cam(f(t)*1.15,960,600,1900-280*ease(t/6))
@shot('10b-the-question',5.)
def _(): f=kneel((1.2,3.9)); return lambda t,i: cam(f(t+3)*1.2 if 0 else (lambda y:y*1.2)(f(t)),800,420,760-70*ease(t/5))
@shot('10c-by-grace',4.6)
def _():
    f=kneel((3.,)); s=spot(800,650,430,460,1.2)
    return lambda t,i: cam(gold(np.clip(f(t)*(1.1+.75*s*ease((t-.3)/2.4)),0,255),s*.5,ease((t-.3)/2.4)),880,600,1500-160*t/4.6)
@shot('10d-he-believed',11.)
def _():
    f=kneel((2.2,6.4)); s=spot(800,650,430,460,1.2); return lambda t,i: cam(gold(np.clip(f(t)*(1.1+.75*s),0,255),s*.5,1),820+130*ease(t/10),470+110*ease(t/10),820+980*ease(t/10.4))
def listen(L):
    b=art('11'); c=lid(b,E11); s=spot(790,480,420,760,1.3); beam=np.exp(-(((X-790)/(230+.28*Y))**2)**1.4)
    def f(t,k,g=0): y=breathe(c if shutat(t,L) else b,t,[(780,480,170,170,2.6,3.8)]); y=np.clip(y*(.55+.35*k+.42*beam*k)+30*beam*k*np.clip(1-Y/900,0,1),0,255); return gold(y,beam*.5,g) if g else y
    return f
@shot('11a-god-spoke',3.6)
def _(): f=listen(()); return lambda t,i: cam(f(t,ease((t-.5)/1.8)),900,540,1880-80*t)
@shot('11b-holding-still',8.6)
def _(): f=listen((1.6,5.2)); return lambda t,i: cam(f(t,1.),830,300+40*ease(t/8),900-170*ease(t/8.4))
@shot('11c-never-seen',7.)
def _(): f=listen((3.,)); return lambda t,i: cam(f(t+3,1.),1330-330*ease((t-3.2)/3.4),620,1250+600*ease((t-3.2)/3.4))
@shot('11d-covenant',5.2)
def _(): f=listen((2.4,)); return lambda t,i: cam(f(t,1.,ease((t-.4)/2.6)),900,560,1700-300*ease(t/5))
@shot('11e-same-breath',6.4)
def _(): b=STORM(); return lambda t,i: rain(cam(afloat(sea(b,t),t,1000,660,.42,.78),1000,560,1800-260*ease(t/6)),i,190,4)
@shot('11f-by-grace',7.2)
def _(): f=listen((1.8,5.)); return lambda t,i: cam(f(t,1.,1.),830,320+90*ease(t/7),800+420*ease(t/7))
# ---- 12
def plan():
    p,m=ark(); p=p.copy(); q=p.copy(); x0,x1,y0,y1=962,1150,580,826; s=205; g=np.zeros((H,W),'float32'); g[y0:y1,x0:x1]=1; g=cv2.GaussianBlur(g,(0,0),5); q[y0-20:y1+20,x0-20:x1+20]=p[y0-20+10:y1+20+10,x0-20+s:x1+20+s]; nod=p*(1-g)+q*g
    r=np.random.default_rng(3); paper=226+cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('float32'),(0,0),3)*14-28*(1-spot(1000,560,1150,760,2)); m=np.where(Y>905,0,m)
    ink=lambda y:np.clip((118-cv2.GaussianBlur(y,(0,0),.8))/45,0,1)*m
    return paper,m,p,nod,ink(p),ink(nod),g
@shot('12z-paper',.8)
def _(): P=plan()[0]; return lambda t,i: cam(P,1000,562,1900)
@shot('12a-the-drawing',19.)
def _():
    paper,m,p,nod,ip,i0,g=plan(); u=X+60*np.sin(Y/70)+34*np.sin(Y/23); man=cut_man()
    def f(t,i):
        fr=60+2000*ease((t-.7)/6.3); k=np.clip((fr-u)/40,0,1); y=paper*(1-i0*k)+30*i0*k; s=ease((t-7)/2.2)*m; y=y*(1-s)+(nod*.55+paper*.45*0+90)*s*1.0 if s.max()>0 else y; y=y*(1-i0*k*.0)
        def bar(a,b,v,y):
            if v<=0: return y
            a=np.array(a,float); b=np.array(b,float); e=a+(b-a)*v; n=np.array([-(b-a)[1],(b-a)[0]]); n=n/np.hypot(*n)*16; y=y.copy(); I=lambda z:tuple(int(c*16) for c in z)
            for c,d in ((a,e),(a-n,a+n),(e-n,e+n)): cv2.line(y,I(c),I(d),40.,5,cv2.LINE_AA,4)
            return y
        y=bar((330,985),(1800,905),ease((t-8.0)/1.2),y); y=bar((215,960),(120,560),0,y); y=bar((1915,585),(1895,850),ease((t-13.3)/.9),y); y=bar((120,520),(250,350),ease((t-11.0)/.9),y)
        if t>16.4: y=stand(y,man,240,1010,.155,ease((t-16.4)/.5))
        o=cam(y,1000,600,1960-40*t/19); q=1280/(1960-40*t/19); return tag(tag(tag(o,'450 feet long',690,640,ease((t-8.6)/.4),32),'75 feet wide',140,205,ease((t-11.5)/.4),32),'45 feet high',1120,560,ease((t-13.8)/.4),32)
    return f
@shot('12b-one-door',9.8)
def _():
    paper,m,p,nod,ip,i0,g=plan(); d=np.zeros((H,W),'float32'); d[592:818,970:1142]=1; d=cv2.GaussianBlur(d,(0,0),1.5); man=cut_man(); row=np.zeros((H,W),'float32'); cv2.fillPoly(row,[np.array([(700,395),(1770,555),(1770,590),(700,440)])],1.); row=cv2.GaussianBlur(row,(0,0),5)
    def f(t,i):
        base=nod*.55+90; y=paper*(1-m)+base*m; y=stand(y,man,240,1010,.155,1)
        for j,(a,b) in enumerate((((205,585),(1838,690)),((225,740),(1812,775)))):
            v=ease((t-.5-.5*j)/1.)
            if v>0:
                n=30
                for z in range(int(n*v)): u0,u1=z/n,(z+.6)/n; cv2.line(y,(int(a[0]+(b[0]-a[0])*u0),int(a[1]+(b[1]-a[1])*u0+46*np.sin(np.pi*u0))),(int(a[0]+(b[0]-a[0])*u1),int(a[1]+(b[1]-a[1])*u1+46*np.sin(np.pi*u1))),238.,6,cv2.LINE_AA)
        w=ease((t-2.5)/.5)*(1-ease((t-4.2)/.7)); y=y+row*70*w; k=d*np.clip((ease((t-5.6)/2.)*(260)-(Y-585))/20,0,1); y=y*(1-k)+p*1.0*k; y=y+spot(1056,705,150,190,2)*22*ease((t-6.8)/1.5)
        e=ease((t-5.)/4.4); return cam(y,1000+56*e,600+90*e,1920-1010*e)
    return f
def cut_man():
    y=art('noah'); g=(cv2.GaussianBlur(y,(0,0),1.)<226).astype('uint8'); g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((7,7))); _,l=cv2.connectedComponents(cv2.copyMakeBorder(1-g,1,1,1,1,cv2.BORDER_CONSTANT,value=1),connectivity=4); m=(l!=l[0,0]).astype('uint8')[1:-1,1:-1]; _,l,s,c=cv2.connectedComponentsWithStats(m); j=min(range(1,len(s)),key=lambda j:(s[j,4]<40000,s[j,0])); x0,y0,w,h,_=s[j]; return y[y0:y0+h,x0:x0+w],(l==j)[y0:y0+h,x0:x0+w].astype('float32')
def stand(y,man,cx,fy,z,a):
    p,m=man; q=(max(1,int(p.shape[1]*z)),max(1,int(p.shape[0]*z))); p=cv2.resize(p,q,interpolation=cv2.INTER_AREA); m=cv2.resize(m,q,interpolation=cv2.INTER_AREA)*a; y=y.copy(); r=y[fy-q[1]:fy,cx-q[0]//2:cx-q[0]//2+q[0]]; r[:]=r*(1-m)+p*m; return y
# ---- 13, 16
@shot('13b-summer',3.6)
def _(): b=art('13c'); return lambda t,i: cam(warp(b,3*np.clip((420-Y)/420,0,1)*np.sin(t*1.3+X/200),0),1000,540,1900-70*t)
@shot('13c-winter',3.7)
def _(): b=art('13d'); a=art('13c'); return lambda t,i: snow(cam((a*(1-ease(t/.9))+b*ease(t/.9)),1000,540,1650+30*t),t)
@shot('13d-year-after-year',9.4)
def _(): v=gif('13b'); return lambda t,i: snow(cam(v[bounce(30,int(t*6.5))],1000-230*ease((t-2)/6.5),562-150*ease((t-2)/6.5),1950-850*ease((t-2)/6.5),1.28),t,90)
@shot('13e-faith-obeys',5.4)
def _(): b=art('16'); return lambda t,i: cam(warp(b,*sky(t,230,6)),850+150*ease(t/5.2),560,1580+340*ease(t/5.2))
@shot('16a-finished',7.6)
def _(): b=art('16'); f=lambda t: breathe(warp(b,*sky(t,230,6)),t,[(270,620,100,110,2.4,3.6)]); return lambda t,i: cam(f(t),470+530*ease((t-1.6)/5.4),900-340*ease((t-1.6)/5.4),760+1140*ease((t-1.6)/5.4))
@shot('16b-seven-days',6.8)
def _(): b=art('16'); return lambda t,i: cam(warp(b,*sky(t+8,230,6))*(1-.34*ease((t-1.5)/4.5)),1000+70*ease(t/6.6),560+110*ease(t/6.6),1850-1000*ease(t/6.6))
# ---- 21, 22, 23
@shot('21z',.8)
def _(): b=STORM(); return lambda t,i: rain(cam(sea(b,t),1000,650,1500),i,220,5)
@shot('21a-lifted-up',6.)
def _():
    b=STORM(); land=art('ark-shut'); p,m=ark(); low=np.clip(land*.42,0,255); s=STORM(); low=np.where(Y<640,s*1.0,low); k=cv2.GaussianBlur((Y>640).astype('float32'),(0,0),30); low=s*(1-k)+land*.42*k
    def f(t,i):
        u=t/6; lv=1010-250*ease((t-.0)/3.6)-0; lift=ease((t-2.5)/3.2); y=low.copy(); a=np.radians(2.2*np.sin((t-2.5)*2.1)*ease((t-2.3)/.6)*np.exp(-max(0,t-2.5)*.28)); c,n=np.cos(a),np.sin(a); M=np.float32([[c,-n,1010-c*1010+n*800],[n,c,800-n*1010-c*800-70*lift]]); P=cv2.warpAffine(p,M,(W,H))*.5; K=cv2.warpAffine(m,M,(W,H)); y=y*(1-K)+P*K
        line=lv+13*np.sin(X/110+t*2.1)+8*np.sin(X/43-t*3.1); w=np.clip((Y-line)/3+.5,0,1); d,e=water(t,300,1.); g=warp(np.roll(b,int(lv-566-60),0),d,e); y=y*(1-w)+g*w; fo=np.exp(-((Y-line)/6)**2); y=y*(1-fo*.7)+205*fo*.7; return rain(cam(y,1000,620,1900-120*u),i,250,6)
    return f
@shot('21b-the-whole-earth',7.9)
def _(): b=STORM(); return lambda t,i: rain(cam(afloat(sea(b,t),t,1000,650,.50-.036*t,.66),1000,600,1250+680*ease(t/7.6)),i,220,7)
@shot('22z',.8)
def _(): b=STORM(); return lambda t,i: rain(cam(afloat(sea(b,t),t,1000,612,.10,.6),1000,600,1500),i,180,8)
@shot('22a-nothing-but-water',11.2)
def _(): b=STORM(); return lambda t,i: rain(cam(sea(b,t+3),1160-320*t/11.2,690,1500+100*ease(t/11)),i,int(190-60*t/11),9)*.9
@shot('22b-they-that-were-with-him',10.)
def _(): b=STORM(); return lambda t,i: rain(cam(afloat(sea(b,t+20),t,1000,618,.13+.004*t,.72),1000,600,1700-760*ease(t/9.6)),i,120,10)
def family(L=()):
    b=art('23'); s=spot(1050,520,900,700,1.3); return lambda t: breathe(b,t,[(560,560,120,90,2.2,4.),(870,560,110,90,2.6,3.7),(1330,520,110,90,2.2,4.2),(1540,560,110,90,2.4,3.5),(700,850,90,60,2.6,2.9)])*(.50+.42*s*(1+.05*np.sin(t*6.1)+.035*np.sin(t*9.7)))
@shot('23a-inside',8.8)
def _(): f=family(); return lambda t,i: cam(f(t),1000,740,1330-250*ease(t/8.6))
@shot('23b-bore-up',6.6)
def _(): b=STORM(); return lambda t,i: rain(cam(afloat(sea(b,t+5),t,1000,690,.50,.72),1000,560,1700-220*ease(t/6.4)),i,220,11)
@shot('23c-lifted',9.8)
def _(): b=STORM(); return lambda t,i: rain(cam(afloat(sea(b,t+11,1.3),t+6,1000,720-60*ease(t/9),.62,.78),1000,540,1150+520*ease(t/9.4)),i,200,12)
@shot('23d-god-saves',7.2)
def _(): f=family(); return lambda t,i: cam(f(t+9),850,820-40*ease(t/7),620+420*ease(t/7))
# ---- 24
@shot('24z',.8)
def _(): b=STORM(); return lambda t,i: rain(cam(afloat(sea(b,t),t,1000,650,.3,.66),1000,600,1500),i,170,13)
@shot('24a-the-rain-stops',11.2)
def _(): b=STORM(); c=art('33'); return lambda t,i: rain(cam((lambda k:afloat(sea(b,t)*(1-k)+sea(c,t,.7)*k,t,1000,650,.30,.66+.24*k,roll=1.1-.6*k))(ease((t-1.2)/5.5)),1000,590,1500-240*ease(t/11)),i,int(170*(1-ease(t/3.6))),14)
@shot('24b-the-waters-went-down',7.6)
def _():
    c=art('33'); d=art('24-hilltops')
    def f(t,i): k=ease((t-.6)/4.6); y=sea(c,t,.55,4)*(1-k)+sea(d,t,.12,4)*k; return cam(afloat(y,t,1000,655+18*k,.17,.92,roll=.6),1000,600,1500+380*ease(t/7))
    return f
@shot('24c-still',4.6)
def _(): b=art('24'); return lambda t,i: cam(warp(b,np.clip((Y-560)/260,0,1)*(1-spot(1010,900,820,330,3))*9*np.sin(t*.7+Y/90)+sky(t,350,6)[0],0),1000,600,1900-420*ease(t/4.4))
# ---- 27, 28
@shot('27a-he-gave-thanks',5.2)
def _(): v=gif('27'); return lambda t,i: cam(v[min(29,int(t*6.2))],1000,562,1960-40*t,1.28)
@shot('27b-the-altar',9.)
def _():
    v=gif('27'); g=np.zeros((1440,2560),'float32'); x,y=np.meshgrid(np.arange(2560)/1.28,np.arange(1440)/1.28); g=np.exp(-(((x-1090)/170)**2+((y-420)/330)**2)**1.5).astype('float32')
    return lambda t,i: cam(gold(v[14+bounce(16,int(t*8))].astype('float32'),g*.65,ease((t-.4)/3)),1000+50*ease(t/9),540-20*ease(t/9),1850-600*ease(t/8.8),1.28)
@shot('27c-a-picture-of-christ',11.6)
def _():
    v=gif('27'); x,y=np.meshgrid(np.arange(2560)/1.28,np.arange(1440)/1.28); g=np.exp(-(((x-1240)/190)**2+((y-930)/190)**2)**1.3).astype('float32')
    return lambda t,i: cam(gold(np.clip(v[14+bounce(16,int(t*7))].astype('float32')*(1+.05*g*ease((t-4)/3)),0,255),g*.6,ease((t-4.)/4)),1190+45*ease(t/9),830+80*ease(t/9),1050-330*ease(t/10.5),1.28)
def bowmask():
    cx,cy,R=1000,1180,1010; r=np.hypot((X-cx)*.98,(Y-cy)*1.12); u=(r-(R-105))/105; m=np.clip(u/.12,0,1)*np.clip((1-u)/.12,0,1)*np.clip((760-Y)/260,0,1); ang=np.degrees(np.arctan2(cy-Y,X-cx)); band=np.zeros((H,W,3),'float32'); C=np.array([[255,226,150],[250,206,112],[238,186,86],[250,214,130],[230,172,74]],'float32')
    k=np.clip(u*5,0,4.999); a=k.astype(int); f=(k-a)[...,None]; band=C[a]*(1-f**4)+C[np.minimum(4,a+1)]*f**4; return cv2.GaussianBlur(m,(0,0),2.5),ang,band
def opened(b):                                               # the door open and its board down, as it stood at the altar
    k=4; x0,y0=960,660; c=cv2.resize(b[y0:y0+160,x0:x0+180],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); P=lambda *q: np.array([((x-x0)*k*16,(y-y0)*k*16) for x,y in q],'int32'); poly=lambda q,v: cv2.fillPoly(c,[P(*q)],v,cv2.LINE_AA,4); ln=lambda p,q,v,w: cv2.line(c,tuple(int(z) for z in P(p)[0]),tuple(int(z) for z in P(q)[0]),v,w,cv2.LINE_AA,4)
    poly([(1001,682),(1036,683),(1034,734),(1001,733)],26.); poly([(1001,682),(1008,682),(1007,733),(1001,733)],62.); q=[(1000,737),(1036,736),(1092,787),(1050,794)]; poly([(1050,794),(1092,787),(1093,791),(1051,798)],70.); poly(q,176.)
    for u in (.33,.66): ln((1000+36*u,737-u),(1050+42*u,794-7*u),95.,4)
    for i in range(4): ln(q[i],q[(i+1)%4],28.,7)
    b=b.copy(); b[y0:y0+160,x0:x0+180]=cv2.resize(c,(180,160),interpolation=cv2.INTER_AREA); return b
def heaven():
    b=opened(art('28')); front=np.zeros((H,W),'float32'); cv2.fillPoly(front,[np.array([(0,760),(520,760),(760,690),(790,560),(1000,530),(1330,600),(1380,700),(1500,770),(2000,770),(2000,1125),(0,1125)])],1.); front=cv2.GaussianBlur(front,(0,0),6)
    return lambda t: b*front+warp(b,sky(t,740,5)[0]*np.sign(X-1000)*-.6,0)*(1-front),front
@shot('28a-still-evil',7.6)
def _(): h,_f=heaven(); return lambda t,i: cam(h(t),1000,880-240*ease(t/7.4),900+900*ease(t/7.4))
@shot('28b-because-he-promised',8.)
def _(): h,_f=heaven(); s=spot(1000,300,560,420); return lambda t,i: cam(h(t+7)*(1+.10*s*ease(t/5)),1000,620-90*ease(t/7.6),1900-420*ease(t/7.6))
@shot('28c-the-clouds',2.8)
def _(): h,_f=heaven(); return lambda t,i: cam(h(t+15),1000,405,1390+20*t)
def bow(h,front,B,t,k,a=1.):
    m,ang,band=B; y=h(t); g=m*np.clip((k-(180-ang)/180)/.08,0,1)*(1-front)*a; y3=y[...,None]*np.ones(3,'float32'); y3=y3*(1-.10*min(1,k)); return y3*(1-g[...,None]*.80)+band*g[...,None]*.80
@shot('28d-the-bow',8.)
def _(): h,fr=heaven(); B=bowmask(); return lambda t,i: cam(bow(h,fr,B,t+18,1.1*ease((t-.8)/6.2)),1000,560,1960)
@shot('28e-his-reminder',13.2)
def _(): h,fr=heaven(); B=bowmask(); return lambda t,i: cam(bow(h,fr,B,t+26,1.2,1+.04*np.sin(t*1.4)),1000,760-190*ease(t/8),1040+900*ease(t/9.5))
# ---- 29
E29=[(974,489,12,20),(1021,489,12,20)]
@shot('29a-today',4.2)
def _(): v=gif('29'); return lambda t,i: cam(v[min(29,int(t*7.4))],1000,562,1960-50*t,1.28)
def lad(L,k=1.): b=art('29'); c=lid(b,E29); return lambda t: breathe(c if shutat(t,L) else b,t,[(1000,740,130,120,2.4,3.6)])
@shot('29b-the-same',9.)
def _(): f=lad((1.5,5.8)); s=spot(1000,680,420,620,1.4); return lambda t,i: cam(f(t)*(1-.28*(1-s)*ease(t/6)),1000,600-50*ease(t/8),1500-620*ease(t/8.6))
@shot('29c-you',3.2)
def _(): f=lad((1.5,)); s=spot(1000,680,420,620,1.4); return lambda t,i: cam(f(t)*(1-.34*(1-s)),1000,540,860-40*t)
@shot('29d-the-gift',4.4)
def _(): f=lad((1.3,)); s=spot(1000,680,420,620,1.4); return lambda t,i: cam(f(t)*(1-.34*(1-s)),1000,520,720-30*t)
# ---- 30, 31
@shot('30a-one-ark',5.4)
def _(): b=art('ark-open'); return lambda t,i: cam(warp(b,*sky(t,230,6)),1000+30*ease(t/5),600,1900-420*ease(t/5.2))
def door():
    v=gif('30'); x,y=np.meshgrid(np.arange(2560),np.arange(1440)); q=.85*np.exp(-(((x-1280)/620)**2+((y-640)/620)**2)**1.2).astype('float32')
    L=[0.]                                                   # Gemini's camera moves in once a drawing; measured, and carried on smoothly between them
    for k in range(35):
        o=cv2.ORB_create(1500); p,d=zip(*(o.detectAndCompute(cv2.resize(v[n],(1280,720),interpolation=cv2.INTER_AREA),None) for n in (k,k+1))); m=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True).match(*d)
        M,_=cv2.estimateAffinePartial2D(np.float32([p[0][h.queryIdx].pt for h in m]),np.float32([p[1][h.trainIdx].pt for h in m]),ransacReprojThreshold=2.); L.append(L[-1]+np.log(np.hypot(M[0,0],M[0,1])))
    c=np.polyfit(range(36),L,3); print('zoom',round(float(np.exp(L[-1])),3))
    def f(k,g):
        k=float(np.clip(k,0,35)); n=int(k); z=float(np.exp(np.polyval(c,k)-np.polyval(c,n))); return gold(cv2.warpAffine(v[n],np.float32([[z,0,1280*(1-z)],[0,z,720*(1-z)]]),(2560,1440),borderMode=cv2.BORDER_REPLICATE).astype('float32'),q,g)
    return f
@shot('30b-one-door',3.2)
def _(): f=door(); return lambda t,i: cam(f(t*1.2,0),1280,720,2560)
@shot('30c-i-am-the-door',4.4)
def _(): f=door(); return lambda t,i: cam(f(3.8+t*8,ease((t-.4)/2.6)),1280,720,2560)
@shot('30d-he-shall-be-saved',4.2)
def _(): f=door(); return lambda t,i: cam(f(35,1+.05*np.sin(t*2)),1280,620-20*ease(t/4),2200-560*ease(t/4))
@shot('30e-the-storm',6.4)
def _(): b=STORM(); return lambda t,i: rain(cam(afloat(sea(b,t,1.25),t,1000,700,.56,.72,roll=1.8),1000,560,1850-250*ease(t/6)),i,280,15,.6)*(1+.55*np.exp(-max(0,t-3.1)*6)*(t>3.1))
@shot('30f-the-cross',7.2)
def _():
    f=door(); c=art('crosses','../himself-a-lamb/sheets/art/'); s=spot(1000,270,230,200,1.1)
    def g(t,i):
        k=ease((t-1.1)/2.2); a=np.asarray(cam(f(35,1),1280,620,1640-300*ease(t/3))).astype('float32'); z=np.asarray(cam(gold(c,s*1.1,1),1000,330+130*ease((t-1)/6),620+900*ease((t-1.)/6))).astype('float32'); return a*(1-k)+z*k
    return g
@shot('30g-that-he-might-bring-us',2.6)
def _(): c=art('crosses','../himself-a-lamb/sheets/art/'); s=spot(1000,270,230,200,1.1); return lambda t,i: cam(gold(c,s*1.1,1),1000,460-15*t,1500-60*t)
@shot('31a-he-is-coming-back',8.)
def _(): b=art('33'); s=spot(1000,430,420,300); return lambda t,i: cam(gold(sea(b,t,.6)*(1+.12*s*ease(t/6)),s*.75,ease((t-2)/5)),1000,540-40*ease(t/8),1900-420*ease(t/7.8))
@shot('31b-the-feast-today',6.6)
def _(): v=gif('31'); return lambda t,i: cam(v[bounce(30,int(t*9))],1000,600,1950-330*ease(t/6.4),1.28)
def hill(g=1.): x,y=np.meshgrid(np.arange(2560)/1.28,np.arange(1440)/1.28); return np.exp(-(((x-1795)/75)**2+((y-275)/95)**2)**1.1).astype('float32')
@shot('31c-the-open-door',9.8)
def _(): v=gif('31'); q=hill(); return lambda t,i: cam(gold(v[bounce(30,int(t*7))].astype('float32'),q,ease((t-1)/3)),1450+290*ease(t/8),470-150*ease(t/8),1090-560*ease(t/8.6),1.28)
@shot('31d-not-always',6.2)
def _(): v=gif('31'); q=hill(); return lambda t,i: cam(gold(v[bounce(30,int(t*7)+9)].astype('float32'),q,1.),1690-690*ease(t/5.6),320+242*ease(t/5.6),620+1330*ease(t/5.6),1.28)
# ---- 32
_lad=None
def ramp():                                                  # Chris: it is the young man who goes in. Seen from behind against the light, his jacket dark
    global _lad
    v=gif('32')
    if _lad is None:
        _lad=[]
        for k in range(30):
            f=cv2.resize(v[k],(W,H),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(f,(0,0),1.); K=(0,6,12,18,24,29); cx=1000+int(round(np.interp(k,K,(0,-12,-6,4,-10,0)))); q=g[520:720,cx-6:cx+7].min(1); top=520+int(np.interp(k,K,(115,111,109,72,38,20))); z=np.interp(k,K,(1,1,1,.97,.9,.87))
            h=(g<92).astype('uint8'); h=cv2.morphologyEx(h,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))); _,l=cv2.connectedComponents(h); h=(l==l[int(top+45*z),cx]).astype('uint8'); e=np.zeros((H,W),'uint8'); cv2.ellipse(e,(cx,int(top+40*z)),(int(41*z),int(43*z)),0,0,360,1,-1); h[e>0]=0; h[:int(top+60*z)]=0; h[int(top+165*z):]=0
            m=cv2.GaussianBlur(cv2.dilate(h,np.ones((7,7))).astype('float32'),(0,0),1.); m*=np.clip((((X-cx)/(41*z))**2+((Y-top-40*z)/(43*z))**2-1)*12,0,1); co=top+(100-6*((X-cx)/(24*z))**2)*z; tn=float(np.median(f[int(top+170*z):int(top+200*z),cx-15:cx+16])); m*=np.clip((top+163*z-Y)/(36*z),0,1); new=np.where(Y<co,150-26*np.clip((Y-top-80*z)/(16*z),0,1),tn+10); new=new*(1-np.exp(-((Y-co)/2.6)**2)*.8)
            f=f.astype('float32'); _lad.append(f*(1-m)+new.astype('float32')*m)      # the tied hair painted out: a plain neck, a collar and the back of his jacket
    return _lad
G32=None
def light32(): return spot(1005,480,210,330,1.1)
@shot('32a-you',7.4)
def _(): r=ramp(); s=light32(); return lambda t,i: cam(gold(r[0],s,.75*ease((t-1)/4)),1000,620,1960-260*ease(t/7.2))
@shot('32b-believe',8.4)
def _(): r=ramp(); s=light32(); return lambda t,i: cam(gold(r[0],s,.75+.2*ease(t/5)),1000,600+20*ease(t/8),1400-430*ease(t/8.2))
@shot('32c-in',6.2)
def _(): r=ramp(); s=light32(); return lambda t,i: np.asarray(cam(gold(r[min(29,int(t*5.6))],s,1.),1000,600-70*ease(t/6),1650-600*ease(t/6))).astype('float32')*(1)+255*np.array([1.,.93,.70])*.9*ease((t-4.7)/1.4)
# ---- 33
def calm():
    b=art('33'); s=spot(1000,470,900,420,1.1); return lambda t: gold(afloat(sea(b,t,.6,4),t,1000,612,.115,.55,roll=1.),s*.72,1.)
@shot('33a-the-water-again',3.8)
def _(): f=calm(); return lambda t,i: cam(f(t),1000,590,1100+60*t)
@shot('33b-and-so-can-you',10.8)
def _():
    f=calm(); yy,xx=np.mgrid[0:720,0:1280]; r=np.hypot(xx-640,yy-352)[...,None]
    def g(t,i): y=np.asarray(cam(f(t+5),1000,590,1330+430*ease(t/7))).astype('float32'); R=760-700*ease((t-6.2)/2.4)-70*ease((t-9.4)/.7); return y*np.clip((R-r)/5,0,1) if t>6.2 else y
    return g
if __name__=='__main__':
    for n in sys.argv[2:] or N:
        T,mk=N[n]; run(n,T,mk())
