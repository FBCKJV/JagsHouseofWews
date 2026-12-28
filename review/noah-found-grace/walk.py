"""Scene 18A, from Gemini's GIF: python walk.py 18.npy out.mp4 .  Wide as it was drawn, then closer on Noah coming last. Slowed to eight drawings a second."""
import numpy as np,cv2,sys
from gifclip import film
a=np.load(sys.argv[1],mmap_mode='r'); n=len(a); w=film(sys.argv[2]); F=24; D=n/8
def at(s): return a[min(n-1,int(s*8))]
def cam(y,x,yy,wd): h=wd*9/16; return cv2.warpAffine(y,np.array([[1280/wd,0,-x*1280/wd],[0,1280/wd,-yy*1280/wd]]),(1280,720),flags=cv2.INTER_AREA if wd>1400 else cv2.INTER_CUBIC)
i=0
while i/F<D:                                   # the whole line, the camera easing in a little
    e=i/F/D; e=e*e*(3-2*e); wd=2560-240*e; y=cv2.GaussianBlur(at(i/F),(0,0),.7); w.stdin.write(cam(y,60*e,70*e,wd).tobytes()); i+=1
w.stdin.close(); w.wait(); print(sys.argv[2],round(D,2),'s')
