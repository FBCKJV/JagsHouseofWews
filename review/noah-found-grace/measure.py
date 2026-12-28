"""Where George puts the weight in each line: python measure.py <folder> <scenes…>  -> prints the strongest word beside the one directed."""
import sys,re,json,numpy as np,soundfile as sf,parselmouth
from faster_whisper import WhisperModel
from direction import lines
_m=None
N=lambda w: re.sub(r"[^a-z]",'',w.lower().replace('’',''))
def words(a,sr,ref):
    """time of every word of the line (whisper's timings, matched back to the real words)"""
    global _m; import difflib
    _m=_m or WhisperModel('small.en',compute_type='int8',cpu_threads=1)
    n=int(len(a)*16000/sr); b=np.interp(np.arange(n)*sr/16000,np.arange(len(a)),a).astype('float32')
    W=[w for s in _m.transcribe(b,beam_size=5,word_timestamps=True,initial_prompt=ref)[0] for w in s.words]
    R=ref.split(); out=[None]*len(R)
    for t,i1,i2,j1,j2 in difflib.SequenceMatcher(None,[N(x) for x in R],[N(w.word) for w in W]).get_opcodes():
        if t=='equal': 
            for k in range(i2-i1): out[i1+k]=(W[j1+k].start,W[j1+k].end)
        elif t=='replace' and i2-i1==j2-j1:
            for k in range(i2-i1): out[i1+k]=(W[j1+k].start,W[j1+k].end)
    return R,out,' '.join(w.word.strip() for w in W)
def f0(a,sr):
    p=parselmouth.Sound(a.astype('float64'),sr).to_pitch_ac(time_step=.005,pitch_floor=60,pitch_ceiling=260); return p.xs(),p.selected_array['frequency']
def peaks(a,sr,T):
    x,f=f0(a,sr); v=f>0; base=np.median(f[v]); out=[]
    for t in T:
        if not t: out.append(None); continue
        k=(x>=t[0]-.02)&(x<=t[1]+.02)&v; out.append(12*np.log2(np.percentile(f[k],90)/base) if k.sum()>4 else None)
    return out
if __name__=='__main__':
    d=sys.argv[1]; only=set(sys.argv[2:]); ok=n=0
    for id,i,s,m,t in lines():
        if only and id not in only: continue
        a,sr=sf.read(f'{d}/{id}_{i}.wav',dtype='float32'); k=0; bad=[]
        ref=' '.join(t.replace('*','').replace('|',' ').split()); R,T,h=words(a,sr,ref); P=peaks(a,sr,T)
        for ph in t.split('|'):                # each breath group has its own strongest word
            w=ph.split(); idx=range(k,k+len(w)); k+=len(w); foc=[j for j,x in zip(idx,w) if '*' in x]; pp=[(P[j],j) for j in idx if P[j] is not None]
            if not pp or not foc: continue
            n+=1; top=max(pp)[1]; ff=max((P[j] for j in foc if P[j] is not None),default=-99)
            if top in foc or ff>=max(pp)[0]-(1.5 if foc[-1]==idx[-1] else .3): ok+=1
            else: bad.append(f"{R[top]}({max(pp)[0]:.1f}) over {'/'.join(R[j] for j in foc)}({ff:.1f})")
        if bad: print(id,i,'; '.join(bad))
    print('RESULT',ok,n)
