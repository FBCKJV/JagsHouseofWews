# "All the fowls that fly in the midst of heaven" (19:17), from the author's own sheet: python birds.py <vulture>  -> birds.json, birds.jpg
# fowl: on the wing, cut from the view from above; fowlg: at meat, cut from the side view, its back from the view from above
import carve
from carve import *
from scipy import ndimage as nd
IMG=carve.cv2.imread(sys.argv[1]);K=IMG.shape[1]/2000
def cut(box,H,Z,st,n,drop=None,open_=1):
    c=cv2.resize(IMG[int(box[1]*K):int(box[3]*K),int(box[0]*K):int(box[2]*K)],(box[2]-box[0],box[3]-box[1]),interpolation=cv2.INTER_AREA);h,w=c.shape[:2];q=c.astype(int)
    m=(q.min(2)<150)|((q.min(2)<222)&(np.ptp(q,axis=2)>16))
    if drop is not None:m&=~drop(np.arange(w)[None]+box[0],np.arange(h)[:,None]+box[1])
    m=nd.binary_closing(np.pad(m,8),np.ones((3,3)));m=nd.binary_fill_holes(m) if open_ else m;l,k=nd.label(m);m=l==1+np.argmax(nd.sum(m,l,range(1,k+1)));D=nd.gaussian_filter(nd.distance_transform_edt(m)-nd.distance_transform_edt(~m),.7)
    ys=np.arange(0,m.shape[0],st);xs=np.arange(0,m.shape[1],st);yy,xx=np.meshgrid(ys,xs,indexing='ij');d=nd.map_coordinates(D,[yy,xx],order=1);X=xx-8+box[0];Y=yy-8+box[1];t=np.where(d>0,np.maximum(H(d,X,Y),st*.55),d);zs=np.arange(-Z,Z+st,st)
    F=np.pad(np.minimum(t[...,None]-np.abs(zs),9),1,constant_values=-9);v,f,_,_=carve.measure.marching_cubes(F,0);v=v-1;v,f=carve.thinned(v,f,n)
    e=nd.distance_transform_edt(~nd.binary_erosion(m[8:-8,8:-8],iterations=2),return_distances=False,return_indices=True);T=c[e[0],e[1]][...,::-1];pos=place(Image.fromarray(np.clip(T*1.1,0,255).astype('u1')))
    return v[:,1]*st-8+box[0],v[:,0]*st-8+box[1],zs[0]+v[:,2]*st,f,lambda x,y:np.stack([pos[0]+np.clip(x-box[0],1,w-2),pos[1]+np.clip(y-box[1],1,h-2)],1)
def put(V,uv,f):
    fn=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]])
    if np.einsum('ij,ij->i',V[f[:,0]],np.cross(V[f[:,1]],V[f[:,2]])).sum()<0:f=f[:,::-1];fn=-fn
    N=np.zeros_like(V)
    for j in range(3):np.add.at(N,f[:,j],fn)
    return [V,N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None],uv,f]
rd=lambda d,k:np.sqrt(np.clip(2*d*k-d*d,0,None))*(d<k)+k*(d>=k)
s=1/478.;bx=(1494,258,1984,502)
for n,N in(('fowl',1500),('fowllo',420)):
    x,y,z,f,uv=cut(bx,lambda d,X,Y:np.where(np.abs(X-1738)<34,np.where(Y>418,np.minimum(d,5),rd(d,30)),2.6+np.minimum(d*.1,3)*(np.abs(X-1738)<110)),34,3.,N);pack(n,[put(np.stack([(x-1738)*s,z*s,(375-y)*s],1),uv(x,y),f)])
s=1/300.;bg=(1024,738,1484,1048)
top=IMG[int(668*K):int(1012*K),int(1655*K):int(1822*K)];top=cv2.resize(top,(167,344),interpolation=cv2.INTER_AREA);m=top.min(2)<150;e=nd.distance_transform_edt(~nd.binary_erosion(m,iterations=3),return_distances=False,return_indices=True);tp=place(Image.fromarray(np.clip(top[e[0],e[1]][...,::-1]*1.1,0,255).astype('u1')))
for n,N in(('fowlg',1700),('fowlglo',420)):
    x,y,z,f,uv=cut(bg,lambda d,X,Y:np.where(Y>965,rd(d,9),np.where(X<1130,rd(d,34),rd(d,72))),76,4.5,N,drop=lambda X,Y:(X<1176)&(Y>1004),open_=0)
    V=np.stack([z*s,(1040-y)*s,(1260-x)*s],1);M=put(V,uv(x,y),f);V,Nn,T,f=M;up=(Nn[f].mean(1)[:,1]>.8)&(x[f].mean(1)>1150);t=np.stack([tp[0]+np.clip(83+z*.95,2,164),tp[1]+np.clip(20+(1478-x)*.72,2,340)],1);f=f.copy();f[up]+=len(V);pack(n,[[np.vstack([V,V]),np.vstack([Nn,Nn]),np.vstack([T,t]),f]])
finish('birds',85)
