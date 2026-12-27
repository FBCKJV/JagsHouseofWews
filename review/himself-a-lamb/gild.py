"""Turns the white light in a clip to gold, everything else grey: python3 gild.py <in.mp4> <out.mp4> "x,y,radius" [strength at start] [at end]."""
import sys,subprocess,numpy as np
W,H,F=1280,720,24; src,out,spot=sys.argv[1:4]; x,y,r=map(float,spot.split(',')); k0,k1=[float(q) for q in (sys.argv[4:6] or (1,1))]
n=float(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',src]).decode().strip(' ,\n'))*F
Y,X=np.mgrid[0:H,0:W].astype('float32'); m0=np.exp(-(np.hypot(X-x,Y-y)/r)**2)[...,None]; WARM,HOT=np.float32([246,182,66]),np.float32([255,240,196])
g=np.linspace(0,1,256,dtype='float32')[:,None]; GOLD=np.clip(g*(WARM*(1-g**5)+HOT*g**5)*1.04,0,255); LIT=np.clip((np.arange(256,dtype='float32')-60)/110,0,1)[:,None]; G=np.arange(256,dtype='float32')[:,None]
rd=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',src,'-map','0:v','-map','1:a','-c:a','copy','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE); i=0
while len(b:=rd.stdout.read(W*H))==W*H:
    p=np.frombuffer(b,'uint8').reshape(H,W); m=m0*LIT[p]*(k0+(k1-k0)*min(1,i/n)); i+=1; wr.stdin.write(np.clip(G[p]*(1-m)+GOLD[p]*m,0,255).astype('uint8').tobytes())
wr.stdin.close(); wr.wait()
