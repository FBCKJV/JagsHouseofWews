# George reads each scene: python voice.py script.json <kokoro folder> <out folder> [part of parts]
# script.json comes from "node build.mjs --script". Free, local Kokoro voice bm_george at speed 0.92; needs kokoro-onnx, soundfile and ffmpeg.
import sys,json,re,subprocess,os,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
S=json.load(open(sys.argv[1]));K=sys.argv[2];O=sys.argv[3];part,parts=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (0,1)
only=sys.argv[6].split(',') if len(sys.argv)>6 else None
k=Kokoro(K+'/kokoro-v1.0.onnx',K+'/voices-v1.0.bin')
SAY=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/say.json')) # how a word is spelled for the voice alone; the page keeps the KJV
def spoken(t):
    t=re.sub(r'\b[A-Z]{2,}\b',lambda m:m.group(0).capitalize(),t)
    for a,b in SAY.items():t=re.sub(r'\b'+a+r'\b',b,t)
    return t
R=24000;gap=lambda s:np.zeros(int(R*s),np.float32)
for i,(id,segs) in enumerate(S.items()):
    if (i%parts!=part) if only is None else (id not in only):continue
    for j,seg in enumerate(segs):
        a=[gap(.5)]
        for t in seg:
            x,r=k.create(spoken(t),voice='bm_george',speed=.92,lang='en-gb');a+=[x.astype(np.float32),gap(.55)]
        w='%s/%s-%d.wav'%(O,id,j);sf.write(w,np.concatenate(a),R)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','24000','-ac','1','-c:a','libmp3lame','-b:a','32k','%s/%s-%d.mp3'%(O,id,j)],check=True)
        print(id,j,round(len(np.concatenate(a))/R,1),flush=True)
