"""Scene 13A: the clip's window melted out of the bookshelves halfway through. This puts the window there from the first frame,
so only the star arrives. python3 scene13_fix.py <clip.mp4> <fixed.mp4>, then give the fixed clip to build.py 13."""
import sys,subprocess,numpy as np,cv2
W,HH=1280,720; src,out=sys.argv[1:3]
V=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','bgr24','-']),'uint8').reshape(-1,HH,W,3)
T1=int(5.2*24); ref=V[T1].astype('float32')
poly=lambda p,s:cv2.GaussianBlur(cv2.fillPoly(np.zeros((HH,W),'float32'),[np.int32(p)],1.),(0,0),s)[...,None]
hole=[(536,106),(777,66),(777,335),(536,338)]; IN=poly(hole,.8); OUT=poly([(498,100),(786,54),(786,352),(498,356)],3)      # the sky, and the sky with its stone frame
star=cv2.dilate((cv2.GaussianBlur(ref.mean(2),(0,0),2)>52).astype('uint8'),np.ones((9,9),'uint8'))
sky=ref.copy(); x0,x1=540,773
for y in range(66,338):
    m=(star[y,x0:x1]==0)&(IN[y,x0:x1,0]>.99); L=ref[y,x0:x1][m]
    if len(L)>12: sky[y,536:777]=np.median(L,0)
sky[66:338,536:777]=cv2.GaussianBlur(sky[66:338,536:777],(0,0),5); sky+=np.random.default_rng(2).normal(0,1.2,(HH,W,1))
g=ref.mean(2); far=(cv2.dilate(star,np.ones((31,31),'uint8'))==0)&(g>sky.mean(2)+9); far[:,:]&=IN[...,0]>.99; sky[far]=ref[far]                                 # keep the little stars
plate=ref*(1-IN)+sky*IN
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{HH}','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-crf','10','-preset','veryfast','-pix_fmt','yuv420p','-c:a','copy',out],stdin=subprocess.PIPE)
for i,f in enumerate(V):
    if i<T1:
        f=f.astype('float32'); q=plate
        if i>=int(3.5*24):
            s=np.clip((cv2.GaussianBlur(f.mean(2),(0,0),.6)-55)/60,0,1)[...,None]*IN; q=q*(1-s)+np.maximum(f,q)*s
        k=OUT*(1-max(0,(i-(T1-5))/5)); f=f*(1-k)+q*k
    p.stdin.write(np.clip(f,0,255).astype('uint8').tobytes())
p.stdin.close(); p.wait()
