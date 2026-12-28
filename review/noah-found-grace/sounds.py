"""Footsteps and birds, made here from nothing (no recordings): python sounds.py 17 -> out/sounds-17.wav . Two channels, quiet; scene.py lowers them under George."""
import numpy as np,soundfile as sf,sys
R=48000; g=np.random.default_rng(7)
def band(x,lo,hi):
    f=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(np.fft.rfft(x)*(1/(1+(lo/np.maximum(f,1))**6))*(1/(1+(f/hi)**6)),len(x))
def step(w):                                   # a foot on dry ground: a soft thump and a little grit; w = weight 0..1
    n=int(R*(.10+.22*w)); t=np.arange(n)/R; f=95-45*w
    th=np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*40))/40*6))*np.exp(-t*(34-20*w))*np.minimum(1,t/.004)
    gr=band(g.normal(0,1,n),500,2600)*np.exp(-t*(45-15*w))*np.minimum(1,t/.006); gr/=np.abs(gr).max()
    return th*(.25+.75*w)+gr*(.16-.07*w)
def wood(w):                                   # a foot on the ramp
    n=int(R*.22); t=np.arange(n)/R
    k=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,a,d in ((118-20*w,1,26),(214,.45,38),(395,.18,60)))*np.minimum(1,t/.003)
    gr=band(g.normal(0,1,n),400,1800)*np.exp(-t*50); return (k*.8+gr/np.abs(gr).max()*.12)*(.25+.75*w)
def chirp():                                   # one small bird: two to five quick falling or rising notes
    o=np.zeros(int(R*1.1)); t0=0; base=g.uniform(2900,4300); up=g.choice([-1,1])
    for _ in range(g.integers(2,6)):
        d=g.uniform(.05,.11); n=int(R*d); t=np.arange(n)/n; f=base*(1+up*.16*(t-.5)+.03*np.sin(2*np.pi*t*2)); e=np.sin(np.pi*t)**1.4
        s=np.sin(2*np.pi*np.cumsum(f)/R)*e; i=int(R*t0); o[i:i+n]+=s[:len(o)-i]; t0+=d+g.uniform(.03,.09)
    return o
def flaps(n=5): 
    o=np.zeros(int(R*max(1.2,n*.17+.2)))
    for k in range(n): m=int(R*.09); s=band(g.normal(0,1,m),250,1100)*np.sin(np.pi*np.arange(m)/m)**2; i=int(R*k*.17); o[i:i+m]+=s/np.abs(s).max()
    return o
def far(x): return band(np.convolve(x,np.r_[1,np.zeros(int(R*.045)),.25,np.zeros(int(R*.06)),.12])[:len(x)+int(R*.1)],60,6500)
def make(dur,walk,ramp,small,birds):
    L=np.zeros((int(R*dur)+R*2,2))
    def put(s,t,v,pan): i=int(R*max(0,t)); L[i:i+len(s)]+=np.stack([s*v*np.sqrt(1-pan),s*v*np.sqrt(pan)],1)
    for a,b,big in walk:                       # the line: a slow heavy tread, and many lighter feet behind it
        t=a
        while t<b: put(step(g.uniform(.75,1)),t,.30*big,g.uniform(.5,.68)); t+=g.uniform(.40,.52)
        t=a
        while t<b: put(step(g.uniform(.05,.4)),t,.17,g.uniform(.15,.8)); t+=g.uniform(.07,.2)
    for a,b in ramp:
        t=a
        while t<b: put(wood(g.uniform(.6,1)),t,.26,g.uniform(.42,.58)); t+=g.uniform(.34,.5)
        t=a
        while t<b: put(wood(g.uniform(.05,.25)),t,.18,g.uniform(.4,.6)); t+=g.uniform(.2,.34)
    for a,b in small:                          # sheep (three sets of small feet), then the tortoises
        t=a+.3
        while t<b: put(wood(g.uniform(.05,.2)),t,.24 if len(small)>1 and a<small[-1][0] else .8,g.uniform(.42,.58)); t+=g.uniform(.45,.7)
    for a,b,gap in birds:
        t=a+.2
        while t<b: put(far(chirp()),t,g.uniform(.035,.075),g.uniform(.15,.85)); t+=g.uniform(.5,1.5)*gap
        put(far(flaps(6)),a+.3,.05,.35)
    return L[:int(R*dur)]
def swell(n,pts): return np.interp(np.arange(n)/R,[p[0] for p in pts],[p[1] for p in pts])
def wash(dur,lo,hi,pts): n=int(R*dur); q=np.stack([band(g.normal(0,1,n),lo,hi) for _ in (0,1)],1); return q/np.abs(q).std()*swell(n,pts)[:,None]
def more(sid):
    if sid=='09': x=make(28.11,[(13.95,17.2,.45),(23.2,28,.45)],[],[],[(.2,7,2.5),(14,17,2)]); return x*2.2
    if sid=='14': return make(18.76,[],[],[],[(.3,3.4,2),(8,18,3.5)])*1.6+wash(18.76,180,700,[(0,.012),(18.7,.012)])
    if sid=='26':
        x=make(21.33,[(17.2,21,.3)],[],[],[(16.2,21,.9)])*2.4; n=int(R*2.7); t=np.arange(n)/R; ph=2*np.pi*np.cumsum(62+15*np.sin(2*np.pi*.3*t))/R; cr=sum(np.sin(k*ph)/k for k in range(1,12))*(.5+.5*np.abs(np.sin(2*np.pi*2.1*t)))+g.normal(0,.5,n)
        i=int(R*13.8); x[i:i+n]+=(band(cr,70,900)*np.sin(np.pi*t/2.7)**.7*.12)[:,None]; m=int(R*1.4); t=np.arange(m)/R; i=int(R*16.35); x[i:i+m]+=((np.sin(2*np.pi*(50*t+1.2*(1-np.exp(-t*25))))*np.exp(-t*4.5)+band(g.normal(0,1,m),120,700)*np.exp(-t*16)*.5)*np.minimum(1,t/.004)*.42)[:,None]; return x
    if sid=='20': return wash(21.52,900,5200,[(0,.035),(5,.035),(5.4,.012),(10,.012),(10.3,.055),(15,.05),(16,.024),(20.4,.024),(21.5,.01)])+wash(21.52,60,420,[(0,.02),(5.5,.01),(10,.01),(10.3,.09),(14.8,.08),(16,.03),(20.4,.03),(21.5,.01)])
    if sid=='25':
        x=wash(38.88,150,600,[(0,.008),(6,.012),(10,.012),(38.8,.008)])+wash(38.88,400,1500,[(0,0),(2,.006),(6,.012),(10,.012),(11,.004),(38,.004)])*(.6+.4*np.sin(2*np.pi*np.arange(int(R*38.88))/R/3.6))[:,None]      # air, and small water
        def put(o,t,v): o=o*v; i=int(R*t); x[i:i+len(o)]+=o[:len(x)-i,None]
        n=int(R*1.1); t=np.arange(n)/R; ph=2*np.pi*np.cumsum(95+30*t+12*np.sin(2*np.pi*3*t))/R; o=sum(np.sin(k*ph)/k for k in range(1,9))*(.4+.6*np.abs(np.sin(2*np.pi*3.2*t)))+g.normal(0,.5,n); o=band(o,120,1300)*np.sin(np.pi*t/1.1)**.8; put(o/np.abs(o).max(),.95,.16)                 # the shutter
        for t0,n,v in ((2.8,9,.12),(4.25,9,.11),(6.2,18,.05),(20.05,9,.13),(33.0,9,.12)): o=flaps(n); put(o/np.abs(o).max()*np.linspace(1,.25 if t0<30 else 1,len(o)),t0,v)
        return x
    D=27.03; x=wash(D,900,5200,[(0,0),(4.2,0),(5.4,.01),(5.5,0),(13.5,.012),(15,.045),(18.2,.04),(18.7,.018),(25.6,.018),(26.1,.045),(27,0)])+wash(D,60,420,[(0,0),(13.5,0),(16,.03),(16.7,.13),(18.2,.10),(18.8,.03),(21.8,.03),(22.3,.05),(25.5,.045),(26,.12),(27,0)])       # rain; the deep
    for t0 in (1.35,3.0,3.9,4.3,4.65,4.9,5.05,5.2):                                       # one drop on dust. Then another
        n=int(R*.16); t=np.arange(n)/R; f=620*g.uniform(.85,1.2)*(1+.7*t/.16); d=(np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t*38)*.5+band(g.normal(0,1,n),300,2200)*np.exp(-t*70)*.5)*np.minimum(1,t/.002); i=int(R*t0); x[i:i+n]+=(d*.30)[:,None]
    x[int(R*5.5):int(R*13.5)]*=.25; return x
if __name__=='__main__':
    if sys.argv[1]=='17': x=make(38.54,[(.1,3.0,1),(11.05,20.0,1)],[(20.0,23.9)],[(24.1,33.2),(24.4,33.2),(24.2,33.2),(33.6,37.6)],[(0,2.4,1),(11.2,19.5,1),(20.5,33,2.4),(33.5,37.5,1.2)])
    if sys.argv[1]=='18':                      # eight people on the wood, then nothing; the door, slow and heavy
        x=make(41.92,[],[(.3,8.1)],[(1.,7.6),(11.4,12.6)],[])*2.6; T=4.; n=int(R*T); t=np.arange(n)/R; f=58+16*np.sin(2*np.pi*.21*t)+7*np.sin(2*np.pi*.9*t)+np.cumsum(g.normal(0,.02,n))
        ph=2*np.pi*np.cumsum(f)/R; cr=sum(np.sin(k*ph)/k for k in range(1,12))*(.5+.5*np.abs(np.sin(2*np.pi*1.7*t))); cr=band(cr+g.normal(0,.5,n),70,900)*np.sin(np.pi*np.minimum(1,t/3.1))**.7*(t<3.1)*.12
        i=int(R*19.0); x[i:i+n]+=cr[:,None]; m=int(R*1.6); t=np.arange(m)/R; bm=(np.sin(2*np.pi*(46*t+1.2*(1-np.exp(-t*25))))*np.exp(-t*4.2)+band(g.normal(0,1,m),120,700)*np.exp(-t*16)*.5)*np.minimum(1,t/.004); i=int(R*21.75); x[i:i+m]+=bm[:,None]*.5
    if sys.argv[1]=='15':                      # the feast: only the laughter at the end of Chris's clip (before that a man speaks), many times over at different pitches
        import subprocess
        la=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ss','2.08','-i','gif/15.mp4','-ac','1','-ar',str(R),'-f','f32le','-']),'float32').astype(float); la=la[:int(R*.94)]; x=make(42.35,[],[],[],[])
        for a,b,v in ((.0,7.6,.54),(18.0,24.7,.40)):
            t=a
            while t<b:
                p=g.uniform(.84,1.2); q=np.interp(np.arange(0,len(la)-1,p),np.arange(len(la)),la); m=int(R*.16); w=np.ones(len(q)); w[:m]=np.linspace(0,1,m); w[-m:]=np.linspace(1,0,m); z=g.uniform(.2,.8); i=int(R*t)
                e=min(1,(b-t)/1.1)*min(1,.4+(t-a)/.8); q=q*w*v*e*g.uniform(.5,1); x[i:i+len(q)]+=np.stack([q*np.sqrt(1-z),q*np.sqrt(z)],1)[:len(x)-i]; t+=g.uniform(.22,.42)
    if sys.argv[1] in ('09','14','19','20','25','26'): x=more(sys.argv[1])
    n=int(R*.02)
    for a in (3.05,) if sys.argv[1]=='17' else (): x[int(R*a):int(R*11.0)]=0
    print('peak',round(float(np.abs(x).max()),2)); sf.write(f'out/sounds-{sys.argv[1]}.wav',np.tanh(x),R)
