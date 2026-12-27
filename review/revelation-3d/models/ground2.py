# The earth and the skies, from the author's own sheets:
# python ground2.py <dry ground> <grass> <mountain rock> <sea> <storm clouds> <clouds of glory> <limestone> <tree of life from above and beneath>
import sys,os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
here=os.path.dirname(os.path.abspath(__file__));A=sys.argv[1:]
def load(p):return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def save(a,n,size,q=80):Image.fromarray(a.clip(0,255).astype(np.uint8)).resize(size,Image.LANCZOS).save(f'{here}/{n}',quality=q)
def even(a,s=.16,m='wrap'):l=a.mean(2);b=nd.gaussian_filter(l,s*a.shape[0],mode=m);return a*(b.mean()/b)[...,None]
def seamless(a,w=.12): # the edges melted into one another
    for ax in(0,1):
        n=a.shape[ax];k=int(n*w);a=np.moveaxis(a,ax,0);t=np.linspace(0,1,k)[:,None,None];h=a[:n-k].copy();h[:k]=a[:k]*t+a[n-k:]*(1-t);a=np.moveaxis(h,0,ax)
    return a
d=load(A[0]);save(even(d),'dry.jpg',(1024,1024),76);save(even(load(A[1])),'grass.jpg',(640,640),74);save(even(load(A[2])),'rock.jpg',(768,768),78)
save(even(seamless(even(load(A[3]),.2,'nearest'))),'sea.jpg',(768,768),82);save(even(load(A[6])),'lime.jpg',(768,768),82)
save(even(load(A[4]),.45,'nearest'),'storm.jpg',(1024,576),80)
# four billows of the clouds of glory, each with soft edges of its own
g=load(A[5]);k=g.shape[1]/1344;rng=np.random.default_rng(3);o=np.zeros((512,512,4),np.uint8);Y,X=np.mgrid[0:256,0:256]/255.*2-1
for i,(x,y,s) in enumerate([(20,300,400),(780,60,330),(880,430,320),(520,250,360)]):
    c=np.asarray(Image.fromarray(g[int(y*k):int((y+s)*k),int(x*k):int((x+s)*k)].astype(np.uint8)).resize((256,256),Image.LANCZOS)).astype(float)
    n=sum(nd.gaussian_filter(rng.normal(size=(256,256)),q)*q*w for q,w in((26,1.5),(12,1.),(5,.5)));l=c.mean(2);r=np.hypot(X,Y*1.12)+n*.34-(l-l.mean())/255*.5;a=np.clip((.86-r)/.42,0,1);a=a*a*(3-2*a)*np.clip((1-np.maximum(abs(X),abs(Y)))/.1,0,1);c=c*(222/np.percentile(l,70));o[i//2*256:i//2*256+256,i%2*256:i%2*256+256]=np.dstack([c.clip(0,255),a*255])
Image.fromarray(o).save(here+'/glory.webp',quality=82)
# the tree of life from above (its crown) and from beneath
t=load(A[7]);k=t.shape[1]/2000;o=np.zeros((512,1024,4),np.uint8)
for i,(x,y,r) in enumerate([(505,440,262),(1487,632,446)]):
    b=t[int((y-r)*k):int((y+r)*k),int((x-r)*k):int((x+r)*k)];m=(b.max(2)-b.min(2)>26)|(b.max(2)<120);m=nd.binary_opening(m,iterations=1);e=nd.distance_transform_edt(~nd.binary_erosion(m,iterations=1),return_distances=False,return_indices=True);b=b[e[0],e[1]];a=nd.gaussian_filter(m.astype(float),.7)
    if i==0:h=np.mgrid[0:len(b),0:len(b)]/len(b)*2-1;n=nd.gaussian_filter(rng.normal(size=m.shape),14)*14;a*=np.hypot(*h)<.93+n*.25
    im=lambda q:np.asarray(Image.fromarray(q.clip(0,255).astype(np.uint8)).resize((512,512),Image.LANCZOS));o[:,i*512:i*512+512]=np.dstack([im(b),im(a*255)])
Image.fromarray(o).save(here+'/crown.webp',quality=80);print([(n,os.path.getsize(here+'/'+n)//1024) for n in('dry.jpg','grass.jpg','rock.jpg','sea.jpg','lime.jpg','storm.jpg','glory.webp','crown.webp')])
