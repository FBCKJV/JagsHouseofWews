"""Scenes 4 and 5, the family tree: python3 tree.py <04|05> <voice.wav> <font-600.ttf> <font-700.ttf> <out.mp4 | out.png>
The legal line climbs the left side to the light; the blood line is traced back down the right side."""
import sys,json,subprocess,pathlib,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from card import card,W,HH
from family import portraits
H=pathlib.Path(__file__).parent; sid,voice,f6,f7,out=sys.argv[1:6]; F=24; START=.9
S=next(s for s in json.load(open(H/'timing.json'))['shots'] if s['id']==sid); A0=S['segs'][0]['a']; at=lambda x:START+x
sm=lambda a,b,v:(lambda k:k*k*(3-2*k))(np.clip((v-a)/(b-a),0,1))
Y,X=np.mgrid[0:HH,0:W].astype('float32')
bg=cv2.imread(str(H/'sheets'/'tree.png'))[...,1].astype('float32'); bg=255*(bg/255)**.78
P=portraits(); LIGHT=(648,96)
POS={'David':(648,585),'Solomon':(418,520),'Jeconiah':(222,350),'Joseph':(405,160),'Nathan':(878,520),'Heli':(1074,350),'Mary':(891,160)}
def curve(names):
    p=[POS[n] for n in names]+[LIGHT]; p=np.array([p[0]]+p+[p[-1]],'float32'); q=[]
    for i in range(1,len(p)-2):
        a,b,c,d=p[i-1:i+3]
        for u in np.linspace(0,1,60,endpoint=False): q.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(q+[p[-1]])
LL,RR=curve(['David','Solomon','Jeconiah','Joseph']),curve(['David','Nathan','Heli','Mary'])
def vine(im,pts,bright):
    if len(pts)<2: return
    p=[np.int32(np.round(pts*8))]
    for w,c in ((19,14),(12,70+bright*110),(4,120+bright*125)): cv2.polylines(im,p,False,float(c),w,cv2.LINE_AA,3)
fnt=ImageFont.truetype(f7,27); f30=ImageFont.truetype(f7,34)
def label(t,f=fnt,pad=13,h=20):
    w=int(f.getlength(t))+2*pad+6; im=Image.new('RGBA',(w,2*h+6)); d=ImageDraw.Draw(im); d.rounded_rectangle((2,2,w-3,2*h+3),8,fill=(232,232,232,255),outline=(20,20,20,255),width=3); d.text((w/2,h+2),t,font=f,fill=(20,20,20,255),anchor='mm'); a=np.asarray(im).astype('float32'); return a[...,0],a[...,3]/255
LAB={n:label(n) for n in POS}; TAG=label('The Legal Claim  •  Matthew 1' if sid=='04' else 'The Blood Claim  •  Luke 3',f30,20,27)
def paste(im,g,a,cx,cy,k=1.,dim=1.,rot=0.):
    h,w=g.shape; n=(int(max(w,h)*k*1.1)//2)*2+4; M=cv2.getRotationMatrix2D((w/2,h/2),rot,k); M[:,2]+=n/2-np.array([w/2,h/2])
    fl=cv2.INTER_AREA if k<.7 else cv2.INTER_LINEAR; gg=cv2.warpAffine(g,M,(n,n),flags=fl); aa=cv2.warpAffine(a,M,(n,n),flags=fl); x0,y0=int(round(cx-n/2)),int(round(cy-n/2))
    ys,xs=max(0,-y0),max(0,-x0); ye,xe=min(n,HH-y0),min(n,W-x0); r=(slice(y0+ys,y0+ye),slice(x0+xs,x0+xe)); aa=aa[ys:ye,xs:xe]; im[r]=im[r]*(1-aa)+gg[ys:ye,xs:xe]*dim*aa
half={}
for n,p in P.items():                      # halve once so the small sizes stay smooth
    g=cv2.cvtColor(p[...,:3],cv2.COLOR_BGR2GRAY).astype('float32'); a=p[...,3].astype('float32')/255; g=g*a
    a2=cv2.GaussianBlur(a,(0,0),.7); g2=cv2.GaussianBlur(g,(0,0),.7); half[n]=(np.where(a2>.02,g2/np.maximum(a2,.02),0),a2)
def show(im,n,t,t0,dim=1.,lab=True):
    if t<t0: return
    u=(t-t0)/.45; k=.60*(1+.16*np.sin(min(u,1)*np.pi))*min(1,.3+u*1.1) if u<1 else .60
    if n!='David': k*=.98
    cx,cy=POS[n]; g,a=half[n]; paste(im,g,a,cx,cy,k,dim,1.1*np.sin(t*1.3+cx))
    if lab and u>.8: g,a=LAB[n]; paste(im,g,a*min(1,(u-.8)/.5),cx,cy+92,1.,dim*.5+.5)
glow=lambda s:np.exp(-((X-LIGHT[0])**2+(Y-LIGHT[1])**2)/s**2)
core,mid,wide=glow(40),glow(95),glow(300); th=np.arctan2(Y-LIGHT[1],X-LIGHT[0]); rad=np.hypot(X-LIGHT[0],Y-LIGHT[1])
def rays(t): return (np.clip(np.sin(th*9+t*.25),0,1)**3*.6+np.clip(np.sin(th*14-t*.18+1),0,1)**4*.5)*np.exp(-(rad/230)**2)
gate=Image.new('L',(W,HH),255); ImageDraw.Draw(gate).rounded_rectangle((16,10,W-16,HH-10),105,fill=0); gate=np.asarray(gate.filter(ImageFilter.GaussianBlur(13))).astype('float32')[...,None]/255
part=lambda c,k:c[:max(0,int(len(c)*np.clip(k,0,1)))]
def lit(im,t,L):
    im=im[...,None]*np.array([1.02,.997,.90],'float32')/255
    if L>0:
        L=L*(1+.03*np.sin(t*2.2)); g=(core[...,None]*np.array([1.,.97,.85])*1.6+(mid*1.0+wide*.38+rays(t)*.75)[...,None]*np.array([1.,.72,.27]))*L; im=1-(1-np.clip(im,0,1))*np.exp(-1.2*g)
    return im*255
Q=lambda c,k:c[int(np.clip(k,0,1)*(len(c)-1))]
def s4(t):
    im=bg.copy(); g=np.interp(t,[at(1.9),at(3.2),at(4.1),at(5.4),at(7.2),at(7.9)],[0,.25,.5,.75,.78,1.]); vine(im,part(LL,g),0)
    curse=sm(at(10.8),at(11.9),t)
    show(im,'David',t,at(.3)); show(im,'Solomon',t,at(3.2)); show(im,'Jeconiah',t,at(4.15),1-.62*curse); show(im,'Joseph',t,at(1.55))
    k=np.interp(t,[at(5.7),at(6.2),at(6.75),at(7.25),at(8.2)],[0,.25,.5,.75,1])     # the title travels up the line to Christ
    if at(5.3)<t<at(8.5): x,y=Q(LL,k); g,a=half['crown']; q=min(1,(t-at(5.3))/.3)*(1-sm(at(8.0),at(8.45),t)); paste(im,g,a*q,x,y-78*(1-sm(.8,1,k)),.115,1.12,5*np.sin(t*5))
    g,a=TAG; paste(im,g,a*sm(at(.1),at(.4),t),648,392,1.)
    return lit(im,t,sm(at(6.9),at(8.4),t)*(.9+.35*sm(at(12.9),at(14.2),t)))
def s5(t):
    im=bg.copy(); end=sm(at(12.2),at(13.2),t); vine(im,LL,0)
    k=np.interp(t,[at(1.7),at(2.4),at(3.2),at(4.3)],[0,.12,.6,1.]); n=len(RR); m=int(n*.75)   # from Mary back down to David
    b=.55+.45*sm(at(6.9),at(8.4),t)
    vine(im,RR[int(m*(1-k)):m+1] if k>0 else RR[:0],b); vine(im,RR[m:m+max(0,int((n-m)*sm(at(6.9),at(7.9),t)))],b)
    old=1-.35*sm(at(1.),at(1.8),t)-.2*end
    show(im,'Solomon',t,-9,old); show(im,'Jeconiah',t,-9,.38-.1*end); show(im,'Joseph',t,-9,old); show(im,'David',t,-9)
    show(im,'Mary',t,at(1.5)); show(im,'Heli',t,at(2.6)); show(im,'Nathan',t,at(4.35))
    g,a=TAG; paste(im,g,a*sm(at(.1),at(.4),t),648,392,1.)
    return lit(im,t,.62+.45*sm(at(6.9),at(8.4),t)+.15*end)
fr=s4 if sid=='04' else s5
if out.endswith('.png'):
    ts=(2.6,5.5,7.4,14.5) if sid=='04' else (1.5,4.6,9.4,14.5); Image.fromarray(np.vstack([np.hstack([fr(a),fr(b)]) for a,b in (ts[:2],ts[2:])]).clip(0,255).astype('uint8')).resize((1600,900)).save(out); sys.exit()
segs=S['segs']; END=START+segs[-1]['b']-A0+(1.0 if sid=='04' else 1.2); V=next((s for s in segs if s.get('ref')),None)
if V: ca,cb=at(V['a']-A0)-.3,at(V['b']-A0)+.3; CARD=card(V['q'],V['ref'],f6,f7)
rng=np.random.default_rng(4); sr=48000; N=int(END*sr); bed=np.zeros(N)      # soft wind and a small wooden tick for each portrait
w=rng.normal(0,1,N); w=cv2.GaussianBlur(w.reshape(1,-1).astype('float32'),(0,0),sigmaX=55,sigmaY=1)[0]; w-=cv2.GaussianBlur(w.reshape(1,-1),(0,0),sigmaX=240,sigmaY=1)[0]; tt=np.arange(N)/sr; bed+=w/np.abs(w).max()*.05*(.6+.4*np.sin(tt*.9))*np.clip(np.minimum(tt/.8,(END-tt)/.8),0,1)
for q in ((.3,1.55,3.2,4.15) if sid=='04' else (1.5,2.6,4.35)):
    i=int(at(q)*sr); n=int(.16*sr); e=np.arange(n)/sr; bed[i:i+n]+=.10*np.sin(2*np.pi*(520*e-600*e*e))*np.exp(-e*38)
if V: bed*=1-np.clip(np.minimum((tt-ca)/.3,(cb-tt)/.3),0,1)
wav=pathlib.Path(out).with_suffix('.raw'); (np.repeat(bed[:,None],2,1)*32767).clip(-32767,32767).astype('int16').tofile(wav); v0,vd=S['start']+A0,segs[-1]['b']-A0
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{HH}','-r',str(F),'-i','-','-f','s16le','-ar','48000','-ac','2','-i',str(wav),'-i',voice,'-filter_complex',f'[2:a]atrim={v0}:{v0+vd},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,adelay={int(START*1000)}:all=1,volume=1.9,apad=whole_dur={END}[w];[1:a][w]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-16:TP=-1.5[a]','-map','0:v','-map','[a]','-t',f'{END}','-pix_fmt','yuv420p','-c:v','libx264','-crf','18','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',out],stdin=subprocess.PIPE)
for i in range(int(END*F)):
    t=i/F
    if V and ca<=t<cb: im=np.roll(CARD+rng.normal(0,3,(HH,W,1))+4*np.sin(i*1.7),int(rng.integers(0,2)),0)*min(1,(t-ca)/.25,(cb-t)/.25)
    else:
        im=fr(t)*(1+.012*np.sin(i*2.3))+rng.normal(0,3.2,(HH//2,W//2,1)).repeat(2,0).repeat(2,1); im=im*(1-gate)+np.array([14,11,7],'float32')*gate
        k=min(1,t/.5,(END-t)/.45)
        if V: k=min(k,max(0,(ca-t)/.25) if t<ca else (t-cb)/.25+.02)
        im*=k
    wr.stdin.write(np.clip(im,0,255).astype('uint8').tobytes())
wr.stdin.close(); wr.wait(); wav.unlink(); print(out,round(END,2))
