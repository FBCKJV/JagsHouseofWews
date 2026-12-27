# The trees of the land, from the author's own sheets: python trees.py <olive> <cypress>  ->  trees.webp (cut out) and trees.json (where each picture lies, and how broad it is for its height)
import sys,os,json
import numpy as np
from PIL import Image
from scipy import ndimage as nd
here=os.path.dirname(os.path.abspath(__file__));A=sys.argv[1:];W,H=2048,1024;o=np.zeros((H,W,4),np.uint8);J={}
def cut(p,n,x0,x1,y0,y1,at,h):
    t=np.asarray(Image.open(p).convert('RGB')).astype(np.float32);k=t.shape[1]/2000;b=t[int(y0*k):int(y1*k),int(x0*k):int(x1*k)];s=b.max(2)-b.min(2);m=((s>17)&(b.max(2)<232))|(b.max(2)<118)
    l,c=nd.label(nd.binary_dilation(m,iterations=2));z=nd.sum(m,l,range(1,c+1));m&=l==1+int(np.argmax(z));r=np.flatnonzero(m.any(1));q=np.flatnonzero(m.any(0));m=m[r[0]:r[-1]+1,q[0]:q[-1]+1];b=b[r[0]:r[-1]+1,q[0]:q[-1]+1]
    e=nd.distance_transform_edt(~nd.binary_erosion(m,iterations=1),return_distances=False,return_indices=True);b=b[e[0],e[1]];f=np.clip(nd.gaussian_filter(m.astype(float),1.1)*1.35,0,1);w=int(h*m.shape[1]/m.shape[0]);im=lambda a:np.asarray(Image.fromarray(a.clip(0,255).astype(np.uint8)).resize((w,h),Image.LANCZOS))
    x,y=at;fl=np.asarray(Image.fromarray(np.uint8(b.reshape(-1,3)[m.ravel()].mean(0))[None,None]).resize((1,1)))
    o[y:y+h,x:x+w]=np.dstack([im(b),im(f*255)]);foot=np.flatnonzero(m[-int(m.shape[0]*.12):].sum(0)>0);J[n]=[round(v,4) for v in map(float,(x/W,1-(y+h)/H,w/W,h/H,w/h,((foot[0]+foot[-1])/2)/m.shape[1]))];return x+w+6
x=cut(A[0],'of',36,676,304,910,(2,2),450);x=cut(A[0],'os',690,1312,304,910,(x,2),450);x=cut(A[0],'ot',1334,1960,304,922,(x,2),450)
x=cut(A[1],'cf',212,452,140,1067,(x,2),1016);cut(A[1],'cs',878,1118,140,1067,(x,2),1016);cut(A[1],'ct',1480,1848,378,756,(2,512),500)
Image.fromarray(o).save(here+'/trees.webp',quality=80);json.dump(J,open(here+'/trees.json','w'),separators=(',',':'));print(J,os.path.getsize(here+'/trees.webp')//1024)
