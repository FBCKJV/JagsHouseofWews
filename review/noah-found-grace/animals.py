"""Scene 17A, from Gemini's GIF: python animals.py 17a.npy out.mp4 , or 17a2.npy (its birds fly by themselves; its first drawing gives road.py the bare ground, so keep both side by side) .  Its birds flapped on the spot, so they are lifted off the sky and flown on toward the ark.
First the whole road, then closer on the front of the line. Eight drawings a second."""
import numpy as np,cv2,sys
import pathlib
from gifclip import film
from road import ground,relaid
from herd import Far
a=np.load(sys.argv[1],mmap_mode='r'); n=len(a); X0,Y0,X1,Y1=690,150,1460,560          # the patch of open sky the birds are in
def flown(k,dx,dy):
    y=a[k].astype('float32'); p=y[Y0:Y1,X0:X1].copy(); h,w=p.shape
    Y,X=np.mgrid[0:h,0:w].astype('float32'); Y/=h; X/=w; ok=~(((X*w+X0>1170)&(Y*h+Y0>415))|((X*w+X0>1335)&(Y*h+Y0>335))); A=np.stack([X*0+1,X,Y,X*Y,X*X,Y*Y,Y**3],-1)
    use=ok.copy()                                                           # the bare sky, fitted smoothly; whatever stands off it is a bird
    for _ in range(6):
        c=np.linalg.lstsq(A[use][::7],p[use][::7],rcond=None)[0]; sky=(A@c).astype('float32'); use=ok&(np.abs(p-sky)<7)
    m=((np.abs(p-sky)>9)&ok).astype('uint8'); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3)))
    c,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((23,23)))); m=np.isin(l,[i for i in range(1,c) if 2500<st[i][4]<60000 and st[i][0]>2 and st[i][1]>2]).astype('uint8')
    g=cv2.GaussianBlur; keep=(1-m).astype('float32'); fill=sky+g((p-sky)*keep*ok,(0,0),12)/np.maximum(g(keep*ok,(0,0),12),.05)*(g(keep*ok,(0,0),12)>.05); sky=fill
    soft=g(m.astype('float32'),(0,0),4); y[Y0:Y1,X0:X1]=p*(1-soft)+sky*soft
    ratio=np.where(sky>0,p/sky,1); M=np.float32([[1,0,X0+dx],[0,1,Y0+dy]]); s=(y.shape[1],y.shape[0])
    r=cv2.warpAffine(ratio.astype('float32'),M,s,borderValue=1.); q=cv2.warpAffine(soft,M,s)
    return np.clip(y*(1-q)+y*r*q,0,255).astype('uint8')
if __name__=='__main__':
    w=film(sys.argv[2]); two='17a2' in sys.argv[1]; P=np.load(str(pathlib.Path(sys.argv[1]).parent/'17a2.npy'),mmap_mode='r')[0]; N,E=ground(P)
    far=Far(np.load(str(pathlib.Path(sys.argv[1]).parent/'17a.npy'),mmap_mode='r'),np.load(str(pathlib.Path(sys.argv[1]).parent/'17a2.npy'),mmap_mode='r')) if two else None
    fr=[relaid(a[k] if two else flown(k,k*13.,-k*2.2),P,*(far.on(N,E,k,n) if two else (N,E))) for k in range(n)]
    if len(sys.argv)>3: cv2.imwrite(sys.argv[3],np.vstack([np.hstack([cv2.resize(fr[r*5+c][760:1030,2060:2560],None,fx=.76,fy=.76,interpolation=3) for c in range(5)]) for r in range(6)]))      # every drawing of the far road, to look over
    for shot in 'WC':
        for i in range(n*3):
            y=fr[i//3]; e=i/(n*3)
            if shot=='C': wd,x,t=(1500,880+110*e,500.) if not two else (1500,700+130*e,585.); y=cv2.warpAffine(y,np.float32([[1280/wd,0,-x*1280/wd],[0,1280/wd,-t*1280/wd]]),(1280,720),flags=cv2.INTER_CUBIC)
            else: y=cv2.resize(y,(1280,720),interpolation=cv2.INTER_AREA)
            w.stdin.write(y.tobytes())
    w.stdin.close(); w.wait(); print(sys.argv[2],n/4,'s')
