"""voice.wav and timing.json, with the quiet stretches (P) held in place: python timing.py"""
import json,soundfile as sf,numpy as np
from script import SHOTS,WHOLE,TITLE_AFTER,NAME
def q(s):
    if s['k']!='v' or s['ref'] in WHOLE: return s['t']
    x=('… ' if s['mid'] else '')+s['t']
    return x if x[-1]=='.' else x+' …'
T=0;out=[];sr=24000;mix=[]
S=list(SHOTS); S.insert(TITLE_AFTER,('T0','Title',NAME,[]))
for id,act,name,segs in S:
    t=.8 if segs else 0; L=[]
    for i,s in enumerate(segs):
        if s['k']=='p': d=s['sec']
        else: a,_=sf.read(f'audio/{id}_{i}.wav',dtype='float32'); d=len(a)/sr; mix.append((T+t,a))
        # a verse card stays up a little after George stops, so a new reader can finish it
        after={'v':1.3,'p':0,'l':1.8}.get(s['k'],.5)
        L.append(dict(s,q=q(s),a=round(t,3),b=round(t+d,3))); t+=d+after
    dur=t+.8 if segs else 4 if id=='T0' else 3.4
    out.append(dict(id=id,act=act,name=name,start=round(T,3),dur=round(dur,3),segs=L)); T+=dur
buf=np.zeros(int(T*sr)+1,'float32')
for t,a in mix: i=int(t*sr); buf[i:i+len(a)]+=a[:len(buf)-i]
sf.write('voice.wav',buf,sr); json.dump(dict(total=T,shots=out),open('timing.json','w'),ensure_ascii=False)
for o in out:   # one file for each scene, for hear.py and build.py
    if o['segs']: i=int(o['start']*sr); sf.write(f"audio/{o['id']}.wav",buf[i:i+int(o['dur']*sr)],sr)
act={}
for o in out: act[o['act']]=act.get(o['act'],0)+o['dur']
print(f'{int(T//60)}:{int(T%60):02d}',{k:f'{int(v//60)}:{int(v%60):02d}' for k,v in act.items()})
