"""Adds a camera move to a finished clip, and turns it grey: python3 zoom.py <in.mp4> <out.mp4> "t:x,y,zoom t:x,y,zoom ..." (x, y in the 1280x720 picture)."""
import sys,subprocess,numpy as np,cv2
W,H,F=1280,720,24; src,out,keys=sys.argv[1:4]; K=[(float(k.split(':')[0]),*map(float,k.split(':')[1].split(','))) for k in keys.split()]
rd=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',src,'-map','0:v','-map','1:a','-c:a','copy','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE); i=0
while len(b:=rd.stdout.read(W*H))==W*H:
    t=i/F; i+=1; a=max((k for k in K if k[0]<=t),key=lambda k:k[0]); c=next((k for k in K if k[0]>t),a); u=(t-a[0])/(c[0]-a[0]) if c is not a else 0; u=u*u*(3-2*u); x,y,z=[p+(q-p)*u for p,q in zip(a[1:],c[1:])]
    x=min(W-W/2/z,max(W/2/z,x)); y=min(H-H/2/z,max(H/2/z,y)); wr.stdin.write(cv2.warpAffine(np.frombuffer(b,'uint8').reshape(H,W),np.float32([[z,0,W/2-z*x],[0,z,H/2-z*y]]),(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).tobytes())
wr.stdin.close(); wr.wait()
