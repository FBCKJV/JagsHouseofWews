"""Scene 32b from Chris's picture (sheets/art/32b.jpg), which is sharper than its GIF: python scoffers.py <folder> [shot]
Nobody is cut out. Each scoffer's head and shoulders shake where they stand; the young man only breathes and blinks."""
import sys,os,numpy as np,cv2
from shut import film,put,cam,ease
D=sys.argv[1]; F=24; B=cv2.imread('sheets/art/32b.jpg',0).astype('float32'); H,W=B.shape
X,Y=np.meshgrid(np.arange(W,dtype='float32'),np.arange(H,dtype='float32'))
WHO=[(235,430,120,190,7),(250,640,170,170,9),(640,630,120,170,8),(800,570,85,140,7),(1205,590,125,150,9),(1480,620,120,150,7),(1630,600,85,150,8),(1870,570,95,170,7),(1810,780,110,140,8)]      # head and shoulders: x,y, half width, half height, how far
HOLD=1/(1+np.exp(np.clip((np.abs(X-1000)-150)/9,-40,40)))                                  # nothing moves where the young man is
G=[np.exp(-(((X-x)/(w*1.05))**2+((Y-y)/(h*1.05))**2)**2)*(1-HOLD) for x,y,w,h,_ in WHO]
N=np.maximum(1,sum(G))
def blink(y,z=1.,ox=0,oy=0):
    for ex in (974,1027):
        p=lambda u,v:(int((u-ox)*z*16),int((v-oy)*z*16)); q=lambda v:int(v*z*16); sk=float(np.median(y[int((512-oy)*z):int((516-oy)*z),int((ex-8-ox)*z):int((ex+8-ox)*z)]))
        cv2.ellipse(y,p(ex,488),(q(13),q(16)),0,0,360,sk,-1,cv2.LINE_AA,4); cv2.ellipse(y,p(ex,488),(q(12),q(7)),0,15,165,30,max(2,int(3*z)),cv2.LINE_AA,4)
    return y
def crowd(t,shut=False,k=1.):
    dx=np.zeros((H,W),'float32'); dy=dx.copy()
    for j,(x,y,w,h,a) in enumerate(WHO):
        r=2*np.pi*(2.55+.23*((j*37)%7)/6); u=t*r+j*1.9; big=.55+.45*np.sin(t*(1.1+.13*j)+j*2.3); g=G[j]/N*k*big; dy+=g*a*np.sin(u); dx+=g*a*.55*np.sin(u/2+j)*np.clip((y+h-Y)/h,0,2)
    y=cv2.remap(blink(B.copy()) if shut else B,X+dx,Y+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return y
def run(name,T,fn):
    w=film(name)
    for i in range(int(round(T*F))): put(w,fn(i/F,i))
    w.stdin.close(); w.wait(); print(name,T)
closed=lambda t,L:any(a<t<a+.15 for a in L)
def a():                                                                   # the Bible in his hands, then his face
    p=D+'/32b-close.npy'
    if not os.path.exists(p):
        import torch; from gifclip import load; net=load()
        with torch.inference_mode(): np.save(p,(net(torch.from_numpy(B[340:860,790:1210])[None,None].expand(1,3,-1,-1)/255)[0].mean(0).clamp(0,1)*255).numpy())
    C=np.load(p); Q=blink(C.copy(),4.,790,340)
    run('32b-a-his-bible',6.,lambda t,i:cam(Q if closed(t,(4.5,)) else C,(1000-790)*4,(690-175*ease((t-1.)/2.8)-340)*4+3*np.sin(t*1.7),(340+30*ease((t-1)/4))*4))
def b(): run('32b-b-scoffers',7.,lambda t,i:cam(crowd(t,closed(t,(3.6,))),1000,560+20*ease(t/6),1060+900*ease((t-.2)/4.6)))
def c(): run('32b-c-left',2.4,lambda t,i:cam(crowd(t+3),390+110*ease(t/2.4),610,760))
def d():
    s=np.exp(-(((X-1000)/190)**2+((Y-740)/420)**2)**1.5)
    def f(t,i):
        k=ease(t/3.2); y=crowd(t,closed(t,(5.4,)),k=1-ease(t/2.2)); y=y*(1-.74*k*(1-s)); return cam(y,1000,330+260*ease((t-.8)/4.4),1500-560*ease((t-.8)/5.8))
    run('32b-d-the-day-of-judgment',7.6,f)
def e(): run('32b-e-good-cheer',7.2,lambda t,i:cam(crowd(t+9,closed(t,(2.2,5.2)),k=1-.45*ease(t/6)),1000,590-45*ease(t/6.6),1900-1080*ease((t-.6)/6.2)))
ALL=dict(a=a,b=b,c=c,d=d,e=e)
if __name__=='__main__':
    for n in sys.argv[2:] or ALL: ALL[n]()
