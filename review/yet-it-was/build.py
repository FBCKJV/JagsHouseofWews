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
Y,X=np.mgrid[0:HH,0:W]
HALO=(((X-640)/36)**2+((Y-212)/12)**2<1)&(Y<221)   # everything above His head
# pictures: clip seconds shown before, between and after the verse cards, in order
PLAN={'09':dict(gold=True,pics=[(0,3.3),(3.3,8.5),(8.5,10.0)],tail=3.0,fix=lambda g:fill(g,HALO,(194,230,596,684))),
 # all verse: the picture first, then the card, then the picture again
 '11':dict(start=5.6,pics=[(.3,6.2),(7.4,10.0)],tail=3.2),
 '12':dict(start=5.6,pics=[(1.4,7.2),(7.2,10.0)],tail=3.3),
 '08':dict(pics=[(0,7.7),(7.75,10.0)],tail=1.7),
 '10':dict(start=2.4,pics=[(0,2.0),(3.0,10.0)],tail=1.7),   # the altar first, then the verse; the beam lands on "leaving Jesus"
 '07':dict(pics=[(.2,6.2),(6.9,10.0)],tail=3.2),
 # clips: 15A, 15B, 13B, 8. "political" goes back to the sceptre taken, "priestly" to the priest put out, then Jacob points to the star
 '15':dict(cuts=[(0,4.65,0,2.5,7.0,False),(4.65,11.9,1,.6,9.6,False),(11.9,13.6,2,5.7,7.4,False),(13.6,15.1,3,8.4,9.95,False),(15.1,20.5,0,7.0,10.0,False)],labels=[('Jacob',590,672,2.75,4.35,745),('Judah',240,672,3.4,4.35,315),('David',150,672,5.2,7.2,520),('The Prophets',185,672,7.6,10.6,360),('Bethlehem',1060,530,9.05,11.6)]),
 '14':dict(cuts=[(0,3.9,0,.2,3.2,False),(3.9,8.7,0,3.2,9.7,True),(8.7,12.7,1,1.3,5.1,False),(12.7,15.0,1,5.1,8.2,True),(15.0,17.5,1,8.2,10.0,True)],labels=[('Antipater',773,655,1.6,5.2),('Herod',430,655,2.45,5.2),('Bethlehem',935,596,15.0,17.5)]),
 '13':dict(cuts=[(0,9.35,0,.2,9.5,False),(9.35,12.65,1,2.6,5.9,False),(12.65,19.1,1,5.9,10.0,True)],labels=[('Herod the Edomite',430,655,1.0,4.3),('The Sanhedrin',905,672,10.3,13.2)]),
 # no verse: film seconds, which clip, clip seconds. True = carries straight on from the cut before
 '06':dict(cuts=[(0,6.15,0,.8,9.0,False),(6.15,14.0,1,0,7.5,False),(14.0,18.95,1,7.5,10.0,True)],labels=[('AD 70',640,640,8.25,11.3),('The Gospel Records',905,662,14.15,18.95)])}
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
            for g,u,v,dx in LAB:
                if u<t<v+.3: g=np.roll(g,int(dx*(t-u)/(v+.3-u)),1) if dx else g; q=g[...,3:]/255*min(1,(t-u)/.3,(v+.3-t)/.3); im=im*(1-q)+g[...,:3]*q
            im=im*(1-gate)+np.array([14,11,7],'float32')*gate
        im=im*min(1,1 if j else (t-a)/(.5 if a==0 else .25)+.02,1 if nj else (b-t)/(.45 if last else .25)); wr.stdin.write(np.clip(im,0,255).astype('uint8').tobytes())
    wr.stdin.close(); wr.wait(); print(out,round(END,2))
