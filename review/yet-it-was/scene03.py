"""Scene 3: python3 scene03.py <clip.mp4> <crimson-pro-600.ttf> <crimson-pro-700.ttf> <out.mp4>
The crown lifts on "judgment"; the verse is a silent-era card (card.py), then back to him beside the empty throne.
Two tower tops and a small cross on the throne are painted out. The clip never moves its camera, so it is played
back and forth over his grief to cover the verse."""
import sys,json,subprocess,pathlib,numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
H=pathlib.Path(__file__).parent; clip,f6,f7,out=sys.argv[1:5]; W,HH,F=1280,720,24
S=next(s for s in json.load(open(H/'timing.json'))['shots'] if s['id']=='03'); A0=S['segs'][0]['a']; START=.9
V=S['segs'][1]; va,vb=START+V['a']-A0,START+V['b']-A0; CUT=vb+.35; END=CUT+2.4
LIFT=2.07; JUDG=START+3.04; PRE=JUDG/(.8+LIFT); POST=1.15
raw=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',clip,'-f','rawvideo','-pix_fmt','gray','-']),'uint8').reshape(-1,HH,W); N=len(raw)
plate=np.median(raw[::6],0).astype('float32'); fix=plate.copy()
for x0,x1 in ((280,315),(544,579)):              # tower tops -> sky and hill
    k=np.linspace(0,1,x1-x0)[None]; r=slice(230,295); fix[r,x0:x1]=plate[r,x0-4:x0-3]*(1-k)+plate[r,x1+3:x1+4]*k; fix[295:297,x0+2:x1-2]=45
y,x=np.mgrid[0:HH,0:W]; e=((x-988)/16.)**2+((y-237)/15.)**2; m=np.clip((1.15-e)/.3,0,1); fix=fix*(1-m)+138*m   # cross on the throne
box=(slice(200,310),slice(260,1020))
sm=lambda a,b,v:(lambda k:k*k*(3-2*k))(np.clip((v-a)/(b-a),0,1))
cross=np.clip((1.3-e)/.3,0,1).astype('float32')
row=np.clip((np.arange(HH)-222)/5,0,1)*np.clip((299-np.arange(HH))/3,0,1); row=row.astype('float32')[226:299,None]
def frame(ct):
    # the towers are filled, frame by frame, from the picture on either side of them, so passing wind carries across
    n=int(np.clip(round(ct*F),0,N-1)); g=raw[n].astype('float32'); g+=(fix-plate)*cross; r=slice(226,299)
    for x0,x1 in ((278,318),(542,582)):
        w=x1-x0; k=np.linspace(0,1,w)[None].astype('float32'); a=g[r,x0-5:x0].mean(1,keepdims=True); b=g[r,x1:x1+5].mean(1,keepdims=True); m=row
        if x0==542 and 1.4<n/F<2.42:   # the crown flies past here: use the still background, keep the crown in front
            a=plate[r,x0-5:x0].mean(1,keepdims=True); b=plate[r,x1:x1+5].mean(1,keepdims=True)
            q=np.abs(g[200:320,x0-12:x1+12]-plate[200:320,x0-12:x1+12]); q=np.asarray(Image.fromarray(np.clip(q*3,0,255).astype('uint8')).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1)))/3.; m=row*(1-sm(42,58,q[26:99,12:-12]))
        g[r,x0:x1]=g[r,x0:x1]*(1-m)+(a*(1-k)+b*k+GR[r,x0:x1])*m
    return np.clip(g,0,255)
GR=np.random.default_rng(1).normal(0,1.5,(HH,W)).astype('float32')
if out.endswith('.png'):   # quick look at the patched places
    Image.fromarray(np.vstack([np.hstack([frame(c)[180:360,200:780] for c in cs]) for cs in ((.5,1.5),(1.8,2.0),(2.1,2.2),(2.3,2.38),(2.45,2.6),(2.8,3.0),(3.3,5.))]).astype('uint8')).save(out); sys.exit()
def ctime(t):
    c=t/PRE
    if c<.8: return .8-c
    if t<JUDG: return c-.8
    c=LIFT+(t-JUDG)/POST; top=(N-2)/F
    if c<top: return c
    b=(t-JUDG-(top-LIFT)*POST)/1.3 if t<CUT else (t-CUT)/1.3; lo=6.7; p=top-lo; b%=2*p; return top-b if b<p else lo+(b-p)
from card import card
CARD=card(V['q'],V['ref'],f6,f7); rng=np.random.default_rng(4)
gate=Image.new('L',(W,HH),255); ImageDraw.Draw(gate).rounded_rectangle((16,10,W-16,HH-10),105,fill=0); gate=np.asarray(gate.filter(ImageFilter.GaussianBlur(13))).astype('float32')[...,None]/255
lab=Image.new('RGBA',(W,HH)); d=ImageDraw.Draw(lab); f40=ImageFont.truetype(f7,38); w=f40.getlength('Jeconiah'); d.rounded_rectangle((715-w/2-20,140,715+w/2+20,198),10,fill=(240,230,205,255),outline=(26,20,16,255),width=4); d.text((715,168),'Jeconiah',font=f40,fill=(26,20,16,255),anchor='mm'); lab=np.asarray(lab).astype('float32')
tint=np.array([1.02,.997,.90],'float32')
af=(f"[1:a]asplit[x][y];[x]atrim=0:{LIFT},atempo={1/PRE:.5f}[p];[y]atrim={LIFT},asetpts=PTS-STARTPTS,atempo={1/POST:.5f}[q];[p][q]concat=n=2:v=0:a=1,aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(.8*PRE*1000)}:all=1,volume=0.5,afade=out:st=9.5:d=3,apad=whole_dur={END}[bg];"
 f"[2:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(START*1000)}:all=1,volume=1.9,apad=whole_dur={END},asplit[w][k];[bg][k]sidechaincompress=threshold=0.03:ratio=7:attack=60:release=450[d];[d][w]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-16:TP=-1.5[a]")
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{HH}','-r',str(F),'-i','-','-i',clip,'-i',str(H/'audio/03.wav'),'-filter_complex',af,'-map','0:v','-map','[a]','-t',f'{END}','-pix_fmt','yuv420p','-c:v','libx264','-crf','19','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',out],stdin=subprocess.PIPE)
for i in range(int(END*F)):
    t=i/F; on=va-.45<=t<CUT; g=frame(ctime(t)) if not on else None
    if on:
        im=CARD+rng.normal(0,3,(HH,W,1)).astype('float32')+4*np.sin(i*1.7); im=np.roll(im,int(rng.integers(0,2)),0); im*=min(1,(t-va+.45)/.3,(CUT-t)/.3)
        wr.stdin.write(np.clip(im,0,255).astype('uint8').tobytes()); continue
    a=(sm(START+4.3,START+4.6,t)*(1-sm(va-.9,va-.7,t))); im=g[...,None]*tint; al=lab[...,3:]/255*a; im=im*(1-al)+lab[...,:3]*al
    im=im*(1-gate)+np.array([14,11,7],'float32')*gate; im*=min(1,t/.5,max(0,(END-t)/.45),max(0,(va-.45-t)/.25) if t<va else (t-CUT+.04)/.3); wr.stdin.write(np.clip(im,0,255).astype('uint8').tobytes())
wr.stdin.close(); wr.wait(); print(out,round(END,2))
