import sys,json,subprocess as sp,numpy as np,cv2,soundfile as sf
from PIL import Image,ImageDraw,ImageFilter
F=24; W,H=1280,720; D={k:v['d'] for k,v in json.load(open('voice.json')).items()}; L=.8
T=[]; V=[]; A=[]; t=0.
def dur(f): return float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
def seg(kind,src,d,x=0,y=None,say=None,at=L,fi=.25,fo=.25,bed='wind',bg=1.):
    global t
    d=round(d*F)/F; T.append(dict(a=t,b=t+d,k=kind,src=src,x=x,y=y,fi=fi,fo=fo,bed=bed,bg=bg))
    if say: V.append((t+at,say))
    t+=d
def clip(n,d,x,y,**k): seg('flow',f'in/{n}.mp4',d,x,y,bed='own',**k)
def card(c,say=None,d=3.0,**k): seg('card',f'art/card_{c}.png',D[say]+.55+1.3 if say else d,say=say,at=.55,bg=.55,**k)
def pup(n,say=None,x=0,y=None,**k):
    f=f'st/s{n}.mp4'; y=y or dur(f); seg('pup',f,y-x,x,y,say=say,**k)
card('title',d=3.6,fi=.9); clip('5501',D['01']+1.0+1.1,0,8,say='01',at=1.0); card('act1'); pup('02','02',bed='camp'); card('c1','c1')
card('act2'); clip('5504',6.0,0,6,say='03',at=1.4); card('c2','c2'); pup('04','04'); pup('05','05'); card('c3','c3'); clip('5527',8,0,8,say='06',at=.7); card('c4','c4')
card('act3',bed='night'); pup('07','07',bed='night'); card('c5','c5',bed='night'); pup('08','08',bed='night'); card('c6','c6',bed='pad'); pup('09','09',bed='pad'); card('c7','c7',bed='pad'); pup('10','10',bed='pad'); card('c8','c8',bed='pad')
card('epi'); pup('11','11',bed='low'); clip('5530',2.,0,2.,fo=.0); pup('12','12',at=.6,fi=0,bed='low'); card('c9','c9',bed='low'); pup('12b','12b',bed='low')
E2=L+D['13']+1.0; pup('13','13',y=E2,bed='pad'); card('c10','c10',bed='pad'); pup('13',None,x=E2,bed='pad'); card('end',d=4.2,fi=.8,fo=1.2,bed='pad'); END=t
if sys.argv[1]=='plan':
    for s in T: print(f"{s['a']:7.2f} {s['b']-s['a']:5.2f} {s['src']} {s['bed']}")
    print(END); json.dump(V,open('v.json','w')); sys.exit()
if sys.argv[1]=='audio':
    from scipy.signal import butter,sosfilt
    R=48000; N=int(END*R)+R; r=np.random.default_rng(2); tt=np.arange(N)/R
    bp=lambda x,a,b:sosfilt(butter(2,[a,b],'bandpass',fs=R,output='sos'),x)
    slow=lambda per,s:np.interp(tt,np.arange(0,END+per+2,per),np.random.default_rng(s).random(len(np.arange(0,END+per+2,per))))
    n=r.normal(0,1,N); wind=bp(n,120,420)*(.3+.7*slow(1.7,1))+.35*bp(n,420,1000)*slow(2.3,2)**2; wind/=wind.std(); low=bp(n,60,220); low=low/low.std()*(.5+.5*slow(3,3))
    ch=np.zeros(N)                                              # crickets
    for f0,p,o in ((4300,.62,0),(3900,.81,.3)):
        ph=(tt+o)%p; ch+=np.sin(2*np.pi*f0*tt)*np.maximum(0,np.sin(2*np.pi*28*ph))*(ph<.22)
    pad=np.zeros((N,2))                                          # soft organ-like chord, slowly swelling
    for i,f0 in enumerate((130.81,196.0,261.63,329.63,392.0)):
        for h,g in ((1,1),(2,.28),(3,.08)):
            for c in (0,1): pad[:,c]+=g/(1+.3*i)*np.sin(2*np.pi*f0*h*(1+(.0012 if c else -.0012))*tt+i+h)*(.6+.4*np.sin(2*np.pi*tt/(7+i)+i))
    pad/=pad.std()
    mix=np.zeros((N,2)); w2=np.stack([wind,np.roll(wind,900)],1); l2=np.stack([low,np.roll(low,1300)],1); c2=np.stack([ch,np.roll(ch,400)],1)
    B=dict(wind=w2*.030,camp=w2*.026,low=l2*.034+w2*.012,night=w2*.012+c2*.011,pad=pad*.022+w2*.008)
    def env(s,x): return np.clip(np.minimum((tt-s['a'])/x+.5,(s['b']-tt)/x+.5),0,1)[:,None]
    for s in T:
        i,j=max(0,int((s['a']-.6)*R)),min(N,int((s['b']+.6)*R)); e=np.clip(np.minimum((tt[i:j]-s['a'])/1.+.5,(s['b']-tt[i:j])/1.+.5),0,1)[:,None]
        if s['bed']=='own':
            d=s['b']-s['a']; a=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-ss',str(s['x']),'-t',str((2.6 if '5530' in s['src'] else s['y']-s['x'])),'-i',s['src'],'-af',f"atempo={1 if '5530' in s['src'] else (s['y']-s['x'])/d}",'-ar',str(R),'-ac','2','-f','f32le','-']),'float32').reshape(-1,2).copy()
            q=int(.3*R); a[:q]*=np.linspace(0,1,q)[:,None]; a[-q:]*=np.linspace(1,0,q)[:,None]
            g=.75 if '5530' in s['src'] else 1.0*.03/max(a.std(),.004); k=int(s['a']*R); mix[k:k+len(a)]+=a*min(g,3.5)
            mix[i:j]+=B['wind'][i:j]*e*.35
        else: mix[i:j]+=B[s['bed']][i:j]*e*s['bg']
    def hit(at,f0,dec,g,noise=0):
        m=int(.6*R); u=np.arange(m)/R; x=np.sin(2*np.pi*f0*u*(1-.25*u))*np.exp(-u/dec)+noise*bp(r.normal(0,1,m),200,1200)*np.exp(-u/(dec*.5)); k=int(at*R); mix[k:k+m]+=(x*g)[:,None]
    a5=next(s for s in T if 's05' in s['src']); hit(a5['a']+L+7.75,70,.12,.22,.5)
    a7=next(s for s in T if 's07' in s['src'])
    x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i','in/5531.mp4','-af',f"atempo={8/(a7['b']-a7['a'])}",'-ar',str(R),'-ac','2','-f','f32le','-']),'float32').reshape(-1,2).copy(); print('clip7',x.std(),abs(x).max()); q=int(.4*R); x[:q]*=np.linspace(0,1,q)[:,None]; x[-q:]*=np.linspace(1,0,q)[:,None]; k=int(a7['a']*R); mix[k:k+len(x)]+=x*min(3,.025/x.std())
    vo=np.zeros(N)
    for at,k in V:
        a,sr=sf.read(f'a/{k}.wav'); a=np.interp(np.arange(int(len(a)*R/sr))*sr/R,np.arange(len(a)),a); i=int(at*R); vo[i:i+len(a)]+=a[:N-i]
    from scipy.ndimage import uniform_filter1d as uf; e=np.sqrt(np.maximum(uf(vo**2,4800),0)); act=(e>.008).astype(float); act=uf(uf(act,14400),14400)
    mix*=(1-.55*act)[:,None]; out=mix*1.0+vo[:,None]*1.0; n=int(END*R); out=out[:n]; out[-R:]*=np.linspace(1,0,R)[:,None]; out[:R//2]*=np.linspace(0,1,R//2)[:,None]
    sf.write('st/mix.wav',(out*.5).astype('float32'),R,subtype='FLOAT'); print('mix',np.abs(out).max(),'voice rms',np.sqrt((vo[e>.008]**2).mean()),'bed rms',np.sqrt((mix**2).mean())); sys.exit()
part=int(sys.argv[1]); P=4; n=round(END*F); f0,f1=n*part//P,n*(part+1)//P
g=Image.new('L',(W,H),255); ImageDraw.Draw(g).rounded_rectangle((16,10,W-16,H-10),105,fill=0); g=np.asarray(g.filter(ImageFilter.GaussianBlur(13))).astype('float32')[...,None]/255
rng=np.random.default_rng(4); NZ=[rng.normal(0,3,(H,W,1)).astype('float32') for _ in range(9)]; tint=np.array([1.02,.997,.90],'float32'); edge=np.array([14,11,7],'float32')
GOLD=('s07','s08','s09','s10','s13')
wr=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-pix_fmt','yuv420p','-c:v','libx264','-threads','2','-preset','medium','-crf','22',f'st/part{part}.mp4'],stdin=sp.PIPE)
cur=None; cap=None; pos=-1; fr=None
for i in range(f0,f1):
    tm=i/F+1e-6; s=next((z for z in T if z['b']>tm),T[-1])
    if s is not cur:
        cur=s; pos=-1
        if s['k']=='card': fr=cv2.resize(cv2.imread(s['src']),(W,H),interpolation=cv2.INTER_AREA)[...,::-1].astype('float32')
        else: cap=cv2.VideoCapture(s['src']); m=int(cap.get(7))
    u=(tm-s['a'])/(s['b']-s['a']); nz=NZ[(i*5)%9]
    if s['k']=='card': im=np.roll(fr+nz+3*np.sin(i*1.7),int((i*7)%3==0),0)
    else:
        w=min(m-1,int((s['x']+u*(s['y']-s['x']))*F))
        while pos<w: ok,x=cap.read(); pos+=1; fr=x if ok else fr
        im=fr[...,::-1].astype('float32')
        if s['k']=='flow' or not any(z in s['src'] for z in GOLD): im=(im@np.array([.31,.6,.09],'float32'))[...,None]
        im=im*tint*(1+.010*np.sin(i*1.7)+.008*np.sin(i*.61))+nz*.8; im=im*(1-g)+edge*g
    a=min(1,(tm-s['a'])/s['fi']+.04 if s['fi'] else 1,(s['b']-tm)/s['fo'] if s['fo'] else 1)
    wr.stdin.write(np.clip(im*a,0,255).astype('uint8').tobytes())
wr.stdin.close(); wr.wait(); print('part',part)
