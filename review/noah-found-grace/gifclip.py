"""A GIF made free in Gemini -> a film-size clip: python gifclip.py in.gif out.mp4 [model.pth]
Redraws each frame sharp at 1280x720 with Real-ESRGAN's small cartoon model (realesr-animevideov3.pth, from its GitHub releases, free, runs here), black and white.
Each GIF drawing is held for as long as the GIF held it, on a 24 fps film: ten drawings a second, like an old cartoon."""
import sys,subprocess,numpy as np,torch,cv2
from torch import nn
from PIL import Image
class Net(nn.Module):
    def __init__(s,f=64,n=16):
        super().__init__(); b=[nn.Conv2d(3,f,3,1,1),nn.PReLU(f)]
        for _ in range(n): b+=[nn.Conv2d(f,f,3,1,1),nn.PReLU(f)]
        s.body=nn.ModuleList(b+[nn.Conv2d(f,48,3,1,1)]); s.up=nn.PixelShuffle(4)
    def forward(s,x):
        y=x
        for l in s.body: y=l(y)
        return s.up(y)+nn.functional.interpolate(x,scale_factor=4,mode='nearest')
def load(model=None):
    net=Net(); net.load_state_dict(torch.load(model or 'voice-model/realesr-animevideov3.pth',map_location='cpu',weights_only=True)['params']); return net.eval()
def drawings(src,model=None):
    """each drawing of the GIF, grey, four times its size (2560x1440), with how long it is held in seconds"""
    net=load(model); im=Image.open(src)
    with torch.inference_mode():
        for k in range(im.n_frames):
            im.seek(k); g=cv2.bilateralFilter(np.array(im.convert('L')),5,14,2)   # the GIF's speckle
            x=torch.from_numpy(g).float()[None,None].expand(1,3,-1,-1)/255
            yield (net(x)[0].mean(0).clamp(0,1)*255).byte().numpy(),(im.info.get('duration') or 100)/1000
def film(out):
    return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s','1280x720','-r','24','-i','-','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
if __name__=='__main__':
    src,out=sys.argv[1:3]; w=film(out); t=0.; done=0; n=0
    for y,d in drawings(src,*sys.argv[3:4]):
        t+=d; n+=1; y=cv2.resize(y,(1280,720),interpolation=cv2.INTER_AREA)
        while done<round(t*24): w.stdin.write(y.tobytes()); done+=1
    w.stdin.close(); w.wait(); print(out,n,'drawings',round(t,1),'s')
