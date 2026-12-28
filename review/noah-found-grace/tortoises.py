"""Scene 17B, from Gemini's GIF: python tortoises.py 17b.npy out.mp4 .  The ark is held still (Gemini drew a scratch wandering over it), only the tortoises move;
seven drawings a second, the camera easing in on them, then a rest at the end."""
import numpy as np,cv2,sys
from gifclip import film
a=np.load(sys.argv[1],mmap_mode='r'); n=len(a); still=np.median(a[::3],0).astype('float32')
m=np.zeros(still.shape,'float32'); cv2.fillPoly(m,[np.array([(900,1430),(900,1180),(1000,1040),(1560,1040),(1680,1180),(1680,1430)],'int32')],1.); m=cv2.GaussianBlur(m,(0,0),14)
fr=[(still*(1-m)+a[k]*m).astype('uint8') for k in range(n)]
w=film(sys.argv[2]); N=int(24*n/7)+10
for i in range(N):
    e=i/(N-1); e=e*e*(3-2*e); wd=2560-1160*e; x=(1300-wd/2)*e; y=(1440-1395*e*0-wd*9/16)*1.0-60*e; x=max(0,min(2560-wd,x)); y=max(0,min(1440-wd*9/16,y)); q=1280/wd
    w.stdin.write(cv2.warpAffine(cv2.GaussianBlur(fr[min(n-1,int(i*7/24))],(0,0),max(.01,.45*wd/1280-.3)),np.float32([[q,0,-x*q],[0,q,-y*q]]),(1280,720),flags=cv2.INTER_LINEAR).tobytes())
w.stdin.close(); w.wait(); print(sys.argv[2],round(N/24,1),'s')
