# The four and twenty elders on their seats, the seven lamps of fire, the throne and the sealed of the twelve tribes, from the author's own sheets.
#   python figures3.py <elder> <lamp> <throne> <twelve tribes>   ->  figures3.json, figures3.jpg
# Every outline is measured on a sheet 2000 across.
from plain import *
ELDER,LAMP,THRONE,TRIBES=range(4)
def cloth(sheet,b,q=1.): # a piece of a sheet, laid in the skin; gives back where a mark on the sheet falls
    c=IM[sheet][int(b[1]*SK):int(b[3]*SK),int(b[0]*SK):int(b[2]*SK)][...,::-1];im=Image.fromarray(c);im=im.resize((int((b[2]-b[0])*q),int((b[3]-b[1])*q)),Image.LANCZOS);p=place(im)
    return lambda x,y:(p[0]+min(max((x-b[0])*q,2),im.size[0]-3),p[1]+min(max((y-b[1])*q,2),im.size[1]-3))
def flats(T): # corners and marks of loose triangles into one piece, each face square to itself
    V=np.array([p for t in T for p,_ in t],float);U=np.array([u for t in T for _,u in t],float);F=np.arange(len(V)).reshape(-1,3);n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);l=np.linalg.norm(n,axis=1);k=l>1e-9;n=n/np.maximum(l,1e-9)[:,None];return [V,np.repeat(n,3,0),U,F[k]]
def quad(a,b,c,d):return [(a,b,c),(a,c,d)]
def slab(P,mid,put,face,rim,t0,t1):
    """an outline off one view, given thickness: put(x,y,t) places it, face and rim give the skin"""
    T=[];n=len(P)
    for t,flip in((t0,1),(t1,0)):
        for i in range(n):
            a,b=P[i],P[(i+1)%n];q=[(put(*p,t),face(*(mid[k]+(p[k]-mid[k])*.93 for k in(0,1)))) for p in(mid,a,b)];T.append(q[::-1] if flip else q)
    for i in range(n):
        a,b=P[i],P[(i+1)%n];h=np.hypot(b[0]-a[0],b[1]-a[1]);T+=quad((put(*a,t0),rim(0,0)),(put(*b,t0),rim(h,0)),(put(*b,t1),rim(h,1)),(put(*a,t1),rim(0,1)))
    m=flats(T);c=np.array(put(*mid,(t0+t1)/2));s=np.einsum('ij,ij->i',m[1],m[0]-c).mean()
    if s<0:m[1]=-m[1];m[3]=m[3][:,::-1]
    return m
exec(open(HERE+'figures3_measured.py').read())
finish('figures3',84)
