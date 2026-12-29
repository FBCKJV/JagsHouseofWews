"""Chris's Flow clips (3 s, 1280x720).  python flow.py big <folder> name clip step last x y w h : part of a clip redrawn four times as large (upscale.py's model), saved as <folder>/<name>.npy"""
import sys,subprocess,numpy as np
from multiprocessing import get_context
sys.path.insert(0,'.')
def clip(n): return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'gif/{n}.mp4','-f','rawvideo','-pix_fmt','gray','-']),'uint8').reshape(-1,720,1280)
def job(a):
    import torch; torch.set_num_threads(1); from gifclip import load
    n,step,last,x,y,w,h,i=a; v=clip(n)[:last:step]; net=load(); o=[]
    with torch.inference_mode():
        for k in range(i,len(v),4): o.append((k,(net(torch.from_numpy(v[k,y:y+h,x:x+w].copy()).float()[None,None].expand(1,3,-1,-1)/255)[0].mean(0).clamp(0,1)*255).byte().numpy()))
    return o
if __name__=='__main__':
    D,name,n=sys.argv[2:5]; q=[int(v) for v in sys.argv[5:]]
    with get_context('spawn').Pool(4) as p: r=sum(p.map(job,[(n,*q,i) for i in range(4)]),[])
    np.save(f'{D}/{name}.npy',np.stack([y for _,y in sorted(r,key=lambda z:z[0])]))
