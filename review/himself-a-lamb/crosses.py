"""Scene 16's second picture, brought to life: python3 crosses.py <out.mp4>. Clouds drift, the gold light grows behind the middle cross, slow move in. 10 seconds."""
import sys,subprocess,numpy as np,cv2,stills as s
A=cv2.resize(s.art('crosses'),(s.SW,s.SH),interpolation=cv2.INTER_CUBIC); k=s.sky(s.art('mountain')); b=np.zeros((s.SH,s.SW),'uint8'); b[136:236,594:746]=1
c=((A[...,0]<62)&(b>0)).astype('uint8'); c=cv2.morphologyEx(c,cv2.MORPH_CLOSE,np.ones((3,3),'uint8')); clean=cv2.inpaint(np.clip(A,0,255).astype('uint8'),cv2.dilate(c,np.ones((7,7),'uint8')),7,cv2.INPAINT_TELEA).astype('float32'); fix=cv2.GaussianBlur((np.clip((118-A[...,0])/70,0,1)*cv2.dilate(c,np.ones((5,5),'uint8'))).astype('float32'),(3,3),0)[...,None]
fill=cv2.inpaint(np.clip(cv2.resize(clean,(s.SW//2,s.SH//2)),0,255).astype('uint8'),(cv2.resize(k[...,0],(s.SW//2,s.SH//2))<.98).astype('uint8'),5,cv2.INPAINT_TELEA); fill=cv2.resize(fill,(s.SW,s.SH)).astype('float32'); S=clean*k+fill*(1-k)
E=10; far=np.clip(np.abs(s.XX-670)/420,0,1)**.8                      # clouds part: still in the middle, drifting outward at the sides
n=E*48000; r=np.random.default_rng(16); f=np.fft.rfft(r.normal(0,1,n)); q=np.fft.rfftfreq(n,1/48000); w=np.fft.irfft(f*np.exp(-((q-300)/240)**2),n); t=np.arange(n)/48000; w=w/w.std()*.03*(.65+.35*np.sin(t*.9)); np.repeat((w*32767).astype('int16')[:,None],2,1).tofile(sys.argv[1]+'.raw')
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-f','s16le','-ar','48000','-ac','2','-i',sys.argv[1]+'.raw','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p','-c:a','aac',sys.argv[1]],stdin=subprocess.PIPE)
for i in range(E*24):
    t=i/24; g=s.ramp(t,.5,7.5); d=np.sign(s.XX-670)*far*t*5; sk=cv2.remap(S,s.XX-d,s.YY,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    im=sk*k+A*(1-k); im=s.gild(im,668,205,250+120*g,.55+.45*g); im=s.light(im,s.glow(668,190,130+130*g+6*np.sin(t*1.4),.35+.55*g)*(k+(1-k)*.35)); im=im*(1-fix)+16*fix
    p.stdin.write(np.clip(s.move(im,t,0,E,(672,378,1.0),(670,250,1.55)),0,255).astype('uint8').tobytes())
p.stdin.close(); p.wait(); import os; os.remove(sys.argv[1]+'.raw')
