"""George, directed: python voice.py [scenes…]  -> audio/<scene>_<line>.wav, following direction.py.
1. Each breath group is spoken on its own, at the speed of its mood, with the stress mark on the marked words.
2. The timing of every word is found (measure.py), then the pitch is reshaped: marked words rise, are a little longer and louder,
   and words that were stealing the weight (nearly always the first ones) come down. Everything else is left as he said it."""
import sys,re,os,numpy as np,soundfile as sf,parselmouth
from parselmouth.praat import call
from kokoro_onnx import Kokoro
from script import voice
from direction import lines,MOODS
from measure import words,f0
FIX=[('ɡˈeɪv nˈəʊʌ ðə','ɡˈeɪv nˈəʊə, ðə'),('ɐswɪdʒd','ɐswˈeɪdʒd'),('dʒˈafəθ','dʒˈeɪfəθ')]
RISE={'Was it because he was good enough?','And the people outside?','Had the flood made man good again?'}   # yes-or-no questions go up at the end
VOW='aeiouæɐɑɒɔəɛɜɪʊʌ'
k=None
def bare(p): return p.replace('ˈ','').replace('ˌ','')
def stress(p,word,nth):
    """put the main stress on this word's sounds"""
    b=bare(k.tokenizer.phonemize(word,'en-gb')).strip(' .,;:?!'); idx=[i for i,c in enumerate(p) if c not in 'ˈˌ']; q=bare(p); at=-1
    for _ in range(nth+1):
        at=q.find(b,at+1)
        while at>0 and q[at-1].isalpha() and q.find(b,at+1)>0 and q[at-1]!=' ': at=q.find(b,at+1)
    if at<0: return p,False
    s,e=idx[at],idx[at+len(b)-1]+1; s0=s-1 if s and p[s-1] in 'ˈˌ' else s; w=p[s0:e]
    if 'ˈ' in w: return p,True
    if 'ˌ' in w: w=w.replace('ˌ','ˈ',1)
    else: j=next((j for j,c in enumerate(w) if c in VOW),0); w=w[:j]+'ˈ'+w[j:]
    return p[:s0]+w+p[e:],True
def steady(x,f):
    """the pitch reading, mended: a point an octave off is put back, any other that no voice could reach is dropped (it made George croak or yelp)"""
    v=f>0; s=np.full(len(f),np.nan); s[v]=12*np.log2(f[v]/np.median(f[v])); o=s.copy(); W=24
    for i in np.where(v)[0]:
        near=o[max(0,i-W):i+W+1]; c=np.nanmedian(near); d=o[i]-c
        if abs(d)>5.5: s[i]=next((o[i]+k for k in (12,-12) if abs(o[i]+k-c)<3),np.nan)
    ok=~np.isnan(s); e=np.flatnonzero(np.diff(np.r_[0,ok.astype(int),0]))
    for p,q in zip(e[::2],e[1::2]):
        if q-p<4: s[p:q]=np.nan                     # a stray blip
        else: s[p:q]=[np.median(s[max(p,k-3):min(q,k+4)]) for k in range(p,q)]
    return np.where(np.isnan(s),0,np.median(f[v])*2**(np.nan_to_num(s)/12))
def shape(a,sr,W,foc,mood,rise):
    _,mp,rng=MOODS[mood]; R,T,_=words(a,sr,' '.join(W)); x,f=f0(a,sr); f=steady(x,f); v=f>0
    if v.sum()<8: return a
    base=np.median(f[v]); st=np.zeros(len(f)); st[v]=12*np.log2(f[v]/base); n=len(W); last=n-1
    def pk(j):
        if not T[j]: return None
        m=(x>=T[j][0]-.02)&(x<=T[j][1]+.02)&v; return np.percentile(st[m],90) if m.sum()>4 else None
    P=[pk(j) for j in range(n)]; sh=np.zeros(len(x)); goal={}
    for j in foc:
        if P[j] is None: continue
        g=2.8 if j==last and n>1 else 4.4; goal[j]=P[j]+np.clip(g-P[j],0,2.4)       # more than this and he stops sounding like a man talking
    if goal:
        top=max(goal.values())
        for j in range(n):
            if P[j] is None: continue
            d=goal[j]-P[j] if j in goal else (np.clip((top-1.2)-P[j],-2.4,0) if P[j]>top-1.4 else 0)
            m=(x>=T[j][0])&(x<=T[j][1]); sh[m]=d
        # words with no timing lean on their neighbours; then smooth so nothing jumps
        g=np.exp(-.5*(np.arange(-36,37)/14.)**2); sh=np.convolve(np.pad(sh,36,'edge'),g/g.sum(),'valid')
    if rise and T[last]:
        t0=T[last][0]; sh+=np.clip((x-t0)/max(.12,T[last][1]-t0),0,1)*4.0
    new=np.where(v,st*rng+sh+mp,0)
    s=parselmouth.Sound(a.astype('float64'),sr); M=call(s,'To Manipulation',.01,60,260); pt=call(M,'Extract pitch tier'); call(pt,'Remove points between',0,s.duration)
    for t,q,ok in zip(x[::2],new[::2],v[::2]):
        # no floor near his low notes: one at -9 made the end of nearly every sentence drone on a single note
        if ok: call(pt,'Add point',float(t),float(base*2**(np.clip(q,-15,6.5)/12)))
    call([pt,M],'Replace pitch tier')
    dt=call(M,'Extract duration tier'); call(dt,'Remove points between',0,s.duration); call(dt,'Add point',0.0,1.0)
    for j in sorted(goal):
        t0,t1=T[j]; 
        if t1-t0<.08: continue
        for t,q in ((t0-.012,1.0),(t0+.012,1.13),(t1-.012,1.13),(t1+.012,1.0)): call(dt,'Add point',float(max(.001,t)),q)
    call([dt,M],'Replace duration tier')
    gain=np.zeros(len(a)); 
    for j in range(n):
        if T[j] and P[j] is not None: gain[int(T[j][0]*sr):int(T[j][1]*sr)]=1.6 if j in goal else (-1.2 if goal and P[j]>max(goal.values())-1.4 else 0)
    w=int(.05*sr); gain=np.convolve(gain,np.hanning(w)/np.hanning(w).sum(),'same'); s2=parselmouth.Sound(a.astype('float64')*10**(gain/20),sr); 
    M2=call(s2,'To Manipulation',.01,60,260); call([pt,M2],'Replace pitch tier'); call([dt,M2],'Replace duration tier')
    return call(M2,'Get resynthesis (overlap-add)').values[0].astype('float32')
if __name__=='__main__':
    k=Kokoro('voice-model/kokoro-v1.0.onnx','voice-model/voices-v1.0.bin'); os.makedirs('audio',exist_ok=True); only=set(sys.argv[1:]); miss=[]
    for id,i,s,m,t in lines():
        if only and id not in only: continue
        out=[]; sr=24000
        for g in t.split('|'):
            W=g.split(); foc=[j for j,x in enumerate(W) if '*' in x]; W=[x.replace('*','') for x in W]; g=' '.join(W)
            p=k.tokenizer.phonemize(voice(g),'en-gb')
            for a_,b_ in FIX: p=p.replace(a_,b_)
            for j in foc:
                w=re.sub(r"[^\w’']",'',voice(W[j]+' ')); same=[re.sub(r"[^\w’']",'',x).lower() for x in W[:j]].count(w.lower()); p,ok=stress(p,w,same)
                if not ok: miss.append((id,i,W[j]))
            a,sr=k.create(p,is_phonemes=True,voice='bm_george',speed=MOODS[m][0],lang='en-gb')
            a=shape(a,sr,W,foc,m,g in RISE); nz=np.where(np.abs(a)>.006)[0]; a=a[max(0,nz[0]-500):nz[-1]+1400]
            if out: out.append(np.zeros(int(.38*sr),'float32'))
            out.append(a)
        a=np.concatenate(out); a*=min(1,.95/np.abs(a).max()); sf.write(f'audio/{id}_{i}.wav',a,sr)
    if miss: print('no stress mark placed:',miss)
