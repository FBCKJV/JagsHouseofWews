"""Scene 15, from Chris's Flow clip gif/15.mp4 (3 s, 1280x720).  python feast.py steady <folder> : takes out the clip's slow push, every second frame.
python feast.py big <folder> mocker|wedding : one part of it redrawn four times as large (upscale.py's model).  python feast.py film <folder> : the shots."""
import sys,subprocess,numpy as np,cv2
from multiprocessing import get_context
sys.path.insert(0,'.')
PART={'mocker':(634,118,592,342),'wedding':(64,268,640,360)}          # x, y, width, height in the first frame
def clip(): return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','gif/15.mp4','-f','rawvideo','-pix_fmt','gray','-']),'uint8').reshape(-1,720,1280)
def steady(D):
    v=clip(); o=cv2.ORB_create(3000); m=np.zeros((720,1280),'uint8'); m[:250]=255; m[545:640,160:1090]=255; k0,d0=o.detectAndCompute(v[0],m); out=[]; Z=[]
    for i in range(0,len(v),2):
        if i==0: M=np.float32([[1,0,0],[0,1,0]])
        else:
            k,d=o.detectAndCompute(v[i],None); g=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True).match(d,d0); M,_=cv2.estimateAffinePartial2D(np.float32([k[q.queryIdx].pt for q in g]),np.float32([k0[q.trainIdx].pt for q in g]),ransacReprojThreshold=2)
        Z.append(M)
    Z=np.array(Z); t=np.linspace(0,1,len(Z)); Z=np.stack([[np.polyval(np.polyfit(t,Z[:,r,c],3),t) for c in range(3)] for r in range(2)]).transpose(2,0,1)      # a smooth camera
    for i,M in enumerate(Z): out.append(cv2.warpAffine(v[i*2],M.astype('float32'),(1280,720),flags=cv2.INTER_CUBIC))
    np.save(D+'/15s.npy',np.stack(out)); print('scale',Z[-1,0,0].round(3))
def job(a):
    import torch; torch.set_num_threads(1); from gifclip import load
    D,n,i=a; x,y,w,h=PART[n]; v=np.load(D+'/15s.npy',mmap_mode='r'); net=load(); o=[]
    with torch.inference_mode():
        for k in range(i,len(v),4): o.append((k,(net(torch.from_numpy(v[k,y:y+h,x:x+w].copy()).float()[None,None].expand(1,3,-1,-1)/255)[0].mean(0).clamp(0,1)*255).byte().numpy()))
    return o
def big(D,n):
    with get_context('spawn').Pool(4) as p: r=sum(p.map(job,[(D,n,i) for i in range(4)]),[])
    np.save(f'{D}/15-{n}.npy',np.stack([y for _,y in sorted(r,key=lambda q:q[0])]))
def there_and_back(n,k): k%=2*n-2; return k if k<n else 2*n-2-k
def plain_neck(y,T=[None]):
    """the big man's shirt: Flow's crossed laces made a five-pointed star. Painted out, a plain V neck in its place. y at the enlarged size"""
    if T[0] is None: a=np.load(sys.argv[1]+'/15-mocker.npy',mmap_mode='r'); T[0]=a[0][1179:1284,1171:1296].copy()
    H,W=y.shape; m=cv2.matchTemplate(y,T[0],cv2.TM_CCOEFF_NORMED); _,v,_,(px,py)=cv2.minMaxLoc(m); px-=68; py-=60; assert v>.6,v
    b=y.astype('float32'); P=lambda *q: np.array([((px+x)*16,(py+h)*16) for x,h in q],'int32')
    def fill(q,t,f=2.): 
        k=np.zeros((H,W),'uint8'); cv2.fillPoly(k,[P(*q)],255,cv2.LINE_AA,4); k=cv2.GaussianBlur(k,(0,0),f).astype('float32')/255; return b*(1-k)+t*k
    shirt=float(np.median(y[py+165:py+180,px+60:px+190])); skin=float(np.median(y[py+66:py+76,px+122:px+140]))
    b=fill([(66,68),(103,72),(172,72),(196,82),(196,146),(130,168),(114,168),(66,140)],shirt); b=fill([(109,66),(166,66),(125,150),(121,150)],skin,1.)
    for q in ([(107,58),(109,85),(113,112),(118,136),(123,153)],[(169,60),(158,84),(146,109),(134,133),(123,153)]): cv2.polylines(b,[P(*q)],False,16.,8,cv2.LINE_AA,4)
    return np.clip(b,0,255).astype('uint8')
def plain_neck_small(y):                                     # the same on the clip itself, where he is a quarter the size
    x0,y0=880,330; r=cv2.resize(y[y0:y0+190,x0:x0+140],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); n=plain_neck(r); d=cv2.resize(n.astype('float32')-r,(140,190),interpolation=cv2.INTER_AREA); y=y.copy(); y[y0:y0+190,x0:x0+140]=np.clip(y[y0:y0+190,x0:x0+140]+d,0,255).astype('uint8'); return y
def shots(D):
    sys.argv[1]=D; from shut import film,put,cam,ease,plate,region,wide,OPEN,X0,Y0,X1,Y1,F
    def go(n):
        if n=='feast':
            v=clip(); w=film('15a-the-feast')
            for i in range(int(3.7*F)): put(w,plain_neck_small(v[min(71,int(i/F*19.5)//2*2)]))
        if n=='mocker':
            a=[plain_neck(y) for y in np.load(D+'/15-mocker.npy',mmap_mode='r')]; w=film('15b-the-mocker')
            for i in range(int(4*F)): e=ease(i/F/4); put(w,cam(a[there_and_back(len(a),int(i/F*10))],1190-10*e,690+20*e,2340-300*e))
        if n=='wedding':
            a=np.load(D+'/15-wedding.npy',mmap_mode='r'); w=film('15c-the-wedding')
            for i in range(int(6.6*F)): e=ease(i/F/6.6); put(w,cam(a[there_and_back(len(a),8+int(i/F*9))],820+960*e,610+40*e,1500))
        if n=='waiting':                      # "And God waited."  The ark, its door open; a day goes over it, and another
            P=plate(); w=film('15d-waiting'); T=4.4; sky=np.clip((1000-np.arange(1440))/700,0,1)[:,None]
            for i in range(int(T*F)): t=i/F; n1=(.5-.5*np.cos(2*np.pi*(t-.4)/2.1)) if .4<t<4.6 else 0; put(w,cam(P*(1-n1*(.50+.16*sky)),1284,760,2560-150*t))
        if n=='open':                         # "God is patient with us. He gives us time."  Nearer the open door; the gold is within it
            P=region(plate()); H,W=P.shape; m=np.zeros((H,W),'float32'); cv2.fillPoly(m,[np.round((OPEN-[X0,Y0])*2).astype('int32')],1.); m=cv2.GaussianBlur(m,(0,0),3); yy,xx=np.mgrid[0:H,0:W].astype('float32'); c=(OPEN.mean(0)-[X0,Y0])*2
            glow=np.exp(-(((xx-c[0])/330)**2+((yy-c[1]-120)/300)**2)); T=7.3; w=film('15e-the-open-door'); G=np.array([255,196,92],'float32')
            spill=np.exp(-(((xx-c[0])/520)**2+((yy-c[1]-330)/300)**2))*(1-m)
            for i in range(int(T*F)):
                t=i/F; g=ease((t-3.1)/2.6); d=.80; y=np.repeat((P*d)[...,None],3,2); a=((glow*m)*.56+spill*.11)[...,None]*g; y=y+(255-y)*a*G/255*(np.where(m>.5,1,.9)[...,None]); put(w,cam(y,1284-X0,760-55*ease(t/T)-Y0,1300-480*ease(t/T),2))
        w.stdin.close(); w.wait(); print(n)
    return go
if __name__=='__main__':
    c,D=sys.argv[1:3]
    if c=='steady': steady(D)
    elif c=='big': big(D,sys.argv[3])
    else: shots(D)(sys.argv[3])
