"""The finished scene against the script: python check.py 01 32b ...  George's words, how loud he is, and how loud the quiet between his lines is."""
import sys,json,re,subprocess,difflib,numpy as np
from faster_whisper import WhisperModel
from script import SHOTS,voice
N=lambda t: re.sub(r"[^a-z0-9 ]",'',t.lower().replace('-',' ').replace('’','').replace("'",'')).split()
m=WhisperModel('small.en',compute_type='int8',cpu_threads=1); T={s['id']:s for s in json.load(open('timing.json'))['shots']}; W={s[0]:s for s in SHOTS}
db=lambda x: round(20*np.log10(np.sqrt(np.mean(x**2))+1e-9),1)
for id in sys.argv[1:]:
    a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'out/scene-{id}.mp4','-ac','1','-ar','16000','-f','f32le','-']),'float32'); s=T[id]
    said=[(g['a'],g['b']) for g in s['segs'] if g['k']!='p']; b=N(' '.join(voice(g['t']) for g in W[id][3] if g['k']!='p')); h=[]
    for x,y in said: h+=N(' '.join(q.text for q in m.transcribe(a[max(0,int((x-.25)*16000)):int((y+.25)*16000)].copy(),beam_size=5)[0]))
    d=[(' '.join(b[o[1]:o[2]]),' '.join(h[o[3]:o[4]])) for o in difflib.SequenceMatcher(None,b,h).get_opcodes() if o[0]!='equal']
    k=np.zeros(len(a),bool)
    for x,y in said: k[int(x*16000):int(y*16000)]=1
    f=lambda g:np.mean([db(a[i:i+8000]) for i in range(0,len(a)-8000,8000) if g(k[i:i+8000])] or [np.nan])
    print(id,'length',round(len(a)/16000,2),'of',s['dur'],'| voice',round(f(np.all),1),'quiet',round(f(lambda z:not z.any()),1),'peak',round(float(abs(a).max()),2),'| words',len(b),'OK' if not d else d,flush=True)
