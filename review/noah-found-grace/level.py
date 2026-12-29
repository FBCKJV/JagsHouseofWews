"""Before joining: George at one level in every scene. python level.py -> out/level/*.mp4 (picture untouched) and the order for join.py"""
import json,subprocess,os,numpy as np
from concurrent.futures import ThreadPoolExecutor as P
os.makedirs('out/level',exist_ok=True); SR=16000; WANT=-19.
T={s['id']:s for s in json.load(open('timing.json'))['shots']}
def pcm(f): return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f,'-af','pan=mono|c0=.5*c0+.5*c1','-ar',str(SR),'-f','f32le','-']),'float32')
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
def one(id):
    if id not in T or not any(g['k']!='p' for g in T[id]['segs']) : return id,f'out/{"title" if id=="T0" else id}.mp4',0
    f=f'out/scene-{id}.mp4'; a=pcm(f); w=[]
    for g in T[id]['segs']:
        if g['k']=='p': continue
        x=a[int(g['a']*SR):int(g['b']*SR)]; w+=[x[i:i+1600] for i in range(0,len(x)-1600,1600)]
    e=np.array([np.mean(x**2) for x in w]); e=e[e>np.max(e)*.003]; v=10*np.log10(e.mean()); q=max(-5,min(5,WANT-v)); o=f'out/level/{id}.mp4'
    subprocess.check_call(['ffmpeg','-v','error','-y','-i',f,'-c:v','copy','-af',f'volume={q:.2f}dB,alimiter=limit=.84:level=0:attack=3:release=60','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',o]); return id,o,(round(v,1),round(q,1))
ids=list(T)
with P(4) as p: r=list(p.map(one,ids))
print([(a,c) for a,_,c in r]); open('out/level/order.txt','w').write(' '.join([b for _,b,_ in r]+['out/end.mp4'])); print(open('out/level/order.txt').read())
