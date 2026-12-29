"""Sudden jumps or frozen pictures inside a shot, which a contact sheet cannot show: python jumps.py 05 30 (cuts, lightning and the iris are meant)"""
import sys,subprocess,numpy as np
sys.path.insert(0,'.'); from scene import SHOTS
for id in sys.argv[1:]:
    for f in dict.fromkeys(q[0] for q in SHOTS[id]):
        v=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'out/{f}.mp4','-vf','scale=320:180,format=gray','-f','rawvideo','-']),'uint8').reshape(-1,180,320).astype('float32')
        d=np.abs(np.diff(v,axis=0)).mean((1,2)); m=np.median(d[d>0]) if (d>0).any() else 0; b=v.mean((1,2)); k=int(d.argmax())
        if d.max()>max(6,5*m): print(f,'jump %.1f (usual %.1f) at %.2f s'%(d.max(),m,(k+1)/24))
        if m<.12: print(f,'nearly still %.2f'%m)
