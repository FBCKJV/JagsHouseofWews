import numpy as np,soundfile as sf,sys,re,difflib,os
from script import *; from faster_whisper import WhisperModel
m=WhisperModel('small.en',compute_type='int8',cpu_threads=1); only=set(sys.argv[1:])
def load(p):
    a,sr=sf.read(p,dtype='float32'); n=int(len(a)*16000/sr); return np.interp(np.arange(n)*sr/16000,np.arange(len(a)),a).astype('float32')
N=lambda t: re.sub(r"[^a-z0-9 ]",'',t.lower().replace('-',' ').replace('’','')).split()
for id,act,name,segs in SHOTS:
    if only and id not in only: continue
    for i,s in enumerate(segs):
        if s['k']=='p': continue
        h=' '.join(x.text for x in m.transcribe(load(f'audio/{id}_{i}.wav'),beam_size=5)[0])
        a,b=N(voice(s['t'])),N(h)
        d=[(' '.join(a[o[1]:o[2]]),' '.join(b[o[3]:o[4]])) for o in difflib.SequenceMatcher(None,a,b).get_opcodes() if o[0]!='equal']
        print(id,i,'OK' if not d else d)
