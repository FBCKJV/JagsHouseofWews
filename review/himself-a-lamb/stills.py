"""Brings the Gemini still pictures to life and sets them to the voice: python3 stills.py <scene> <out.mp4 | out.png for a contact sheet>
Needs opencv-python-headless. Each scene is a function(t, end) -> 1280x720 float picture; t is film seconds, V(n) the start of line n."""
import sys,json,subprocess,pathlib,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFilter
from card import card,W,HH
from build import label
H=pathlib.Path(__file__).parent; F=24; F6,F7=str(H/'crimson-pro-600.ttf'),str(H/'crimson-pro-700.ttf')
def art(n): return cv2.cvtColor(cv2.imread(str(H/'sheets/art'/f'{n}.jpg'),0),cv2.COLOR_GRAY2RGB).astype('float32')
SW,SH=1344,756; YY,XX=np.mgrid[0:SH,0:SW].astype('float32')
ease=lambda x:(lambda u:u*u*(3-2*u))(min(1,max(0,x)))
ramp=lambda t,a,b:ease((t-a)/(b-a))
def sky(im):
    """1 above the skyline, 0 below: in each column, down to the first hard edge."""
    g=cv2.GaussianBlur(cv2.medianBlur(im[...,0].astype('uint8'),7),(1,5),0).astype('float32'); d=np.abs(g[8:]-g[:-8])>13; d[:12]=False
    top=np.where(d.any(0),d.argmax(0)+2,SH).astype('float32'); top=cv2.morphologyEx(top[None],cv2.MORPH_OPEN,np.ones((1,13),'uint8'))[0]; return cv2.GaussianBlur((YY<top[None]-3).astype('float32'),(5,5),0)[...,None]
def cam(im,x,y,z):
    """Show the picture around source point x,y at zoom z (1 = all of it)."""
    s=W/SW*z; hw,hh=SW/2/z,SH/2/z; x=min(SW-hw,max(hw,x)); y=min(SH-hh,max(hh,y))
    return cv2.warpAffine(im,np.float32([[s,0,W/2-s*x],[0,s,HH/2-s*y]]),(W,HH),flags=cv2.INTER_LINEAR if z>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
def move(im,t,a,b,p,q): u=ramp(t,a,b); return cam(im,*[p[i]+(q[i]-p[i])*u for i in range(3)])
WARM,HOT=np.float32([246,182,66]),np.float32([255,240,196])
def glow(x,y,r,k=1.):
    """Soft gold light with no edge."""
    d=np.hypot(XX-x,(YY-y)*1.05)/r; m=np.exp(-d*d*2.6)[...,None]; c=np.exp(-d*d*16)[...,None]; return k*(m*WARM*.85+c*HOT*.7)
def light(im,add): return 255-(255-im)*(1-np.clip(add,0,255)/255)
def gild(im,x,y,r,k):
    """Turn white light that is already in the picture to gold, strongest near x,y; dark things stay dark."""
    m=(k*np.exp(-(np.hypot(XX-x,YY-y)/r)**2))[...,None]*np.clip((im-60)/110,0,1); return im*(1-m)+im/255*(WARM*(1-(im/255)**5)+HOT*(im/255)**5)*1.04*m
def starfield(n,seed,mask):
    r=np.random.default_rng(seed); S=[]
    while len(S)<n:
        x,y=r.uniform(8,SW-8),r.uniform(8,540)
        if mask[int(y),int(x),0]>.98 and mask[min(SH-1,int(y)+9),int(x),0]>.9: S.append((x,y,r.choice([1.1,1.5,2.1,3.0],p=[.45,.3,.18,.07]),r.uniform(0,6.3),r.uniform(1.5,4)))
    return S
def stars(S,t,shown):
    a=np.zeros((SH,SW),'float32')
    for i,(x,y,s,ph,sp) in enumerate(S):
        k=min(1,max(0,shown*len(S)-i))*(.72+.28*np.sin(ph+t*sp))
        if k<=0: continue
        X,Y=int(x),int(y); R=int(s*5)+2; y0,y1,x0,x1=max(0,Y-R),min(SH,Y+R+1),max(0,X-R),min(SW,X+R+1); dx,dy=XX[y0:y1,x0:x1]-x,YY[y0:y1,x0:x1]-y; v=np.exp(-(dx*dx+dy*dy)/(s*s))
        if s>2.5: v=v+.55*np.exp(-np.abs(dx)/3-np.abs(dy)*1.6)+.55*np.exp(-np.abs(dy)/3-np.abs(dx)*1.6)
        a[y0:y1,x0:x1]=np.maximum(a[y0:y1,x0:x1],v*k*245)
    return a[...,None]
def blink(im,t,eyes):
    """eyes: (x, y, half width, half height, [times])."""
    for x,y,rx,ry,T in eyes:
        if any(b<=t<b+.17 for b in T):
            c=float(np.median(im[y+ry+3:y+ry+6,x-4:x+5])); im=im.copy(); cv2.ellipse(im,(x,y),(rx,ry),0,0,360,(c,)*3,-1,cv2.LINE_AA); cv2.ellipse(im,(x,y+2),(rx,ry//2),0,10,170,(22,)*3,2,cv2.LINE_AA)
    return im
S0={}; V=lambda n:S0['v'][n]
def s01(t,E):
    M=art('mountain') if 'M' not in S0 else S0['M']
    if 'M' not in S0: S0.update(M=M,k=sky(M)); S0['s']=starfield(150,3,S0['k'])
    k=S0['k']; g=ramp(t,3.0,6.2); a=stars(S0['s'],t,.55+.45*ramp(t,0,4))*k+glow(655,214,150+18*np.sin(t*1.3),g)*(k+(1-k)*.38)
    return move(light(M*(.8+.2*ramp(t,0,2)),a),t,0,E,(672,400,1.0),(660,330,1.16))
def s20(t,E):
    s01(0,1); M,k=S0['M'],S0['k']; g=.35+.65*ramp(t,.5,V(1)+1)
    a=stars(S0['s'],t,1)*k+glow(655,205,190+330*g+16*np.sin(t*1.2),.95)*(k+(1-k)*.42); return move(light(M,a),t,0,E,(660,330,1.16),(672,378,1.0))
def s04(t,E):
    if 'M' not in S0: S0['M']=art('stars'); S0['k']=sky(S0['M']); S0['s']=starfield(620,8,S0['k'])
    n=.02+.13*ramp(t,.6,V(1))+.85*ramp(t,V(1),V(2)+2); return move(light(S0['M'],stars(S0['s'],t,n)*S0['k']),t,0,E,(560,330,1.32),(672,378,1.0))
def s05(t,E):
    if 'M' not in S0: S0['M']=art('hagar-ishmael')
    v=V(0); im=blink(S0['M'],t,[(346,223,14,13,[1.7,5.2]),(384,223,14,13,[1.7,5.2]),(698,174,12,12,[3.2,3.5,7.0]),(732,173,12,12,[3.2,3.5,7.0]),(974,215,12,17,[v+6.6,v+10.6]),(1008,215,12,17,[v+6.6,v+10.6]),(1146,450,13,16,[v+8.2,v+8.5]),(1179,455,13,16,[v+8.2,v+8.5])])
    if t<v+3.4: return move(im,t,0,v+3.4,(672,378,1.0),(520,330,1.28))      # Sarah and Abram
    return move(im,t,v+3.4,v+7.6,(520,330,1.28),(1040,380,1.24)) if t<v+7.6 else move(im,t,v+7.6,E,(1040,380,1.24),(1060,372,1.30))
def s09(t,E):
    if 'M' not in S0: S0['M']=art('third-day')
    im=blink(S0['M'],t,[(462,244,11,13,[1.4,V(1)+.3]),(494,244,11,13,[1.4,V(1)+.3]),(654,231,11,14,[2.3,V(1)+1.6]),(683,231,11,14,[2.3,V(1)+1.6])])
    k=ramp(t,V(1)+.8,E-1)*.42; im=light(im,np.exp(-((XX-1060)/230)**2-((YY-330)/130)**2)[...,None]*255*k)
    return move(im,t,0,V(1),(640,390,1.0),(600,370,1.1)) if t<V(1) else move(im,t,V(1),E,(620,370,1.1),(1064,372,2.05))
def s14(t,E):
    if 'M' not in S0:
        M,T=art('mountain'),art('temple'); d=cv2.GaussianBlur(np.abs(T-M)[...,0],(7,7),0); m=((d>13)&(XX>520)&(XX<806)&(YY>92)&(YY<262)).astype('uint8'); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25),'uint8')); n,l,st,_=cv2.connectedComponentsWithStats(m); m=(l==1+st[1:,4].argmax()).astype('float32')
        S0.update(M=M,T=T,a=cv2.GaussianBlur(m,(3,3),0),k=sky(M)); S0['s']=starfield(130,5,S0['k'])
    u=ramp(t,V(1)-1.9,V(1)-.2)*.24+ramp(t,E-5.3,E-1.9)*.76; dy=170*(1-u); q=np.float32([[1,0,0],[0,1,dy]]); T=cv2.warpAffine(S0['T'],q,(SW,SH)); a=(cv2.warpAffine(S0['a'],q,(SW,SH))*S0['a'])[...,None]
    im=light(S0['M'],stars(S0['s'],t,1)*S0['k']*(1-S0['a'][...,None])); im=im*(1-a)+T*a
    if u>.985: b=ramp(u,.985,1); im=im*(1-b)+light(S0['T'],stars(S0['s'],t,1)*S0['k']*(1-S0['a'][...,None]))*b
    sh=(0<u<1)*.8; return move(im,t,0,E,(672+sh*np.sin(t*47),378,1.0),(665+sh*np.sin(t*47),260,1.38))
def s15(t,E):
    if 'M' not in S0:
        B=art('bird')[190:545,505:835]; g=B[...,0]; m=(np.abs(cv2.medianBlur(g.astype('uint8'),3).astype('float32')-74)>14).astype('uint8'); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),'uint8')); f=m.copy(); C,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); f[:]=0; cv2.drawContours(f,[max(C,key=cv2.contourArea)],-1,1,-1)
        w=np.zeros(g.shape,'uint8'); cv2.fillPoly(w,[np.int32([(0,0),(252,0),(252,138),(205,186),(150,238),(100,262),(0,232)])],1)
        S0.update(M=art('table'),B=B,a=f.astype('float32'),w=w.astype('float32'))
    v=V(0); im=S0['M']; P=[(0,(672,378,1.0)),(v+3.0,(672,400,1.08)),(v+4.0,(330,520,1.6)),(v+5.7,(330,520,1.68)),(v+6.6,(672,520,1.6)),(v+7.9,(672,520,1.68)),(v+8.7,(1050,520,1.6)),(v+11.4,(1050,520,1.68)),(v+12.8,(672,378,1.0)),(E+1,(672,378,1.0))]
    i=max(k for k in range(len(P)-1) if P[k][0]<=t); b0=v+12.0; out=None
    if t>b0:                                       # the living bird flies across and away
        u=(t-b0)/(E-.5-b0); fl=.5+.5*np.cos(t*15); B,A,w=S0['B'],S0['a'],S0['w']; py=235.; sc=.30+.95*fl; q=np.float32([[1,0,0],[0,sc,py*(1-sc)]]); wa=cv2.warpAffine(A*w,q,(330,355)); wb=cv2.warpAffine(B,q,(330,355)); ba=A*(1-w)
        la=np.maximum(ba,wa); lc=B*ba[...,None]+wb*(wa*(1-ba))[...,None]
        s=.62+.5*u; x=-120+1640*u; y=560-600*u+16*np.sin(t*15); q=np.float32([[s,0,x-165*s],[0,s,y-200*s]]); la=cv2.warpAffine(la,q,(SW,SH))[...,None]; lc=cv2.warpAffine(lc,q,(SW,SH)); im=im*(1-la)+lc
    return move(im,t,P[i][0],P[i+1][0],P[i][1],P[i+1][1])
def s17(t,E):
    if 'M' not in S0: S0['M']=art('tomb')
    g=ramp(t,V(0)+1.2,V(0)+3.6); im=S0['M']*(.62+.38*g); d=np.exp(-((XX-485)/150)**2-((YY-450)/190)**2)[...,None]
    im=gild(im*(1+.22*g*d),490,470,330,.35+.65*g); return move(light(im,glow(488,440,330+14*np.sin(t*1.4),.62*g)),t,0,E,(672,378,1.0),(560,410,1.3))
def s18(t,E):                                      # the Lamb on mount Sion; joined after clip 18A
    if 'M' not in S0: S0['M']=art('sion')
    g=ramp(t,0,2.5); im=S0['M']; f=np.clip((im-22)/30,0,1); return move(light(gild(im,668,165,330,.75+.25*g),glow(668,160,250+90*g,.5)*f*np.clip((262-YY)/50,.12,1)[...,None]),t,0,E,(672,470,1.18),(672,378,1.0))
def s19(t,E):
    if 'M' not in S0: S0['M']=art('nations')
    im=gild(S0['M'],676,165,520,1.); f=np.clip((im-60)/120,0,1)*np.clip((430-YY)/120,0,1)[...,None]; return move(light(im,glow(676,165,300+14*np.sin(t*1.3),.45)*f),t,0,E,(480,600,1.75),(672,378,1.0))
#        start: when the voice comes in; tail: picture after the last word; labels (text, x, y, from, to)
PLAN={'01':dict(start=1.6,tail=2.2,gold=1),'04':dict(start=1.4,tail=3.4),'05':dict(start=.9,tail=1.6),'09':dict(start=3.4,tail=2.2),'14':dict(start=1.6,tail=5.6),
 '15':dict(start=1.0,tail=2.6,labels=lambda v:[('Cedar',442,535,v+4.0,v+5.6),('Scarlet',640,535,v+6.5,v+7.8),('Hyssop',850,535,v+8.6,v+11.2)]),'17':dict(start=1.2,tail=3.2,gold=1),'19':dict(start=1.2,tail=2.4,gold=1),'20':dict(start=4.2,tail=4.2,gold=1,iris=1)}
if __name__=='__main__':
    sid,out=sys.argv[1:3]; p=PLAN[sid]; S=next(s for s in json.load(open(H/'timing.json'))['shots'] if s['id']==sid); segs=S['segs']; A0=segs[0]['a']; st=p['start']; S0['v']=[st+g['a']-A0 for g in segs]; END=round((st+segs[-1]['b']-A0+p['tail'])*F)/F; scene=globals()['s'+sid]
    C=[[st+g['a']-A0-.3,st+g['b']-A0+.35,card(g['q'],g['ref'],F6,F7)] for g in segs if g.get('ref')]
    for a,b in zip(C,C[1:]):
        if b[0]-a[1]<1.2: a[1]=b[0]
    LAB=[(label(q[0],F7,q[1],q[2]),q[3],q[4]) for q in (p['labels'](S0['v'][0]) if 'labels' in p else ())]
    gate=Image.new('L',(W,HH),255); ImageDraw.Draw(gate).rounded_rectangle((16,10,W-16,HH-10),105,fill=0); gate=np.asarray(gate.filter(ImageFilter.GaussianBlur(13))).astype('float32')[...,None]/255
    rng=np.random.default_rng(int(sid)); y,x=np.mgrid[0:HH,0:W]; rad=np.hypot(x-W/2,y-HH*.3)[...,None]; TONE=np.float32([1.02,.997,.90]); GR=[rng.normal(0,3.2,(HH,W,1)).astype('float32') for _ in range(9)]
    cuts=sorted({0,END,*[c for q in C for c in q[:2]]})
    def frame(i):
        t=i/F; c=next((q for q in C if q[0]<=t<q[1]),None)
        if c: im=np.roll(c[2]+GR[i%9]+4*np.sin(i*1.7),int(rng.integers(0,2)),0)
        else:
            im=np.clip(scene(t,END),0,255); im=im*TONE+GR[i%9]+1.5*np.sin(i*1.7)
            for g,u,v in LAB:
                if u<t<v+.3: q=g[...,3:]/255*min(1,(t-u)/.3,(v+.3-t)/.3); im=im*(1-q)+g[...,:3]*q
            im=im*(1-gate)+np.float32([14,11,7])*gate
        a=max(k for k in cuts if k<=t); b=min(k for k in cuts if k>t); im=im*min(1,(t-a)/(.5 if a==0 else .22)+.04)*(min(1,(b-t)/(.45 if b==END else .22)) if not (p.get('iris') and b==END) else 1)
        if p.get('iris') and t>END-2.0: im=im*np.clip((820*(1-((t-END+2.0)/1.75))**1.0-rad)/12,0,1) if t<END-.25 else im*0
        return np.clip(im,0,255).astype('uint8')
    if out.endswith('.png'):
        n=12; f=[Image.fromarray(frame(int((k+.5)/n*END*F))).resize((480,270)) for k in range(n)]; sh=Image.new('RGB',(1920,810))
        for k,q in enumerate(f): sh.paste(q,(k%4*480,k//4*270))
        sh.save(out); sys.exit()
    sr=48000; n=int(END*sr); t=np.arange(n)/sr       # quiet wind under the voice, softer behind a card, and the projector
    r=np.fft.rfft(rng.normal(0,1,n)); f=np.fft.rfftfreq(n,1/sr); w=np.fft.irfft(r*np.exp(-((f-330)/260)**2),n); w/=w.std(); w*=.016*(.65+.35*np.sin(t*.8+1)*np.sin(t*.37))
    for a,b,_ in C: w*=1-.6*np.clip(np.minimum((t-a)/.3,(b-t)/.3),0,1)
    for i in range(int(END*F)): k=int(i/F*sr); m=min(300,n-k); w[k:k+m]+=rng.normal(0,.004,m)*np.exp(-np.arange(m)/60)
    w*=np.clip(np.minimum(t/.5,(END-t)/.6),0,1); raw=pathlib.Path(out).with_suffix('.raw'); (np.repeat(w[:,None],2,1)*32767).astype('int16').tofile(raw)
    v0=S['start']+A0; vd=segs[-1]['b']-A0
    pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{HH}','-r',str(F),'-i','-','-f','s16le','-ar','48000','-ac','2','-i',str(raw),'-i',str(H/'voice.wav'),'-filter_complex',f'[2:a]atrim={v0}:{v0+vd},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,adelay={int(st*1000)}:all=1,volume=1.9,apad=whole_dur={END}[w];[1:a][w]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-16:TP=-1.5[a]','-map','0:v','-map','[a]','-t',str(END),'-pix_fmt','yuv420p','-c:v','libx264','-preset','fast','-crf','19','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i in range(round(END*F)): pr.stdin.write(frame(i).tobytes())
    pr.stdin.close(); pr.wait(); raw.unlink(); print(sid,END,'s, cards',[(round(a,1),round(b,1)) for a,b,_ in C])
