"""Sets a clip to its narration, with a silent-era card for every verse. One plan per scene.
python3 build.py <scene> <clip.mp4> <voice.wav> <font-600.ttf> <font-700.ttf> <out.mp4 | out.png for a quick look>"""
import sys,json,subprocess,pathlib,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from card import card,W,HH
H=pathlib.Path(__file__).parent; F=24; START=.9
def fill(g,mask,box):
    """Paint out the masked pixels from the ones around them."""
    y0,y1,x0,x1=box; a=g[y0:y1,x0:x1].copy(); m=mask[y0:y1,x0:x1]; a[m]=a[~m].mean(0)
    for _ in range(400): b=(np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))/4; a[m]=b[m]
    g[y0:y1,x0:x1]=a
Y,X=np.mgrid[0:HH,0:W]
HALO=(((X-640)/36)**2+((Y-212)/12)**2<1)&(Y<221)   # everything above His head
# pictures: clip seconds shown before, between and after the verse cards, in order
PLAN={'09':dict(gold=True,pics=[(0,3.3),(3.3,8.5),(8.5,10.0)],tail=3.0,fix=lambda g:fill(g,HALO,(194,230,596,684)))}
if __name__=='__main__':
    sid,clip,voice,f6,f7,out=sys.argv[1:7]; p=PLAN[sid]
    S=next(s for s in json.load(open(H/'timing.json'))['shots'] if s['id']==sid); segs=S['segs']; A0=segs[0]['a']
    raw=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',clip,'-vf',f'scale={W}:{HH}','-f','rawvideo','-pix_fmt','rgb24','-']),'uint8').reshape(-1,HH,W,3); N=len(raw)
    if out.endswith('.png'):
        fr=[]
        for c in (.2,2,4,6,8,9.9): g=raw[min(N-1,int(c*F))].astype('float32'); p['fix'](g); fr.append(g[120:320,460:820])
        Image.fromarray(np.vstack([np.hstack(fr[:3]),np.hstack(fr[3:])]).astype('uint8')).save(out); sys.exit()
    T=[]; t=0; k=0                                   # timeline: (start, end, card or None, clip from, clip to)
    for s in segs:
        a,b=START+s['a']-A0,START+s['b']-A0
        if s.get('ref'): 
            if a-.3>t: T.append((t,a-.3,None,*p['pics'][k])); k+=1
            T.append((max(t,a-.3),b+.3,card(s['q'],s['ref'],f6,f7),0,0)); t=b+.3
        end=b
    if k<len(p['pics']): END=end+p['tail']; T.append((t,END,None,*p['pics'][k]))
    else: END=t
    print([(round(a,2),round(b,2),'card' if c is not None else (x,y)) for a,b,c,x,y in T])
    gate=Image.new('L',(W,HH),255); ImageDraw.Draw(gate).rounded_rectangle((16,10,W-16,HH-10),105,fill=0); gate=np.asarray(gate.filter(ImageFilter.GaussianBlur(13))).astype('float32')[...,None]/255
    rng=np.random.default_rng(4); fc=[]; names=''
    for i,(a,b,c,x,y) in enumerate(T):
        d=b-a
        if c is not None: fc.append(f'anullsrc=r=48000:cl=stereo,atrim=0:{d:.3f}[s{i}]')
        else: fc.append(f'[1:a]atrim={x}:{y},asetpts=PTS-STARTPTS,atempo={max(.5,(y-x)/d):.4f},aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={d:.3f},atrim=0:{d:.3f},afade=in:d=0.35,afade=out:st={d-.45:.3f}:d=0.45[s{i}]')
        names+=f'[s{i}]'
    v0=S['start']+A0; vd=segs[-1]['b']-A0
    fc.append(f'{names}concat=n={len(T)}:v=0:a=1,volume=0.5[bg]')
    fc.append(f'[2:a]atrim={v0}:{v0+vd},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,adelay={int(START*1000)}:all=1,volume=1.9,apad=whole_dur={END},asplit[w][k];[bg][k]sidechaincompress=threshold=0.03:ratio=7:attack=60:release=450[d];[d][w]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-16:TP=-1.5[a]')
    wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{HH}','-r',str(F),'-i','-','-i',clip,'-i',voice,'-filter_complex',';'.join(fc),'-map','0:v','-map','[a]','-t',f'{END}','-pix_fmt','yuv420p','-c:v','libx264','-crf','19','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i in range(int(END*F)):
        t=i/F; a,b,c,x,y=next(q for q in T if q[1]>t or q is T[-1]); last=b==END
        if c is not None: im=np.roll(c+rng.normal(0,3,(HH,W,1))+4*np.sin(i*1.7),int(rng.integers(0,2)),0)
        else:
            im=raw[min(N-1,int((x+(t-a)/(b-a)*(y-x))*F))].astype('float32'); p.get('fix',lambda g:0)(im)
            if not p.get('gold'): im=(im@np.array([.31,.6,.09],'float32'))[...,None]*np.array([1.02,.997,.90],'float32')
            im=im*(1-gate)+np.array([14,11,7],'float32')*gate
        im=im*min(1,(t-a)/(.5 if a==0 else .25)+.02,(b-t)/(.45 if last else .25)); wr.stdin.write(np.clip(im,0,255).astype('uint8').tobytes())
    wr.stdin.close(); wr.wait(); print(out,round(END,2))
