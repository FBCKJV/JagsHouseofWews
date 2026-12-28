"""Paper-puppet stage: cut-out people with joints, blinks, mouths, tears; living skies; a camera that cuts and moves."""
import cv2,numpy as np,math
W,H=2000,1125; cv2.setNumThreads(1)
ss=lambda x:(lambda c:c*c*(3-2*c))(np.clip(x,0,1))
def ez(t,a,b): return float(ss((t-a)/max(1e-6,b-a)))
S=lambda t,hz,ph=0.:math.sin(2*math.pi*(hz*t)+ph)
def gray(im): return cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)
class J:  # joint: a capsule that turns about a pivot (or slides / stretches); strength fades to nothing past its edge
    def __init__(s,a,b,r,soft,piv=None,rot=None,mv=None,sy=None): s.__dict__.update(a=a,b=b or a,r=r,soft=soft,piv=piv,rot=rot,mv=mv,sy=sy)
    def weight(s,X,Y):
        (x1,y1),(x2,y2)=s.a,s.b; dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
        u=np.clip(((X-x1)*dx+(Y-y1)*dy)/L,0,1) if L else 0
        d=np.hypot(X-x1-u*dx,Y-y1-u*dy); return ss((s.r+s.soft-d)/s.soft).astype('float32')
class Person:
    def __init__(s,n,nm,front=(),joints=(),eyes=(),blinks=(),breath=2.,feet=None,sway=0.,move=None,draw=None,field=None,color=False,ph=0.,mask=None,grow=3,rate=.28):
        art=cv2.imread(f'art/{n}.png'); art=art if color else gray(art)
        m=mask if mask is not None else cv2.imread(f'mk/{n}_{nm}.png',0); m=cv2.dilate(m,cv2.getStructuringElement(2,(2*grow+1,)*2))
        F0=np.zeros((H,W),'uint8')
        for f in front: F0|=cv2.imread(f'mk/{n}_{f}.png',0)
        F=cv2.dilate(F0,cv2.getStructuringElement(2,(9,9)))
        m=np.where(F>0,0,m).astype('uint8')
        if front:   # let the person carry on a little behind whoever stands in front
            core=np.where(cv2.dilate(F0,cv2.getStructuringElement(2,(21,21)))>0,0,m).astype('uint8'); ext=(cv2.dilate(m,cv2.getStructuringElement(2,(25,25)))>0)&(F>0)
            _,lab=cv2.distanceTransformWithLabels((core==0).astype('uint8'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
            ys,xs=np.nonzero(core); look=np.zeros(lab.max()+1,'int64'); look[lab[ys,xs]]=ys*W+xs
            art=art.copy(); art[ext]=art.reshape(-1,3)[look[lab[ext]]]; m[ext]=255
        ys,xs=np.nonzero(m); p=70; s.x0,s.x1,s.y0,s.y1=max(xs.min()-p,0),min(xs.max()+p,W),max(ys.min()-p,0),min(ys.max()+p,H)
        sl=(slice(s.y0,s.y1),slice(s.x0,s.x1)); s.art=art[sl].copy(); s.al=cv2.GaussianBlur(m[sl],(0,0),1.1)
        s.Y,s.X=np.mgrid[s.y0:s.y1,s.x0:s.x1].astype('float32'); s.J=joints; s.w=[j.weight(s.X,s.Y) for j in joints]
        s.feet=float(feet or ys.max()); s.top=float(ys.min()); s.hf=ss((s.feet-s.Y)/(s.feet-s.top)*1.15).astype('float32'); s.br=breath; s.sway=sway; s.move=move; s.draw=draw; s.field=field; s.ph=ph; s.rate=rate
        c=s.feet-(s.feet-s.top)*.2; s.hem=np.exp(-((s.Y-c)/((s.feet-s.top)*.12))**2).astype('float32')
        s.blinks=blinks; s.eyes=[]
        for (cx,cy,rx,ry) in eyes:
            rx,ry=rx+2.5,ry+2.5; d=np.hypot((s.X-cx)/rx,(s.Y-cy)/ry); ring=s.art[(d>1.1)&(d<1.55)]; g=ring.mean(1); skin=np.median(ring[(g>np.percentile(g,40))],0)
            s.eyes.append((cx-s.x0,cy-s.y0,rx,ry,skin))
    def render(s,t):
        a=s.art
        if any(b<=t<b+.17 for b in s.blinks):
            a=a.copy()
            for cx,cy,rx,ry,sk in s.eyes:
                k=np.zeros(a.shape[:2],'uint8'); cv2.ellipse(k,(int(cx*8),int(cy*8)),(int(rx*8),int(ry*8)),0,0,360,255,-1,cv2.LINE_AA,3); k=cv2.GaussianBlur(k,(0,0),.8)[...,None]/255.
                a[:]=(a*(1-k)+sk*k).astype('uint8'); cv2.ellipse(a,(int(cx*8),int((cy-ry*.1)*8)),(int(rx*.95*8),int(ry*.62*8)),0,12,168,(28,28,28),max(2,int(rx*.24)),cv2.LINE_AA,3)
        if s.draw: a=a.copy() if a is s.art else a; s.draw(a,t,s.x0,s.y0)
        DX=np.zeros_like(s.X); DY=np.zeros_like(s.X)
        DY+=s.br*S(t,s.rate,s.ph)*s.hf; DX+=s.br*.5*S(t,s.rate*.5,s.ph*1.7)*s.hf
        if s.sway: DX+=s.sway*np.sin(2*math.pi*.55*t+s.ph+s.Y/45)*s.hem
        for j,w in zip(s.J,s.w):
            if j.rot is not None:
                A=math.radians(j.rot(t)); px,py=j.piv; c,q=math.cos(A),math.sin(A); rx,ry=s.X-px,s.Y-py
                DX+=w*(c*rx+q*ry-rx); DY+=w*(-q*rx+c*ry-ry)
            if j.mv is not None: mx,my=j.mv(t); DX-=w*mx; DY-=w*my
            if j.sy is not None: DY+=w*(s.Y-(j.a[1]+j.b[1])/2)*(1/j.sy(t)-1)
        if s.field: fx,fy=s.field(t,s.X,s.Y); DX+=fx; DY+=fy
        mx=s.X-s.x0+DX; my=s.Y-s.y0+DY
        return cv2.remap(a,mx.astype('float32'),my.astype('float32'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),cv2.remap(s.al,mx.astype('float32'),my.astype('float32'),cv2.INTER_LINEAR)
    def put(s,C,t):
        a,al=s.render(t); x0,y0=s.x0,s.y0
        if s.move:
            dx,dy,rot=s.move(t); M=cv2.getRotationMatrix2D((float(s.x1-s.x0)/2,float(s.feet-s.y0)),rot,1); M[0,2]+=dx-math.floor(dx); M[1,2]+=dy-math.floor(dy)
            a=cv2.warpAffine(a,M,a.shape[1::-1],flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); al=cv2.warpAffine(al,M,al.shape[1::-1]); x0+=math.floor(dx); y0+=math.floor(dy)
        X0,Y0,X1,Y1=max(x0,0),max(y0,0),min(x0+a.shape[1],W),min(y0+a.shape[0],H)
        if X1<=X0 or Y1<=Y0: return
        k=al[Y0-y0:Y1-y0,X0-x0:X1-x0,None].astype('float32')/255; r=C[Y0:Y1,X0:X1]; r[:]=(r*(1-k)+a[Y0-y0:Y1-y0,X0-x0:X1-x0]*k)
class Set:
    """the empty background: clouds slide (slower near the hills), tents and leaves stir, dust blows"""
    def __init__(s,n,sky=None,drift=9.,tents=(),leaves=0.,dust=.10,part=0.,color=False,smoke=(),art=None):
        b=cv2.imread(art or f'bg/{n}.png'); b=cv2.resize(b,(W,H),interpolation=cv2.INTER_AREA) if b.shape[1]!=W else b; e=0 if art else 44; b=b if art else cv2.copyMakeBorder(b[26:,e:-e],26,0,e,e,cv2.BORDER_REFLECT_101); s.b=b if color else gray(b)
        s.Y,s.X=np.mgrid[0:H,0:W].astype('float32'); s.sky=None
        if sky: xs,ys=zip(*sky); L=np.interp(np.arange(W),xs,ys).astype('float32'); s.sky=ss((L[None]-14-s.Y)/230).astype('float32')
        s.drift=drift; s.part=part; s.tents=[np.exp(-(((s.X-x)/rx)**2+((s.Y-y)/ry)**2)).astype('float32') for x,y,rx,ry in tents]; s.leaves=ss((420-s.Y)/300)*leaves if leaves else None
        s.smoke=[(ss((s.Y-y0)/60)*ss((y1-s.Y)/60)*np.exp(-((s.X-x)/r)**4)).astype('float32') for x,r,y0,y1 in smoke]
        r=np.random.default_rng(5); n1=cv2.resize(r.random((9,34)).astype('float32'),(3400,H),interpolation=cv2.INTER_CUBIC); n2=cv2.resize(r.random((30,90)).astype('float32'),(3400,H),interpolation=cv2.INTER_CUBIC); s.dn=np.clip((n1*.65+n2*.35-.5)*3,0,1); s.dw=ss((s.Y-560)/260)*ss((H+80-s.Y)/200)*dust
    def frame(s,t):
        DX=np.zeros_like(s.X); DY=np.zeros_like(s.X)
        if s.sky is not None:
            if s.part: DX-=np.tanh((s.X-1000)/420)*s.sky*s.part*t
            else: DX-=s.sky*s.drift*t
            DY+=s.sky*1.5*np.sin(s.X/210+t*.7)
        for i,w in enumerate(s.tents): DX+=w*(4.5*np.sin(t*4.2+i*2+s.Y/28)+2*S(t,.31,i))
        if s.leaves is not None: DX+=s.leaves*np.sin(t*2.6+s.X/70+s.Y/55); DY+=s.leaves*.6*np.sin(t*2.1+s.X/48)
        for i,w in enumerate(s.smoke): DX+=w*(13*np.sin(s.Y/38+t*3.4+i)+6*np.sin(s.Y/17+t*5.1))
        C=cv2.remap(s.b,s.X+DX.astype('float32'),s.Y+DY.astype('float32'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101).astype('float32')
        o=int(t*95)%1300; k=(s.dn[:,1300-o:1300-o+W]*s.dw)[...,None]; return C*(1-k)+216*k
def cam(C,sh,t):
    a,b,p,q=sh; u=ez(t,a,b) if len(sh)==4 else 0; cx,cy,w=[p[i]+(q[i]-p[i])*u for i in range(3)]
    w=min(w,1904); h=w*9/16; cx=min(max(cx,w/2+47),W-47-w/2); cy=min(max(cy,h/2+28),H-h/2); k=1280/w
    M=np.array([[k,0,640-cx*k],[0,k,360-cy*k]],'float32'); return cv2.warpAffine(C,M,(1280,720),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def drops(tr,t0=0.):
    """tears that well up and run"""
    def f(a,t,x0,y0):
        for i,(x,y,dx,L,ph) in enumerate(tr):
            u=((t-t0)/1.9+ph)%1.
            if t<t0: continue
            v=ss(u/.85); px,py=x-x0+dx*v,y-y0+L*v; r=2.2+2.2*min(1,u*3); fade=min(1,u*6,(1-u)*6)
            o=a.copy(); pts=np.array([[px,py-r*2.6],[px+r,py],[px,py+r*1.1],[px-r,py]]); hull=cv2.ellipse2Poly((int(px),int(py)),(int(r+.5),int(r+.5)),0,0,180,20); poly=np.vstack([hull,[[int(px),int(py-r*2.6)]]])
            cv2.fillPoly(o,[poly],(250,250,250),cv2.LINE_AA); cv2.polylines(o,[poly],True,(45,45,45),1,cv2.LINE_AA); X0,Y0=int(px)-14,int(py)-18; s=(slice(max(Y0,0),Y0+36),slice(max(X0,0),X0+28)); a[s]=(a[s]*(1-fade)+o[s]*fade).astype('uint8')
    return f
YY,XX=np.mgrid[0:H,0:W].astype('float32')
class Gold:
    """light from above: grows, and its beams turn slowly"""
    def __init__(s,x,y,r,col=(.50,.85,1.03),beams=1.): 
        s.d=np.exp(-((np.hypot(XX-x,(YY-y)*.95))/r)**1.25).astype('float32'); s.th=np.arctan2(XX-x,YY-y+160).astype('float32'); s.col=np.array(col,'float32'); s.cap=.8 if col[0]>.9 else .62; s.wide=np.exp(-np.hypot(XX-x,YY-y)/(r*1.5)).astype('float32'); s.bm=beams
    def on(s,C,t,g):
        r=.5+.5*np.sin(s.th*19+t*.5)*np.sin(s.th*11-t*.37); a=np.clip((s.d*.62+s.wide*r*.75*s.bm)*g,0,s.cap)[...,None]; return C*(1-a)+np.minimum(C*1.06+4,255)*s.col*a
