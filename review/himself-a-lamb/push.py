"""Scene 8: clip 8, its second half slowed, its last still moment played back and forth, only its clean wind kept (a man hums near the end), with a slow push toward Abraham.
python push.py <clip.mp4> <out.mp4>"""
import sys,subprocess,cv2,numpy as np
c=cv2.VideoCapture(sys.argv[1]); F=[]
while True:
    ok,f=c.read()
    if not ok: break
    F.append(f)
n=len(F); at=lambda t:min(n-1,int(t*24)); a=at(4.6)
seq=[float(i) for i in range(a)]+list(np.arange(a,n-1,.7))
lo=n-30; k=n-1.; d=-1
while len(seq)<24*15:
    seq.append(k); k+=.5*d
    if k<=lo or k>=n-1: d=-d
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-i',sys.argv[1],'-filter_complex','[1:a]atrim=1.5:4.9,asetpts=PTS-STARTPTS,asplit[a][b];[b]areverse[r];[a][r]concat=n=2:v=0:a=1,aresample=48000,aloop=2:size=326400[w]','-map','0:v','-map','[w]','-t','15','-crf','12','-preset','fast','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
for i,s in enumerate(seq):
    f=F[int(round(s))]; u=np.clip((i-a)/(len(seq)-a),0,1); z=1+.32*(u*u*(3-2*u)); w,h=1280/z,720/z
    x=np.clip(430-w*430/1280,0,1280-w); y=np.clip(250-h*250/720,0,720-h)
    M=np.float32([[z,0,-x*z],[0,z,-y*z]]); p.stdin.write(cv2.warpAffine(f,M,(1280,720),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).tobytes())
p.stdin.close(); p.wait()
