import cv2,numpy as np,json,subprocess as sp
c=cv2.VideoCapture('in/5531.mp4'); fr=[]
while 1:
    ok,x=c.read()
    if not ok: break
    fr.append(x)
G=lambda x:cv2.cvtColor(x,6)
# --- the true wall behind Nicodemus, for scene 8
a=cv2.imread('bg/08_o.png'); art=cv2.imread('art/08.png'); f=cv2.resize(fr[46],(2000,1125),interpolation=cv2.INTER_CUBIC)
o=cv2.SIFT_create(4000); k1,d1=o.detectAndCompute(G(f),None); k2,d2=o.detectAndCompute(G(art),None)
m=[x for x,y in cv2.BFMatcher().knnMatch(d1,d2,k=2) if x.distance<.72*y.distance]
M,inl=cv2.estimateAffinePartial2D(np.float32([k1[x.queryIdx].pt for x in m]),np.float32([k2[x.trainIdx].pt for x in m]),ransacReprojThreshold=4); print(M,inl.sum())
w=cv2.warpAffine(f,M,(2000,1125),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); w=np.repeat(G(w)[...,None],3,2).astype('float32')
bl=lambda x:cv2.GaussianBlur(x,(0,0),22)
ga=bl(a.astype('float32')); gw=bl(w); r=(ga[:,968:985].mean((1,2))+6)/(gw[:,968:985].mean((1,2))+6); l=(ga[:,612:616].mean((1,2))+6)/(gw[:,612:616].mean((1,2))+6)
r=cv2.GaussianBlur(np.clip(r,.7,2.2).astype('float32')[:,None],(1,151),40)[:,0]
bb=lambda x:cv2.GaussianBlur(x.astype('float32').mean(2),(0,0),9)
l=(bb(a)[:,575:596].mean(1)+4)/(bb(w)[:,622:650].mean(1)+4); l=cv2.GaussianBlur(np.clip(l,.8,3).astype('float32')[:,None],(1,151),35)[:,0]
u=np.clip((np.arange(2000)-604)/330.,0,1); u=(u*u*(3-2*u))[None,:]; gn=l[:,None]*(1-u)+r[:,None]*u; print(l[100:700:100],r[100:700:100])
w=np.clip((w+4)*gn[...,None]-4,0,255)
k=np.zeros((1125,2000),'float32'); k[:742,604:966]=1; k=cv2.GaussianBlur(k,(0,0),12)[...,None]; b=a*(1-k)+w*k
cv2.imwrite('bg/08.png',b.astype('uint8'))
# --- scene 7: grey, gold only round Christ, slow push toward Him at "But Jesus knew his heart"
D=json.load(open('voice.json'))['07']['d']; E=.8+D+.75; n=round(E*24); W,H=1280,720
YY,XX=np.mgrid[0:H,0:W].astype('float32'); k=np.exp(-(np.hypot((XX-950)/1.0,(YY-330)/1.12)/265)**3)[...,None]; gold=np.array([.50,.84,1.05],'float32')
ez=lambda t,a,b:(lambda u:u*u*(3-2*u))(min(1,max(0,(t-a)/(b-a))))
wr=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-pix_fmt','yuv420p','-crf','12','st/s07.mp4'],stdin=sp.PIPE); sh=[]
for i in range(n):
    t=i/24; x=fr[min(191,int(i/n*192))]; g=(x.astype('float32')@np.array([.09,.6,.31],'float32'))[...,None]
    dx=-10*ez(i/n,.25,.8); kk=np.roll(k,int(dx),1); s=.80+.18*ez(t,.8+5.7,E); y=g*(1-kk)+np.minimum(g*(1.02+.10*(s-.80)/.18),255)*(1-s*(1-gold))*kk
    z=1+.24*ez(t,.8+5.5,E+.6); w_=W/z; h_=H/z; cx=640+(900-640)*(z-1)/.24*.75; cy=360-10*(z-1)/.24; cx=min(max(cx,w_/2),W-w_/2); cy=min(max(cy,h_/2),H-h_/2)
    y=cv2.warpAffine(y.astype('float32'),np.float32([[z,0,640-cx*z],[0,z,360-cy*z]]),(W,H),flags=cv2.INTER_CUBIC); y=np.clip(y,0,255).astype('uint8'); wr.stdin.write(y.tobytes())
    if i in (30,80,150,n-6): sh.append(cv2.resize(y,(960,540),interpolation=3))
wr.stdin.close(); wr.wait(); cv2.imwrite('st/n7.png',np.vstack([np.hstack(sh[:2]),np.hstack(sh[2:])])); print(E)

a=cv2.imread('art/07.png'); m=cv2.GaussianBlur(cv2.imread('mk/07_christ.png',0),(0,0),1.5).astype('float32')[...,None]/255
d=(G(a).astype('float32')*.52)[...,None]*np.array([.80,.95,1.05]); cv2.imwrite('art/07k.png',np.clip(a*(1-m)+d*m,0,255).astype('uint8')); import shutil; shutil.copy('mk/07_christ.png','mk/07k_christ.png')
