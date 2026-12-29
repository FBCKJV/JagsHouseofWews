"""python upscale.py gif/18.gif 18.npy : every drawing of a GIF redrawn at 2560x1440, saved for walk.py, animals.py, hammer.py and tortoises.py. Four at a time, about 40 seconds."""
import sys,torch,numpy as np,cv2; from multiprocessing import get_context
from PIL import Image
sys.path.insert(0,'.')
def job(a):
    torch.set_num_threads(1); from gifclip import load
    net=load(); im=Image.open(a[0]); o=[]
    with torch.inference_mode():
        for k in range(a[1],im.n_frames,4):
            im.seek(k); g=cv2.bilateralFilter(np.array(im.convert('L')),5,14,2)
            o.append((k,(net(torch.from_numpy(g).float()[None,None].expand(1,3,-1,-1)/255)[0].mean(0).clamp(0,1)*255).byte().numpy()))
    return o
if __name__=='__main__':
    with get_context('spawn').Pool(4) as p: r=sum(p.map(job,[(sys.argv[1],i) for i in range(4)]),[])
    np.save(sys.argv[2],np.stack([y for _,y in sorted(r,key=lambda q:q[0])]))
