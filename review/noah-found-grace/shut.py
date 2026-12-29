"""Scene 18 after the eight go in: python shut.py <folder with 17b.npy 17d.npy 18.npy> [name].  Everything is drawn here from pictures we already have; no Flow, no GIF.
18a along the line of eight · 18c Noah looks back · 18d the empty ramp · 18e the door closes with no hand on it, gold round its edge · 18f those inside · 18g outside, shut · 18h open, then shut."""
import sys,subprocess,numpy as np,cv2
D=sys.argv[1]; F=24; A='sheets/art/'
def film(out): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-crf','14','-pix_fmt','yuv444p',f'out/{out}.mp4'],stdin=subprocess.PIPE)
def ease(e): e=np.clip(e,0,1); return e*e*(3-2*e)
def cam(y,cx,cy,wd,k=1):                      # cx,cy,wd in the drawing's own size; k = how many times bigger y is
    wd*=k; h=wd*9/16; q=1280/wd; H,W=y.shape[:2]; x=np.clip(cx*k-wd/2,0,W-wd); t=np.clip(cy*k-h/2,0,H-h); s=.45*wd/1280-.3
    return cv2.warpAffine(cv2.GaussianBlur(y,(0,0),s) if s>.2 else y,np.float32([[q,0,-x*q],[0,q,-t*q]]),(1280,720),flags=cv2.INTER_LINEAR if q<1.2 else cv2.INTER_CUBIC)
def put(w,y): y=np.clip(y,0,255).astype('uint8'); w.stdin.write((np.repeat(y[...,None],3,2) if y.ndim==2 else y).tobytes())
def plate():                                  # the empty ramp: above from the tortoises' first drawing, below from the sheep's last
    P=np.load(D+'/17b.npy',mmap_mode='r')[0].astype('float32'); B=np.median(np.load(D+'/17d.npy',mmap_mode='r')[27:],0).astype('float32')
    m=np.zeros(P.shape,'float32'); m[1088:]=1; m=cv2.GaussianBlur(m,(0,0),3); P=P*(1-m)+B*m
    for x0,x1,y0,y1,sx in ((1060,1130,1080,1106,980),(1380,1425,1080,1106,1470),(1196,1356,1086,1186,1022)):      # the lamb, and hoofs
        g=np.zeros(P.shape,'float32'); g[y0:y1,x0:x1]=1; g=cv2.GaussianBlur(g,(0,0),6); q=P.copy(); q[:,x0-20:x1+20]=P[:,sx-20:sx-20+x1-x0+40]; P=P*(1-g)+q*g
    return P
K=2; X0,Y0,X1,Y1=560,400,2010,1216                # the door and ramp, worked at twice the size
OPEN=np.float32([[1144,547],[1429,576],[1424,826],[1139,818]])
def leaf():                                   # the door itself: upright boards like the finished ark's
    r=np.random.default_rng(5); H,W=560,600; t=np.zeros((H,W),'float32'); n=7
    for i in range(n):
        a,b=int(i*W/n),int((i+1)*W/n); t[:,a:b]=137+r.normal(0,6); g=cv2.GaussianBlur(r.normal(0,1,(H,b-a)).astype('float32'),(0,0),1.2,sigmaY=60); t[:,a:b]+=g/g.std()*5
    for i in range(1,n): x=int(i*W/n); cv2.line(t,(x,0),(x+int(r.integers(-3,4)),H),42,5,cv2.LINE_AA)
    for _ in range(26): x=int(r.integers(12,W-12)); y=int(r.integers(0,H-90)); cv2.line(t,(x,y),(x+int(r.integers(-2,3)),y+int(r.integers(30,130))),88,2,cv2.LINE_AA)
    sh=np.linspace(.82,1.03,H)[:,None]; return cv2.GaussianBlur(t*sh,(0,0),.8)
LEAF=leaf()
def door(P,a):                                # P at K size; a: 0 wide open .. 1 shut. Hung on the left, swinging out of the dark. Returns picture and its free edge
    if a<=.02: return P,None
    o=(OPEN-[X0,Y0])*K; tl,tr,br,bl=o; c=np.sqrt(max(0,1-a*a))*.16; top=tl+(tr-tl)*a; bot=bl+(br-bl)*a; hh=bot-top; q=np.float32([tl,top+hh*c,bot-hh*c*.55,bl]); H,W=LEAF.shape
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),q); s=(P.shape[1],P.shape[0]); L=cv2.warpPerspective(LEAF,M,s); m=cv2.warpPerspective(np.ones_like(LEAF),M,s,flags=cv2.INTER_AREA)
    ink=np.zeros(P.shape,'uint8'); cv2.polylines(ink,[np.round(q).astype('int32')],True,255,6,cv2.LINE_AA); ink=ink.astype('float32')/255*np.clip(cv2.GaussianBlur(m,(0,0),2)*2,0,1)
    L=L*(.52+.48*a); y=P*(1-m)+L*m; return y*(1-ink*.9)+18*ink*.9,q
def region(P): return cv2.resize(P[Y0:Y1,X0:X1],None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC)
DUSK=lambda y:255*(np.clip(y,0,255)/255)**1.18*.86
def close(y,cx,cy,wd): return cam(y,cx-X0,cy-Y0,wd,K)
def cut(x0,x1,y0=90,y1=1075):                 # one figure off the page of portraits
    p=cv2.imread(A+'noah-old.jpg',0)[y0:y1,x0:x1]; k=(cv2.GaussianBlur(p,(0,0),.8)<120).astype('uint8'); k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((5,5))); k=cv2.copyMakeBorder(k,1,1,1,1,cv2.BORDER_CONSTANT,value=0)
    c,l=cv2.connectedComponents(1-k,connectivity=4); m=(l!=l[0,0]).astype('uint8')[1:-1,1:-1]; c,l,s,_=cv2.connectedComponentsWithStats(m); m=(l==1+int(np.argmax(s[1:,4]))).astype('float32'); return p.astype('float32'),m
def stand(y,sp,cx,fy,h,dark=0.,mask=None):    # a figure standing at cx,fy (drawing size), h tall
    p,m=sp; ys,xs=np.nonzero(m); z=h*K/(ys.max()-ys.min()); M=np.float32([[z,0,(cx-X0)*K-z*(xs.min()+xs.max())/2],[0,z,(fy-Y0)*K-z*ys.max()]]); s=(y.shape[1],y.shape[0])
    a=cv2.warpAffine(cv2.erode(m,np.ones((3,3))),M,s,flags=cv2.INTER_AREA); a=cv2.GaussianBlur(a,(0,0),1.); q=cv2.warpAffine(cv2.GaussianBlur(p,(0,0),.7),M,s); a=a if mask is None else a*mask
    return y*(1-a)+(q*(1-dark)+16*dark)*a
def blink(sp):
    p,m=sp; p=p.copy()
    for x in (272-110,329-110): cv2.ellipse(p,(x,229-90),(15,21),0,0,360,172,-1,cv2.LINE_AA); cv2.ellipse(p,(x,229-90+4),(14,9),0,10,170,35,3,cv2.LINE_AA)
    return p,m
def noah():
    y0=region(DUSK(plate())); front=cut(60,560); shutm=blink(front); side=cut(535,985); hole=np.zeros(y0.shape,'float32'); o=OPEN+[[2,0],[-26,0],[-26,60],[2,60]]; cv2.fillPoly(hole,[((o-[X0,Y0])*K).astype('int32')],1.); hole=cv2.GaussianBlur(hole,(0,0),1.5)
    w=film('18c-noah-looks-back'); N=int(4.8*F)
    for i in range(N):
        t=i/F; e=ease(t/4.8); y=y0.copy(); wd=640-130*e
        if t<3.1: y=stand(y,shutm if .9<t<1.05 or 2.35<t<2.55 else front,1272,838,236*(1+.004*np.sin(t*2.2)),.10)
        else: u=(t-3.1)/1.7; s=int(u*8)%2; y=stand(y,side,1276+95*u,838-2*s-5*u,234-8*u,min(1,.12+u*1.05),hole)
        put(w,close(y,1280,722-16*e,wd))
    w.stdin.close(); w.wait()
def ramp():
    y=region(DUSK(plate())); w=film('18d-empty-ramp')
    for i in range(int(3.2*F)): e=i/F/3.2; put(w,close(y,1284,800,1120+200*ease(e)))
    w.stdin.close(); w.wait()
def gold(y,q,g,spill):                        # y grey, 0..255 -> color, the light only at the edges of the door
    ln=np.zeros(y.shape,'uint8'); cv2.polylines(ln,[np.round(q).astype('int32')],True,255,5,cv2.LINE_AA); f=lambda s,k: cv2.resize(cv2.GaussianBlur(cv2.resize(ln,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA).astype('float32')/255,(0,0),s/4),(y.shape[1],y.shape[0]))*k
    core=ln.astype('float32')/255; hal=f(9,2.2)+f(30,4.2)+f(110,9)*spill; c=np.repeat(y[...,None],3,2); G=np.array([255,196,92],'float32')
    a=np.clip(core*g*.85,0,1)[...,None]; c=c*(1-a)+np.array([255,232,170],'float32')*a; return c+(255-c)*(1-np.exp(-hal*g*.62))[...,None]*G/255
def closing():
    P=region(DUSK(plate())); w=film('18e-the-door'); T=6.1
    for i in range(int(T*F)):
        t=i/F; a=ease((t-.5)/2.9)**1.15; y,q=door(P,a); g=ease((t-2.5)/1.1)*(1-ease((t-4.3)/1.6)); e=ease(t/5); put(w,close(gold(y,q,g,.8) if q is not None and g>0 else y,1284,740-45*e,1250-440*e))
    w.stdin.close(); w.wait()
def wide(P):                                  # the whole ark, shut, under the coming storm
    y=P.copy(); d,_=door(region(P),1.); y[Y0:Y1,X0:X1]=cv2.resize(d,(X1-X0,Y1-Y0),interpolation=cv2.INTER_AREA); return y
def outside():
    P=plate(); y=wide(P); b=cv2.GaussianBlur(P,(0,0),1.2); f=(b>186).astype('uint8'); f[1010:]=0; c,l=cv2.connectedComponents(f,connectivity=4); top=np.unique(np.r_[l[5,::50],l[600:940:60,8],l[500:940:60,2545]]); m=np.isin(l,top[top>0]).astype('uint8')
    c,l,s,_=cv2.connectedComponentsWithStats(1-m,connectivity=4); m[np.isin(l,[k for k in range(1,c) if s[k][4]<9000])]=1; m=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3))).astype('float32'),(0,0),1.6)
    sky=cv2.resize(cv2.imread(A+'19.jpg',0)[0:400],(3000,1010),interpolation=cv2.INTER_CUBIC).astype('float32'); land=255*(np.clip(y,0,255)/255)**1.3*.74; w=film('18g-outside-shut'); T=6.5
    for i in range(int(T*F)):
        t=i/F; s=np.full(y.shape,sky[-1].mean(),'float32'); M=np.float32([[1,0,-60-t*16],[0,1,0]]); s[:1010]=cv2.warpAffine(sky,M,(2560,1010),flags=cv2.INTER_LINEAR)*.95; e=ease(t/T); put(w,cam(land*(1-m)+s*m,1284-4*e,800-80*e,1500+1060*e))
    w.stdin.close(); w.wait()
def inside():
    y=cv2.imread(A+'23.jpg',0).astype('float32'); w=film('18f-those-inside'); T=4.
    for i in range(int(T*F)): e=ease(i/F/T); put(w,cam(y*(1+.012*np.sin(i*.31)+.01*np.sin(i*.83)),745+500*e,752,1310))
    w.stdin.close(); w.wait()
def last():                                   # "The door was open." | "Then it was shut."
    P=region(DUSK(plate())); Q=door(P,1.)[0]; w=film('18h-open-then-shut'); T=6.9
    for i in range(int(T*F)): t=i/F; put(w,close(P if t<CUT else Q,1284,700,820-14*t)*(1-.92*ease((t-5.6)/1.3)))
    w.stdin.close(); w.wait()
def line():                                   # along the eight: Noah, his wife, the sons and their wives, to the door
    a=np.load(D+'/18.npy',mmap_mode='r'); w=film('18a-along-the-line'); T=4.7
    for i in range(int(T*F)): t=i/F; e=ease((t-.9)/3.6); put(w,cam(a[min(29,int(t*5))],610+1130*e,850-290*e,1130))
    w.stdin.close(); w.wait(); w=film('18b-eight'); T=3.5
    for i in range(int(T*F)): t=i/F; e=t/T; put(w,cam(a[min(29,12+int(t*5))],1280,720,2560-110*e))
    w.stdin.close(); w.wait()
CUT=2.55
ALL=dict(line=line,noah=noah,ramp=ramp,closing=closing,inside=inside,outside=outside,last=last)
if __name__=='__main__':
    for n in sys.argv[2:] or ALL: ALL[n](); print(n)
