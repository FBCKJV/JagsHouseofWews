import json,soundfile as sf,numpy as np
from script import SHOTS,WHOLE,TITLE_AFTER
def q(s):
    if s['k']!='v' or s['ref'] in WHOLE: return s
    x=s['t']; x='… '+x if s['mid'] else x
    return dict(s,q=x if x[-1]=='.' else x+' …')
T=0;out=[];sr=24000;mix=[]
S=list(SHOTS); S.insert(TITLE_AFTER,('T0','Title','Title card',[]))
for id,act,name,segs in S:
    t=.7 if segs else 0; L=[]
    for i,s in enumerate(segs):
        a,_=sf.read(f'audio/{id}_{i}.wav',dtype='float32'); d=len(a)/sr
        L.append(dict(dict(q=s['t']),**q(s),a=round(t,3),b=round(t+d,3))); mix.append((T+t,a)); t+=d+.3
    dur=(t+.7) if segs else (3.2 if id=='T0' else 2.6)
    out.append(dict(id=id,act=act,name=name,start=round(T,3),dur=round(dur,3),segs=L)); T+=dur
buf=np.zeros(int(T*sr)+1,'float32')
for t,a in mix: i=int(t*sr); buf[i:i+len(a)]+=a[:len(buf)-i]
for o in out:
    if o['segs']:
        i=int(o['start']*sr); a=int(o['segs'][0]['a']*sr); b=int(o['segs'][-1]['b']*sr); sf.write(f"audio/{o['id']}.wav",buf[i+a:i+b],sr)
sf.write('voice.wav',buf,sr); json.dump(dict(total=T,shots=out),open('timing.json','w'),ensure_ascii=False)
print(T,[(o['id'],o['dur']) for o in out])
