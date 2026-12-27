"""Scene 12's close-up, brought to life: python3 knife.py <out.mp4>. Abraham's hand reaches in, slows and trembles over the knife. 5 seconds."""
import sys,subprocess,numpy as np,cv2,stills as s
A=s.art('knife'); P=np.int32([(885,283),(925,243),(990,226),(1060,226),(1095,238),(1112,226),(1145,203),(1170,196),(1235,173),(1260,153),(1290,128),(1344,62),(1344,350),(1230,414),(1195,425),(1165,437),(1125,408),(1106,340),(1100,332),(1060,342),(1035,367),(1015,390),(992,384),(988,360),(998,332),(985,347),(950,349),(910,332),(903,310),(890,300)])
p=np.zeros((s.SH,s.SW),'uint8'); cv2.fillPoly(p,[P],1); m=np.full(p.shape,cv2.GC_BGD,'uint8'); m[cv2.dilate(p,np.ones((13,13),'uint8'))>0]=cv2.GC_PR_BGD; m[p>0]=cv2.GC_PR_FGD; m[cv2.erode(p,np.ones((17,17),'uint8'))>0]=cv2.GC_FGD
cv2.grabCut(A.astype('uint8'),m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); h=((m==1)|(m==3)).astype('uint8'); h=cv2.morphologyEx(h,cv2.MORPH_CLOSE,np.ones((5,5),'uint8')); n,l,st,_=cv2.connectedComponentsWithStats(h); h=(l==1+st[1:,4].argmax()).astype('uint8')
a=cv2.GaussianBlur(h.astype('float32'),(3,3),0); big=cv2.dilate(h,np.ones((15,15),'uint8')); big[368:,:985]=0; B=cv2.inpaint(A.astype('uint8'),big,9,cv2.INPAINT_TELEA).astype('float32'); B[big>0]+=np.random.default_rng(1).normal(0,3,(int(big.sum()),1))
G=cv2.resize(s.art('angel-calls'),(s.SW,s.SH)); src=B.copy(); src[40:395,884:]=G[40:395,184:184+s.SW-884]      # real clouds behind the hand, from the wide picture
z=big.copy(); z[392:]=0; z[330:,:1075]=0; ys,xs=np.nonzero(z); z8=z*255; c=((int(xs.min())+int(xs.max()))//2,(int(ys.min())+int(ys.max()))//2)
pad=lambda q:cv2.copyMakeBorder(np.clip(q,0,255).astype('uint8'),0,0,0,40,cv2.BORDER_REPLICATE); B=cv2.seamlessClone(pad(src),pad(B),cv2.copyMakeBorder(z8,0,0,0,40,cv2.BORDER_CONSTANT,value=0),c,cv2.NORMAL_CLONE)[:,:s.SW]
line=cv2.polylines(B.copy(),[np.int32([(966,373),(985,375),(1004,378),(1024,382),(1042,389),(1052,396)])*4],False,(22,)*3,4,cv2.LINE_AA,2); B=line.astype('float32')
E=5; n=E*48000; q=np.fft.rfftfreq(n,1/48000); w=np.fft.irfft(np.fft.rfft(np.random.default_rng(12).normal(0,1,n))*np.exp(-((q-300)/240)**2),n); w=w/w.std()*.025; np.repeat((w*32767).astype('int16')[:,None],2,1).tofile(sys.argv[1]+'.raw')
v=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-f','s16le','-ar','48000','-ac','2','-i',sys.argv[1]+'.raw','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p','-c:a','aac',sys.argv[1]],stdin=subprocess.PIPE)
for i in range(E*24):
    t=i/24; u=1-(1-min(1,t/2.6))**2.4; sh=min(1,max(0,t-1.6)); k=i//2                     # drawn "on twos", like the old cartoons
    x=6+300*(1-u)+sh*1.8*np.sin(k*2.3); y=-70*(1-u)+sh*1.3*np.sin(k*3.1); M=np.float32([[1,0,x],[0,1,y]])
    aa=cv2.warpAffine(a,M,(s.SW,s.SH))[...,None]; im=B*(1-aa)+cv2.warpAffine(A,M,(s.SW,s.SH),borderMode=cv2.BORDER_REPLICATE)*aa
    v.stdin.write(np.clip(s.move(im,t,0,E,(740,370,1.08),(860,350,1.35)),0,255).astype('uint8').tobytes())
v.stdin.close(); v.wait(); import os; os.remove(sys.argv[1]+'.raw')
