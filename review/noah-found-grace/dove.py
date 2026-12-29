"""25, the olive leaf: python dove.py 25.npy out/25-olive-leaf.mp4 . The dove lands and folds its wings (the GIF as it came), then sits breathing while we draw slowly near."""
import sys,cv2,numpy as np
from gifclip import film
a=np.load(sys.argv[1],mmap_mode='r'); w=film(sys.argv[2]); N=int(7*24); rest=list(range(23,30))+list(range(28,23,-1))
for i in range(N):
    k=int(i/24*10); k=k if k<30 else rest[(k-30+6)%len(rest)]; e=np.clip((i/24-1.6)/5.4,0,1); e=e*e*(3-2*e); W=2560-900*e; H=W*9/16; x=300*e+250*e; y=130*e
    x=min(x,2560-W); M=np.float32([[1280/W,0,-x*1280/W],[0,1280/W,-y*1280/W]]); im=cv2.warpAffine(a[k],M,(1280,720),flags=cv2.INTER_AREA if W>1900 else cv2.INTER_LINEAR); w.stdin.write(im.tobytes())
w.stdin.close(); w.wait(); print(sys.argv[2],N/24,'s')
