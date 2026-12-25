"""Sets a clip to its narration, with a silent-era card for every verse. One plan per scene.
python3 build.py <scene> <clip.mp4[,clip2.mp4]> <voice.wav> <font-600.ttf> <font-700.ttf> <out.mp4 | out.png for a quick look>"""
import sys,json,subprocess,pathlib,numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from card import card,W,HH
H=pathlib.Path(__file__).parent; F=24; START=.9
def fill(g,mask,box):
    """Paint out the masked pixels from the ones around them."""
    y0,y1,x0,x1=box; a=g[y0:y1,x0:x1].copy(); m=mask[y0:y1,x0:x1]; a[m]=a[~m].mean(0)
    for _ in range(400): b=(np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))/4; a[m]=b[m]
    g[y0:y1,x0:x1]=a
# One plan per scene. Times are seconds.
#  with verses: dict(pics=[(clip from,to),...], tail=2, start=.9)  pictures before, between and after the verse cards, in order.
#               A scene that is all verse needs a later start (about 5.6) so the picture comes first.
#  no verses:   dict(cuts=[(film from,to, clip number, clip from,to, carries straight on from the cut before?),...])
#  either:      labels=[(text, x, y, from, to[, x it walks to])], gold=True (keep the clip's gold), fix=function(frame) to paint something out
PLAN={
 '02':dict(start=1.0,pics=[(0,7.6),(7.6,10)],tail=2.4),   # clip 2 slowed to 10 s
 '07':dict(start=1.0,pics=[(0,7.6),(7.6,13.4)],tail=5.6),   # clip 7: 0-1.9 s slowed, played there and back while he tells it, then 2.1-8 (the laugh) after the verse
 '06':dict(start=1.2,pics=[(0,8.4),(8.6,13.8)],tail=4.2,gold=True),   # clip 6: gold spot 330,330,260; 0-2.4 s slowed so the laugh meets the words; the turn to the tent slowed too
 '08':dict(start=1.5,pics=[(0,4.4),(4.6,15)],tail=1.8),   # clip 8 through push.py
 '03':dict(start=1.2,pics=[(0,12.6)],tail=1.9,gold=True),   # clip 3 slowed to 10 s and held, gold spot 650,235,430
 '13H':dict(start=3.0,pics=[(0,2.7)]), '13I':dict(start=2.4,pics=[(2.7,4.2),(4.2,8)],tail=4.4),   # clip 13B around Hebrews 11:17-19
 '12':dict(start=1.3,pics=[(0,9.1),(9.1,12.8)],tail=4.0),   # still 3.7 s, knife.py 1.0-2.9, clip 12 from 0.8
 '16':dict(start=3.6,pics=[(0,3.3),(3.7,8.3),(8.3,14.5)],tail=6.2,gold=True),   # 16A gold to 6.5, then the crosses
 '11':dict(start=5.5,pics=[(1.2,6.4),(9.8,16)],tail=2.4),   # clip 11A, then 11B
 '13':dict(start=1.3,pics=[(0,6.7),(6.7,8)],tail=2.6),
 '10':dict(start=2.9,pics=[(0,2.6),(2.6,6.5)],tail=2.0),
}
def label(t,f7,cx,cy):
    f=ImageFont.truetype(f7,38); im=Image.new('RGBA',(W,HH)); d=ImageDraw.Draw(im); w=f.getlength(t)/2+20
    d.rounded_rectangle((cx-w,cy-29,cx+w,cy+29),10,fill=(240,230,205,255),outline=(26,20,16,255),width=4); d.text((cx,cy-1),t,font=f,fill=(26,20,16,255),anchor='mm'); return np.asarray(im).astype('float32')
if __name__=='__main__':
    sid,clip,voice,f6,f7,out=sys.argv[1:7]; p=PLAN[sid]; START=p.get('start',START)
    S=next(s for s in json.load(open(H/'timing.json'))['shots'] if s['id']==sid); segs=S['segs']; A0=segs[0]['a']
    clips=clip.split(','); RAW=[np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',c,'-vf',f'scale={W}:{HH}','-f','rawvideo','-pix_fmt','rgb24','-']),'uint8').reshape(-1,HH,W,3) for c in clips]; raw=RAW[0]; N=len(raw)
    if out.endswith('.png'):
        fr=[]
        for c in (.2,2,4,6,8,9.9): g=raw[min(N-1,int(c*F))].astype('float32'); p['fix'](g); fr.append(g[120:320,460:820])
        Image.fromarray(np.vstack([np.hstack(fr[:3]),np.hstack(fr[3:])]).astype('uint8')).save(out); sys.exit()
    T=[]; t=0; k=0                                   # timeline: (start, end, card or None, clip from, clip to)
    for s in ([] if 'cuts' in p else segs):
        a,b=START+s['a']-A0,START+s['b']-A0
        if s.get('ref'): 
            if a-.3>t: T.append((t,a-.3,None,*p['pics'][k])); k+=1
            T.append((max(t,a-.3),b+.3,card(s['q'],s['ref'],f6,f7),0,0)); t=b+.3
        end=b
    T=[(*q,0,False) for q in T]
    if 'cuts' in p: T=[(a,b,None,x,y,n,j) for a,b,n,x,y,j in p['cuts']]; END=T[-1][1]
    elif k<len(p['pics']): END=end+p['tail']; T.append((t,END,None,*p['pics'][k],0,False))
    else: END=t
    print([(round(a,2),round(b,2),'card' if c is not None else (x,y)) for a,b,c,x,y,*_ in T])
    gate=Image.new('L',(W,HH),255); ImageDraw.Draw(gate).rounded_rectangle((16,10,W-16,HH-10),105,fill=0); gate=np.asarray(gate.filter(ImageFilter.GaussianBlur(13))).astype('float32')[...,None]/255
    rng=np.random.default_rng(4); fc=[]; names=''
    for i,(a,b,c,x,y,n,j) in enumerate(T):
        d=b-a
        if c is not None: fc.append(f'anullsrc=r=48000:cl=stereo,atrim=0:{d:.3f}[s{i}]')
        else: fc.append(f'[{n+1}:a]atrim={x}:{y},asetpts=PTS-STARTPTS,atempo={max(.5,(y-x)/d):.4f},aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={d:.3f},atrim=0:{d:.3f},afade=in:d={.03 if j else .35},afade=out:st={d-.45:.3f}:d={.03 if i+1<len(T) and T[i+1][6] else .45}[s{i}]')
        names+=f'[s{i}]'
    v0=S['start']+A0; vd=segs[-1]['b']-A0
    fc.append(f'{names}concat=n={len(T)}:v=0:a=1,volume=0.5[bg]')
    fc.append(f'[{len(clips)+1}:a]atrim={v0}:{v0+vd},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,adelay={int(START*1000)}:all=1,volume=1.9,apad=whole_dur={END},asplit[w][k];[bg][k]sidechaincompress=threshold=0.03:ratio=7:attack=60:release=450[d];[d][w]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-16:TP=-1.5[a]')
    wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{HH}','-r',str(F),'-i','-',*[z for c in clips for z in ('-i',c)],'-i',voice,'-filter_complex',';'.join(fc),'-map','0:v','-map','[a]','-t',f'{END}','-pix_fmt','yuv420p','-c:v','libx264','-crf','19','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',out],stdin=subprocess.PIPE)
    LAB=[(label(q[0],f7,q[1],q[2]),q[3],q[4],q[5]-q[1] if len(q)>5 else 0) for q in p.get('labels',())]      # a sixth number: the label walks along to there
    for i in range(int(END*F)):
        t=i/F; z=next(k for k,q in enumerate(T) if q[1]>t or k==len(T)-1); a,b,c,x,y,n,j=T[z]; last=b==END; nj=not last and T[z+1][6]
        if c is not None: im=np.roll(c+rng.normal(0,3,(HH,W,1))+4*np.sin(i*1.7),int(rng.integers(0,2)),0)
        else:
            im=RAW[n][min(len(RAW[n])-1,int((x+(t-a)/(b-a)*(y-x))*F))].astype('float32'); p.get('fix',lambda g:0)(im)
            if not p.get('gold'): im=(im@np.array([.31,.6,.09],'float32'))[...,None]*np.array([1.02,.997,.90],'float32')
            else: im=im*np.array([1.02,.997,.90],'float32')
            for g,u,v,dx in LAB:
                if u<t<v+.3: g=np.roll(g,int(dx*(t-u)/(v+.3-u)),1) if dx else g; q=g[...,3:]/255*min(1,(t-u)/.3,(v+.3-t)/.3); im=im*(1-q)+g[...,:3]*q
            im=im*(1-gate)+np.array([14,11,7],'float32')*gate
        im=im*min(1,1 if j else (t-a)/(.5 if a==0 else .25)+.02,1 if nj else (b-t)/(.45 if last else .25)); wr.stdin.write(np.clip(im,0,255).astype('uint8').tobytes())
    wr.stdin.close(); wr.wait(); print(out,round(END,2))
