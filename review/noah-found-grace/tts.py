import json,os,sys,re,numpy as np,soundfile as sf
from script import *; from kokoro_onnx import Kokoro
k=Kokoro('voice-model/kokoro-v1.0.onnx','voice-model/voices-v1.0.bin'); os.makedirs('audio',exist_ok=True)
only=set(a for a in sys.argv[1:] if a[0]!='-'); n=0
FIX=[('ɐswɪdʒd','ɐswˈeɪdʒd'),('dʒˈafəθ','dʒˈeɪfəθ')]
hit=set()
for id,act,name,segs in SHOTS:
    if only and id not in only: continue
    for i,s in enumerate(segs):
        if s['k']=='p': continue
        if '--sounds' in sys.argv: print(id,i,k.tokenizer.phonemize(voice(s['t']),'en-gb')); continue
        p=k.tokenizer.phonemize(voice(s['t']),'en-gb')
        for a_,b_ in FIX:
            if a_ in p: hit.add(a_); p=p.replace(a_,b_)
        a,sr=k.create(p,is_phonemes=True,voice='bm_george',speed=.92,lang='en-gb'); sf.write(f'audio/{id}_{i}.wav',a,sr); n+=len(a)/sr
print('speech seconds',round(n,1))
print('sounds fixed',len(hit),'of',len(FIX))
