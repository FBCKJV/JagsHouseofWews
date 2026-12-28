"""Scene 17B, from Gemini's GIF: python tortoises.py 17b.npy out.mp4 .  The ark is held still (Gemini drew a scratch wandering over it), only the tortoises move;
seven drawings a second, the camera easing in on them, then a rest at the end."""
import numpy as np,cv2,sys
from gifclip import film
a=np.load(sys.argv[1],mmap_mode='r'); n=len(a); still=np.median(a[::3],0).astype('float32')
bare=np.median(a[21::2],0).astype('float32'); g=np.clip((np.arange(1440)-1262)/16,0,1)[:,None]; still=(still*(1-g)+bare*g).astype('float32')   # the ground once they have left it
def live(k):                                   # the part of the drawing that is really the tortoises: it climbs with them
    y0=1040-6*k; y1=1430-5*k; m=np.zeros(still.shape,'float32')
    cv2.fillPoly(m,[np.array([(900,y1),(900,1140),(1060,y0),(1500,y0),(1680,1140),(1680,y1)],'int32')],1.); return cv2.GaussianBlur(m,(0,0),10)
fr=[]
for k in range(n): m=live(k); fr.append((still*(1-m)+a[k]*m).astype('uint8'))
if len(sys.argv)>3: cv2.imwrite(sys.argv[3],np.vstack([np.hstack([cv2.resize(fr[r*6+c][840:1440,840:1740],(360,240),interpolation=cv2.INTER_AREA) for c in range(6)]) for r in range(5)]))
w=film(sys.argv[2]); N=int(24*n/7)+10
for i in range(N):
    e=i/(N-1); e=e*e*(3-2*e); wd=2560-1160*e; x=(1300-wd/2)*e; y=1440-wd*9/16-60*e; x=max(0,min(2560-wd,x)); y=max(0,min(1440-wd*9/16,y)); q=1280/wd
    w.stdin.write(cv2.warpAffine(cv2.GaussianBlur(fr[min(n-1,int(i*7/24))],(0,0),max(.01,.45*wd/1280-.3)),np.float32([[q,0,-x*q],[0,q,-y*q]]),(1280,720),flags=cv2.INTER_LINEAR).tobytes())
w.stdin.close(); w.wait(); print(sys.argv[2],round(N/24,1),'s')
