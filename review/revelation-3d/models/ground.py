# Stone, fire and the first house, from the author's own sheets:
# python ground.py <gold street> <twelve foundations> <pit mouth> <lake of fire> <scorched rock> <house>
import sys,os,json
import numpy as np
from PIL import Image
from scipy import ndimage as nd
here=os.path.dirname(os.path.abspath(__file__));A=sys.argv[1:]
def load(p):return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def save(a,n,size,q=80):Image.fromarray(a.clip(0,255).astype(np.uint8)).resize(size,Image.LANCZOS).save(f'{here}/{n}.jpg',quality=q)
def even(a,s=.16):
    # one brightness from edge to edge, so the repeats do not show
    l=a.mean(2);b=nd.gaussian_filter(l,s*a.shape[0],mode='wrap');return a*(b.mean()/b)[...,None]
save(even(load(A[0])),'gold',(1024,1024));save(load(A[1]),'found',(1536,864));save(load(A[3]),'lava',(1024,1024));save(even(load(A[4])),'scorch',(1024,1024))
# the mouth of the pit: its top view, the outline of its stones, and their heights by their brightness
im=load(A[2]);k=im.shape[1]/2000;t=im[int(320*k):int(930*k),int(1330*k):int(1950*k)];m=nd.binary_fill_holes(nd.binary_opening((t.max(2)<150)|(t.max(2)-t.min(2)>60),iterations=2));l,n=nd.label(m);m=l==1+int(np.argmax(nd.sum(m,l,range(1,n+1))))
cy,cx=nd.center_of_mass(m);N=120;ang=np.arange(N)/N*2*np.pi;rr=np.arange(0,400*k)
rim=np.array([rr[nd.map_coordinates(m.astype(float),[cy+rr*np.sin(a),cx+rr*np.cos(a)],order=1)>.5].max() for a in ang]);R=rim.max()
i=nd.distance_transform_edt(~nd.binary_erosion(m,iterations=3),return_distances=False,return_indices=True);t=t[i[0],i[1]]
L=nd.gaussian_filter(t.mean(2),3*k);T=np.linspace(.6,1,9);h=[[float(np.clip((nd.map_coordinates(L,[[cy+q*rim[j]*np.sin(a)],[cx+q*rim[j]*np.cos(a)]],order=1)[0]-22)/50,0,1)) for q in T] for j,a in enumerate(ang)]
w=int(R*1.02);p=np.pad(t,((w,w),(w,w),(0,0)),mode='edge')[int(cy):int(cy)+2*w,int(cx):int(cx)+2*w];save(p,'pit',(768,768),84)
json.dump(dict(rim=[round(float(v/R),3) for v in rim],h=[[round(v,2) for v in r] for r in h]),open(here+'/pit.json','w'),separators=(',',':'))
# the house: its three views side by side, white taken out
im=load(A[5]);k=im.shape[1]/2000;c=im[int(385*k):int(915*k),int(60*k):int(1940*k)];m=(c.max(2)-c.min(2)>22)|(c.max(2)<150);i=nd.distance_transform_edt(~nd.binary_erosion(m,iterations=2),return_distances=False,return_indices=True);save(c[i[0],i[1]],'house',(1536,432),84)
