"""Scene 17D, from Gemini's GIF: python sevens.py 17d.npy out.mp4 .  Seven clean beasts going in by twos and the lamb last. 0-5.4 s all seven, drawing near (through "by sevens"); then the lamb ("Remember that").
The ark is held still; four drawings a second, then three."""
import numpy as np,cv2,sys
from gifclip import film
a=np.load(sys.argv[1],mmap_mode='r'); still=np.median(a[::3],0).astype('float32'); m=np.zeros(still.shape,'float32')
cv2.fillPoly(m,[np.array(p,'int32') for p in ([(1110,530),(1450,530),(1450,820),(1860,1300),(1500,1330),(1500,1430),(1060,1430),(1060,1330),(700,1300),(1090,820)],)],1.); m=cv2.GaussianBlur(m,(0,0),10)
w=film(sys.argv[2]); CUT=5.4; END=9.3
for i in range(int(END*24)):
    t=i/24
    if t<CUT: k=int(t*4.2); e=t/CUT; wd=2560-520*e; cx=1280; cy=720+150*e
    else: k=min(29,17+int((t-CUT)*3.3)); e=(t-CUT)/(END-CUT); wd=1330-90*e; cx=1280; cy=1062-95*e
    h=wd*9/16; q=1280/wd; x=np.clip(cx-wd/2,0,2560-wd); y=np.clip(cy-h/2,0,1440-h); im=still*(1-m)+a[k]*m
    w.stdin.write(cv2.warpAffine(cv2.GaussianBlur(im,(0,0),max(.01,.45*wd/1280-.3)),np.float32([[q,0,-x*q],[0,q,-y*q]]),(1280,720)).clip(0,255).astype('uint8').tobytes())
w.stdin.close(); w.wait(); print(sys.argv[2],END,'s')
