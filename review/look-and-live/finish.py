"""Look and Live: sets a Flow clip to George's voice, with a silent-era card for each verse.
python3 finish.py <scene> <clip.mp4> <out.mp4> <folder with the two kokoro voice files>
Uses the card, fonts and look of the cartoon-film skill. Verse text comes from the KJV."""
import sys,re,pathlib,subprocess as sp,numpy as np
from PIL import Image,ImageDraw,ImageFilter
H=pathlib.Path(__file__).resolve().parent; R=H.parents[1]; K=R/'.claude/skills/cartoon-film/starter'
sys.path[:0]=[str(K),str(R/'tools')]
from card import card
import find_corrections as fc
W,HH,F=1280,720,24
# scene: lead = seconds before he speaks; clip = seconds of the clip shown before (and after) each card; tail = picture after the last words
# say: a line to speak, or (book, chapter, verse, words read from it or None for the whole verse)
SC={
 '01':dict(lead=1.2,clip=[(0,8)],tail=1.5,bg=2.2,say=["The Lord brought Israel out of Egypt. He fed them with bread from heaven. And still, they looked down, and complained."]),
 '03':dict(lead=1.6,clip=[(0,5.2),(5.2,8)],tail=2.6,bg=1.8,say=["And so His wrath was revealed against them.",('Numbers',21,6,None)]),
}
FIX=[]   # sounds George gets wrong: (what he says, what he should say)
def verse(b,c,v,frag):
    t=re.sub(r'[\[\]¶*]','',fc.load_kjv()[(b,c,v)]).strip()
    if frag is None: return t,t
    assert frag in t,(b,c,v,frag)
    return frag,('' if t.startswith(frag) else '… ')+frag+('' if t.endswith(frag) else ' …')
if __name__=='__main__':
    from kokoro_onnx import Kokoro
    sid,clip,out,model=sys.argv[1:5]; p=SC[sid]; k=Kokoro(f'{model}/kokoro-v1.0.onnx',f'{model}/voices-v1.0.bin')
    f6,f7=str(K/'crimson-pro-600.ttf'),str(K/'crimson-pro-700.ttf')
    T=[]; V=[]; t=0.; at=p['lead']; n=0
    for s in p['say']:
        say,show=(s,None) if isinstance(s,str) else verse(*s)
        ph=k.tokenizer.phonemize(say.replace('LORD','Lord'),'en-gb')
        for a,b in FIX: ph=ph.replace(a,b)
        a,sr=k.create(ph,is_phonemes=True,voice='bm_george',speed=.92,lang='en-gb'); d=len(a)/sr
        if show:
            if at-.3>t: T.append((t,at-.3,None,*p['clip'][n])); n+=1; t=at-.3
            T.append((t,at+d+.5,card(show,f'{s[0]} {s[1]}:{s[2]}',f6,f7),0,0)); t=at+d+.5
        V.append((at,a)); at+=d+(.9 if show is None else .8); last=at
    END=(t if T and T[-1][2] is not None else V[-1][0]+len(V[-1][1])/sr)+p['tail']
    if n<len(p['clip']): T.append((t,END,None,*p['clip'][n]))
    print([(round(a,2),round(b,2),'card' if c is not None else (x,y)) for a,b,c,x,y in T])
    buf=np.zeros(int(END*sr)+1,'float32')
    for a,w in V: i=int(a*sr); buf[i:i+len(w)]+=w[:len(buf)-i]
    raw=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',clip,'-vf',f'scale={W}:{HH}','-f','rawvideo','-pix_fmt','rgb24','-']),'uint8').reshape(-1,HH,W,3)
    g=Image.new('L',(W,HH),255); ImageDraw.Draw(g).rounded_rectangle((16,10,W-16,HH-10),105,fill=0); g=np.asarray(g.filter(ImageFilter.GaussianBlur(13))).astype('float32')[...,None]/255
    q=[]
    for i,(a,b,c,x,y) in enumerate(T):
        d=b-a
        if c is not None: q.append(f'anullsrc=r=48000:cl=stereo,atrim=0:{d:.3f}[s{i}]')
        else: q.append(f'[1:a]atrim={x}:{y},asetpts=PTS-STARTPTS,atempo={max(.5,(y-x)/d):.4f},aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={d:.3f},atrim=0:{d:.3f},afade=in:d=0.35,afade=out:st={d-.45:.3f}:d=0.45[s{i}]')
    q.append(''.join(f'[s{i}]' for i in range(len(T)))+f"concat=n={len(T)}:v=0:a=1,volume={p['bg']}[bg]")
    q.append(f'[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.9,apad=whole_dur={END},asplit[w][k];[bg][k]sidechaincompress=threshold=0.03:ratio=5:attack=60:release=450[d];[d][w]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-16:TP=-1.5[a]')
    import soundfile as sf,tempfile; vf=tempfile.mktemp('.wav'); sf.write(vf,buf,sr)
    wr=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{HH}','-r',str(F),'-i','-','-i',clip,'-i',vf,'-filter_complex',';'.join(q),'-map','0:v','-map','[a]','-t',f'{END}','-pix_fmt','yuv420p','-c:v','libx264','-crf','19','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',out],stdin=sp.PIPE)
    rng=np.random.default_rng(4)
    for i in range(int(END*F)):
        t=i/F; a,b,c,x,y=next(z for z in T if z[1]>t or z is T[-1]); lastp=b==T[-1][1]
        if c is not None: im=np.roll(c+rng.normal(0,3,(HH,W,1))+4*np.sin(i*1.7),int(rng.integers(0,2)),0)
        else:
            im=raw[min(len(raw)-1,int((x+(t-a)/(b-a)*(y-x))*F))].astype('float32')@np.array([.31,.6,.09],'float32')   # no brown
            im=im[...,None]*np.array([1.02,.997,.90],'float32'); im=im*(1-g)+np.array([14,11,7],'float32')*g
        im=im*min(1,(t-a)/(.5 if a==0 else .25)+.02,(b-t)/(.45 if lastp else .25)); wr.stdin.write(np.clip(im,0,255).astype('uint8').tobytes())
    wr.stdin.close(); wr.wait(); print(out,round(END,2))
