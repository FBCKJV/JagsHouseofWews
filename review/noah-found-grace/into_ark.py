"""Scene 17C, from Gemini's GIF: python into_ark.py 17c.npy out.mp4 .  The elephants stopped at the threshold, so the dark of the ark closes over them as they go in.
The ark is held still, 6.5 drawings a second, the camera easing toward the door."""
import numpy as np,cv2,sys
from gifclip import film
a=np.load(sys.argv[1],mmap_mode='r'); n=len(a); still=np.median(a[::3],0).astype('float32')
def area(p,f): m=np.zeros(still.shape,'float32'); cv2.fillPoly(m,[np.array(p,'int32')],1.); return cv2.GaussianBlur(m,(0,0),f)
m=area([(1090,480),(1490,480),(1490,820),(1760,1180),(1760,1436),(860,1436),(860,1180),(1090,820)],10)
door=area([(1146,552),(1424,590),(1428,905),(1138,905)],5)*np.clip((905-np.arange(1440))/110,0,1)[:,None]
w=film(sys.argv[2]); N=int(24*n/6.5)
for i in range(N):
    k=min(n-1,int(i*6.5/24)); e=i/(N-1); y=still*(1-m)+a[k]*m; d=np.clip((e-.35)/.6,0,1); d=d*d*(3-2*d)
    y=y*(1-door*d*.92)
    e=e*e*(3-2*e); wd=2560-900*e; q=1280/wd; x=(1290-wd/2)*e; t=max(0,(1440-wd*9/16)*.97)
    w.stdin.write(cv2.warpAffine(cv2.GaussianBlur(y,(0,0),max(.01,.45*wd/1280-.3)),np.float32([[q,0,-x*q],[0,q,-t*q]]),(1280,720)).clip(0,255).astype('uint8').tobytes())
w.stdin.close(); w.wait(); print(sys.argv[2],round(N/24,1),'s')
