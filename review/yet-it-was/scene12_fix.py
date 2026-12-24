"""Scene 12: one man in the crowd came out looking like Herod. His crown becomes a plain headcloth and his fur collar plain grey.
python3 scene12_fix.py <clip.mp4> <fixed.mp4>, then give the fixed clip to build.py 12."""
import sys,subprocess,numpy as np,cv2
W,HH,F0=1280,720,63                    # F0: clip frame that key frame 0 stands for
# key frame: crown band, bottom left and bottom right corners
K={14:(1236,408,1290,421),24:(1173.7,409,1227.4,421.7),34:(1114.7,403,1168,416),44:(1054,410.5,1107.4,423),54:(995,407,1048.5,419),64:(940,403,993,416),74:(889,409.5,938.6,420.6),84:(840,406.5,890,414.7),94:(797,405,845,414),104:(757,405,805.5,414),114:(739,400,786.7,405.3),124:(735,396,783,403.5),134:(732,395.3,784,403),144:(743.5,385,795,411),154:(749,384,801,408),164:(743.6,384,796.5,408),174:(740,384,793,410)}
KS=sorted(K)
def track(G):
    pad=lambda g:cv2.copyMakeBorder(g,0,0,0,160,cv2.BORDER_REPLICATE); G=[pad(g) for g in G]; out={}
    def shift(k,i,gx,gy):
        a=K[k]; x0,y0,x1,y1=int(a[0]-8),int(a[1]-22),int(a[2]+4),int(a[3]+45); 
        if x1>W: x1=W
        t=G[F0+k][y0:y1,x0:x1]; R=9; X,Y=int(round(x0+gx)),int(round(y0+gy)); s=G[F0+i][Y-R:Y+R+t.shape[0],X-R:X+R+t.shape[1]]
        r=cv2.matchTemplate(s,t,cv2.TM_CCOEFF_NORMED); _,m,_,(px,py)=cv2.minMaxLoc(r); return X+px-R-x0,Y+py-R-y0,m
    for i in range(8,len(G)-F0):
        a=max([k for k in KS if k<=i],default=KS[0]); b=min([k for k in KS if k>=i],default=KS[-1]); A,B=np.array(K[a],float),np.array(K[b],float)
        w=0 if a==b else (i-a)/(b-a); g=A+(B-A)*w if a!=b else A+np.array([6.2,0,6.2,0])*max(0,a-i)
        res=0
        for k,q,wt in ((a,A,1-w),(b,B,w)):
            if wt>0: d=g-q; sx,sy,m=shift(k,i,d[0],(d[1]+d[3])/2); res=res+wt*(q+np.array([sx,sy,sx,sy])); 
        out[i]=res
    ks=sorted(out); M=np.array([out[k] for k in ks]); M2=np.pad(M,((2,2),(0,0)),'edge'); M=sum(M2[j:len(M2)-4+j]*c for j,c in enumerate((.06,.24,.4,.24,.06))); return dict(zip(ks,M))
CAP=[(-.05,-.03),(-.11,.14),(-.08,.32),(.02,.47),(.2,.56),(.42,.59),(.66,.56),(.88,.48),(1.06,.33),(1.12,.13),(1.04,-.03),(.8,-.075),(.5,-.09),(.2,-.075)]
def smooth(p,n=12,closed=True):
    p=np.array(p); N=len(p); q=[]
    for i in range(N if closed else N-1):
        a,b,c,d=(p[(i-1)%N],p[i],p[(i+1)%N],p[(i+2)%N]) if closed else (p[max(i-1,0)],p[i],p[i+1],p[min(i+2,N-1)])
        for u in np.linspace(0,1,n,endpoint=False): q.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(q+([] if closed else [p[-1]]))
CAPS=smooth(CAP); FOLDS=[smooth(f,10,False) for f in ([(-.09,.10),(.25,.055),(.65,.06),(1.07,.10)],[(-.02,.40),(.3,.27),(.7,.2),(1.05,.21)],[(.2,.55),(.48,.42),(.8,.34),(1.02,.31)])]
def fix(im,p,i):
    x0,y0,x1,y1=p; e=np.array([x1-x0,y1-y0]); n=np.array([e[1],-e[0]]); o=np.array([x0,y0]); at=lambda q:o+q[:,:1]*e+q[:,1:]*n
    a,b,c,d=max(0,int(x0-16)),int(min(y0,y1)+30),min(W,int(x1+np.interp(i,[124,134,144,154,164,176],[27,14,-1,-6,-2,1]))),int(max(y0,y1)+90)       # collar: light fur with dark spots
    if c-a>8:
        r=im[b:d,a:c]; g=r.mean(2); xs=(np.arange(a,c)-x0)/(x1-x0); jaw=y0+(y1-y0)*xs+(lambda w:np.interp(xs,[0,.4,.52,.64,1.],[58,55,46,35,29])*(1-w)+np.interp(xs,[0,.2,.4,.62,1.],[56,48,41,35,29])*w)(np.interp(i,[66,78,116,122],[0,1,1,0]))      # never above the jaw and hair
        m=((g>.88*np.percentile(g,97 if x1<W-20 else 90))&(np.arange(b,d)[:,None]>jaw)).astype('uint8'); m=cv2.morphologyEx(cv2.copyMakeBorder(m,12,12,12,12,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))[12:-12,12:-12]
        N,L,st,_=cv2.connectedComponentsWithStats(m); keep=np.zeros_like(m)
        for j in range(1,N):
            if st[j,4]>60 and (i<134 or st[j,0]<c-a-22): keep[L==j]=1
        keep=cv2.dilate(keep,np.ones((3,3),'uint8'),iterations=2); keep=keep*(np.arange(b,d)[:,None]>jaw-1).astype('uint8'); k=cv2.GaussianBlur(keep.astype('float32'),(0,0),.7)[...,None]
        inn=cv2.GaussianBlur(cv2.erode(keep,np.ones((3,3),'uint8'),iterations=4).astype('float32'),(0,0),1.)[...,None]      # spots go, outline stays
        flat=cv2.morphologyEx(r.astype('uint8'),cv2.MORPH_CLOSE,np.ones((9,9),'uint8')).astype('float32'); v=r*(1-inn)+flat*inn; v=np.where(v>70,70+(v-70)*.2,v); im[b:d,a:c]=r*(1-k)+v*k
    S=4; X0,Y0=int(x0-30),int(min(y0,y1)-60); w,h=130,130; q=lambda z:np.int32((at(z)-[X0,Y0]+.5)*S*8); c=np.zeros((h*S,w*S),'float32'); al=np.zeros((h*S,w*S),'uint8')
    cv2.fillPoly(al,[q(CAPS)],255,cv2.LINE_AA,3); cv2.polylines(al,[q(CAPS)],True,255,7,cv2.LINE_AA,3)
    yy,xx=np.mgrid[0:h*S,0:w*S]/S; z=((xx+X0-x0)*e[0]+(yy+Y0-y0)*e[1])/(e@e); c[:]=128-34*np.clip(z,0,1)
    for f in FOLDS: cv2.polylines(c,[q(f)],False,52.,5,cv2.LINE_AA,3)
    cv2.polylines(c,[q(CAPS)],True,22.,8,cv2.LINE_AA,3)
    c=cv2.GaussianBlur(cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA),(0,0),.5); al=cv2.resize(al,(w,h),interpolation=cv2.INTER_AREA).astype('float32')/255
    xe=min(W,X0+w); s=(slice(Y0,Y0+h),slice(X0,xe)); al=al[:,:xe-X0,None]; im[s]=im[s]*(1-al)+c[:,:xe-X0,None]*al
if __name__=='__main__':
    src,out=sys.argv[1:3]; V=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','bgr24','-']),'uint8').reshape(-1,HH,W,3); T=track([f.mean(2).astype('uint8') for f in V])
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{HH}','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-crf','10','-preset','veryfast','-pix_fmt','yuv420p','-c:a','copy',out],stdin=subprocess.PIPE)
    for i,f in enumerate(V):
        f=f.astype('float32')
        if i-F0 in T and T[i-F0][0]<W+10: fix(f,T[i-F0],i-F0)
        p.stdin.write(f.clip(0,255).astype('uint8').tobytes())
    p.stdin.close(); p.wait()
