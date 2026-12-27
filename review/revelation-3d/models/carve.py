# The carving tool: turns front, side and back views on a turnaround sheet into one skinned figure. Used by figures.py and figures2.py.
# Every outline is measured on the sheet in units of 1500 across. A figure faces +z; "lat" is its left (+x), "al" runs along the side view.
import sys,os,json,base64,cv2
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from skimage import measure
HERE=os.path.dirname(os.path.abspath(__file__))+'/';IM=[cv2.imread(p) for p in sys.argv[1:]];K=IM[0].shape[1]/1500;AW=2048
A=Image.new('RGB',(AW,6000),(70,60,52));cur=[0,0,0]
SW={'gold':(212,168,74),'bone':(190,172,138),'dark':(38,32,28),'gem':(110,60,130),'fire':(255,150,40),'page':(226,212,180),'wood':(92,64,42),'iron':(112,106,100)}
def place(im):
    w,h=im.size
    if cur[0]+w>AW:cur[0]=0;cur[1]+=cur[2]+4;cur[2]=0
    p=(cur[0],cur[1]);A.paste(im,p);cur[0]+=w+4;cur[2]=max(cur[2],h);return p
sws={}
for k,c in SW.items(): # each plain colour has rings across it, so horns show their ridges
    a=np.zeros((64,40,3));r=np.arange(64)[:,None,None];a[:]=np.array(c)*(1-(.28 if k=='bone' else .02 if k=='page' else .1)*(np.sin(r*.9)>.2))*(.72+.4*np.sin(np.linspace(0,np.pi,40)))[None,:,None];sws[k]=place(Image.fromarray(np.clip(a,0,255).astype('u1')))
def sw(k):x,y=sws[k];return lambda t,s:(x+4+32*s,y+3+57*t)
def pmask(P,w=1500,h=2000):
    im=Image.new('L',(w,h));ImageDraw.Draw(im).polygon([tuple(p) for p in P],fill=1);return np.asarray(im)>0
def tile(c,m,b,x0,y0,soft=0): # hide what overlaps with the figure's own skin from beside it
    p=c[int((b[1]-y0)*K):int((b[3]-y0)*K),int((b[0]-x0)*K):int((b[2]-x0)*K)];p=np.concatenate([p,p[:,::-1]],1);p=np.concatenate([p,p[::-1]],0);h,w=c.shape[:2];t=np.tile(p,(h//p.shape[0]+1,w//p.shape[1]+1,1))[:h,:w];t=t*(1-soft)+nd.gaussian_filter(t.astype(float),(14,14,0))*soft;a=nd.gaussian_filter(m.astype(float),2.5)[...,None];return (c*(1-a)+t*a).astype('u1')
def thinned(v,f,n): # fewer faces where the shape is plain (pip install fast-simplification)
    if not n or len(f)<=n:return v,f
    import fast_simplification as q;v,f=q.simplify(v.astype('f4'),f.astype('i4'),target_count=n);return v.astype(float),f.astype(int)
class Fig:
    """views: name -> (box, middle of the figure, +1 or -1 for which way lat runs)"""
    def __init__(s,sheet,views,base,cx,sgn=-1,fills=(),lift=1.3,gam=.85,unit=100.,trust=(),sat=1.5,pale=0,soft=.25,q=1.,er=2):
        s.q=q;s.er=er
        s.v={};s.base=base;s.cx=cx;s.sgn=sgn;s.unit=unit;s.trust=trust;s.sheet=sheet;s.views=views;s.fills=fills;s.lift=lift;s.gam=gam;s.M=[];s.sat=sat;s.pale=pale;s.soft=soft
    def prep(s,polys):
        """cut each view from its background, using the outlines as a guide"""
        for k,(b,mid,d) in s.views.items():
            I=IM[s.sheet];c=I[int(b[1]*K):int(b[3]*K),int(b[0]*K):int(b[2]*K)].copy();h,w=c.shape[:2];P=polys.get(k,[])
            g=cv2.GaussianBlur(c,(0,0),1).astype(np.float32);x=np.clip(g*2.2,0,255).astype('u1');m=np.full((h,w),2,'u1')
            if P:
                u=np.zeros((2000,1500),bool)
                for q in P:u|=pmask(q)
                u=cv2.resize(u[b[1]:b[3],b[0]:b[2]].astype('u1'),(w,h),interpolation=cv2.INTER_NEAREST)>0;D=nd.distance_transform_edt(u);O=nd.distance_transform_edt(~u);m[u]=3;m[D>7*K]=1;m[O>5*K]=0
            else:
                t=np.linspace(0,1,w)[None,:,None];bg=g[:,:6].mean(1)[:,None]*(1-t)+g[:,-6:].mean(1)[:,None]*t;df=np.abs(g-bg).max(2);m[df>16]=3;m[df>45]=1;m[df<4]=0
            cv2.grabCut(x,m,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK);f=cv2.morphologyEx(((m==1)|(m==3)).astype('u1'),cv2.MORPH_CLOSE,np.ones((5,5)))>0
            if s.pale:f=nd.binary_closing(f&(g.max(2)>s.pale),np.ones((5,5)))
            for q in s.trust:
                if q[0]==k:f|=cv2.resize(pmask(q[1])[b[1]:b[3],b[0]:b[2]].astype('u1'),(w,h),interpolation=cv2.INTER_NEAREST)>0
            for vv,q,p in s.fills:
                if vv==k:
                    z=cv2.resize(pmask(q)[b[1]:b[3],b[0]:b[2]].astype('u1'),(w,h),interpolation=cv2.INTER_NEAREST)>0;c=tile(c,z,p,b[0],b[1],s.soft);f|=z
            e=nd.distance_transform_edt(~nd.binary_erosion(f,iterations=s.er),return_indices=True)[1];a=c[e[0],e[1]][...,::-1]/255.;l=a.mean(2,keepdims=True);a=np.clip(l+(a-l)*s.sat,0,1);im=Image.fromarray(np.clip(a**s.gam*255*s.lift,0,255).astype('u1'));im=im if s.q==1 else im.resize((int(w*s.q),int(h*s.q)),Image.LANCZOS);pos=place(im)
            full=np.zeros((2000,1500),bool);r=cv2.resize(f.astype('u1'),(b[2]-b[0],b[3]-b[1]),interpolation=cv2.INTER_AREA)>0;full[b[1]:b[3],b[0]:b[2]]=r;s.v[k]=(b,mid,d,pos,im.size,full)
    def uv(s,k,lat,y,al):
        b,mid,d,pos,(w,h),_=s.v[k];px=al if k[0]=='s' else mid+d*lat;return np.stack([pos[0]+np.clip((px-b[0])*K*s.q,2,w-3),pos[1]+np.clip((y-b[1])*K*s.q,2,h-3)],1)
    def xyz(s,p):return np.stack([p[:,0]/s.unit,(s.base-p[:,1])/s.unit,s.sgn*(p[:,2]-s.cx)/s.unit],1)
    def carve(s,parts,box,st,views=('s','f','b'),rule=None,xf=None,flat=.72):
        """parts: dict P outline, hw half thickness (y,al)->, off [where its middle lies], R rounding; front=1 when the outline is on the front view"""
        X=np.arange(box[0],box[1]+st,st);Y=np.arange(box[2],box[3]+st,st);Z=np.arange(box[4],box[5]+st,st);F=np.full((len(Y),len(Z),len(X)),-9.);own=np.zeros(F.shape,int)
        for n,q in enumerate(parts):
            fr=q.get('front');k=q.get('v','f' if fr else 's');m=pmask(q['P'])
            if q.get('trim',1):m=m&s.v[k][5]
            mid,d=s.v[k][1],s.v[k][2];U=mid+d*X if fr else Z;yy,uu=np.meshgrid(Y,U,indexing='ij');D=nd.distance_transform_edt(m);O=nd.distance_transform_edt(~m);di=nd.map_coordinates(D,[yy,uu],order=1);ou=nd.map_coordinates(O,[yy,uu],order=1)
            c=X if fr else Z;cc=np.broadcast_to(c[None],yy.shape);hw=q['hw'];H=np.maximum(hw(yy,cc) if callable(hw) else hw,.5)*np.ones(yy.shape);r=np.minimum(q.get('R',20),np.maximum(H,1));t=H*np.sqrt(np.clip(1-(1-np.clip(di/r,0,1))**2,0,1));t=nd.gaussian_filter(t,.5);t=np.where(di>0,np.maximum(t,st*.18),-ou*.8-.3)
            for o in q.get('off',[0]):
                o=(o(yy,cc) if callable(o) else o)*np.ones(yy.shape);W=X if not fr else Z;g=np.minimum(t[...,None]-np.abs(W[None,None]-o[...,None]),9)
                if fr:g=g.transpose(0,2,1)
                own[g>F]=n;F=np.maximum(F,g)
        F=np.pad(F,1,constant_values=-9);v,fc,_,_=measure.marching_cubes(F,0);v=v-1;v,fc=thinned(v,fc,getattr(s,'thin',0));w=nd.map_coordinates(own.astype(float),np.clip(v,0,None).T,order=0).astype(int);p=np.stack([X[0]+v[:,2]*st,Y[0]+v[:,0]*st,Z[0]+v[:,1]*st],1)
        q=s.xyz(p)
        if np.einsum('ij,ij->i',q[fc[:,0]],np.cross(q[fc[:,1]],q[fc[:,2]])).sum()<0:fc=fc[:,::-1]
        n=np.zeros_like(q);fn=np.cross(q[fc[:,1]]-q[fc[:,0]],q[fc[:,2]]-q[fc[:,0]])
        for k in range(3):np.add.at(n,fc[:,k],fn)
        n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None];an=n[fc].mean(1);ct=p[fc].mean(1);ax=np.abs(an[:,0]);view=np.zeros(len(fc),int);R=rule or (lambda a,y,l,o:(np.ones(len(y),bool),np.ones(len(y),bool)));okf,okb=R(ct[:,2],ct[:,1],ct[:,0],w[fc[:,0]])
        if 'f' in views:view=np.where((an[:,2]>0)&(ax<flat)&okf,1,view)
        if 'b' in views:view=np.where((an[:,2]<0)&(ax<flat)&okb,2,view)
        src=[s.uv('s',*p.T) if 's' in s.v else None,s.uv('f',*p.T) if 'f' in s.v else None,s.uv('b',*p.T) if 'b' in s.v else None]
        if 's' not in views:view=np.where(view==0,1 if views==('f',) else 2 if views==('b',) else np.where(an[:,2]>=0,1,2),view)
        key={};V=[];N=[];T=[];G=[]
        for tri,vw in zip(fc,view):
            r=[]
            for i in tri:
                if (i,vw) not in key:key[i,vw]=len(V);V.append(q[i]);N.append(n[i]);T.append(src[vw][i])
                r.append(key[i,vw])
            G.append(r)
        m=[np.array(V),np.array(N),np.array(T),np.array(G)];return m
    def add(s,*m):s.M+=m
    def rod(s,P,r,uvf,seg=8,flat=1,smooth=0):
        P=np.array(P,float)
        if smooth:t=np.linspace(0,len(P)-1,smooth);P=np.stack([np.interp(t,range(len(P)),nd.gaussian_filter1d(np.interp(t,range(len(P)),P[:,i]),smooth/len(P)*.45,mode='nearest')) if 0 else np.interp(t,range(len(P)),P[:,i]) for i in range(3)],1);P[1:-1]=nd.gaussian_filter1d(P,smooth/len(r if hasattr(r,'__len__') else P)*.35,axis=0,mode='nearest')[1:-1]
        r=np.interp(np.linspace(0,1,len(P)),np.linspace(0,1,len(r)),r) if hasattr(r,'__len__') else np.full(len(P),r);return rod(s.xyz(P),r/s.unit,uvf,seg,flat)
def rod(P,r,uvf,seg=8,flat=1):
    P=np.array(P,float);V=[];N=[];T=[];F=[]
    for i,p in enumerate(P):
        t=P[min(i+1,len(P)-1)]-P[max(i-1,0)];t/=max(np.linalg.norm(t),1e-9);a=np.cross(t,[.8,.05,.6]);a/=np.linalg.norm(a);b=np.cross(t,a)
        for j in range(seg+1):th=j/seg*2*np.pi;V.append(p+(a*np.cos(th)+b*np.sin(th)*flat)*r[i]);N.append(a*np.cos(th)*flat+b*np.sin(th));T.append(uvf(i/(len(P)-1),abs(j/seg*2-1)))
        if i:
            for j in range(seg):e=(i-1)*(seg+1)+j;k=e+seg+1;F+=[(e,e+1,k),(e+1,k+1,k)]
    N=np.array(N);return out([np.array(V),N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None],np.array(T,float),np.array(F)])
def out(m): # make every face look outward
    f=m[3];n=np.cross(m[0][f[:,1]]-m[0][f[:,0]],m[0][f[:,2]]-m[0][f[:,0]]);b=np.einsum('ij,ij->i',n,m[1][f].mean(1))<0;f[b]=f[b][:,::-1];return m
def crown(c,R,r,h=1.25,pts=12): # a true ring of points
    V=[];N=[];T=[];F=[];u=sw('gold');n=pts*2
    for face in(1,-1):
        o=len(V)
        for i in range(n+1):
            a=i/n*2*np.pi;d=np.array([np.cos(a),0,np.sin(a)])
            for y,q,t in((0,1,0),(h*r*([.55,1][i%2]),1.14,1)):V.append(np.array(c)+R@(d*r*q+[0,y,0]));N.append(R@d*face);T.append(u(t,i%2))
        for i in range(n):a=o+i*2;F+=[(a,a+1,a+2),(a+1,a+3,a+2)]
    return out([np.array(V),np.array(N),np.array(T,float),np.array(F)])
def move(m,R,t,k=1.):return [(R@(m[0]*k).T).T+np.array(t),(R@m[1].T).T,m[2],m[3]]
def Ry(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rx(a):c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def lathe(f,c,prof,seg=14,k='gold'):return f.rod([(c[0],c[1]-y,c[2]) for y,_ in prof],[r for _,r in prof],sw(k),seg)
def join(M):
    o=0;F=[]
    for m in M:F.append(m[3]+o);o+=len(m[0])
    return [np.concatenate([m[i] for m in M]) for i in range(3)]+[np.concatenate(F)]
OUT={}
def chain(path,r,k='iron'):
    """real links along a path (in model units), each turned a quarter from the last"""
    P=np.array(path,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=max(2,int(d[-1]/(r*2.5)));M=[];at=lambda u:np.array([np.interp(u,d,P[:,i]) for i in range(3)])
    for i in range(n):
        u=(i+.5)/n*d[-1];c=at(u);t=at(min(u+r,d[-1]))-at(max(u-r,0));t/=np.linalg.norm(t);a=np.cross(t,[.3,.2,.9]);a/=np.linalg.norm(a);b=np.cross(t,a)
        if i%2:a=b
        h=np.linspace(0,2*np.pi,9);M.append(rod([c+t*np.cos(x)*r*1.75+a*np.sin(x)*r for x in h],np.full(9,r*.3),sw(k),4))
    return M
def flat(f,P,off,k='s'):
    """a thin wing cut straight from the side view, seen from both sides"""
    P=np.array(P,float);c=P.mean(0);Q=np.vstack([c,P]);p=np.stack([off(Q[:,1]),Q[:,1],Q[:,0]],1);v=f.xyz(p);u=f.uv(k,*p.T);n=len(P);F=np.array([(0,1+i,1+(i+1)%n) for i in range(n)]);N=np.cross(v[1]-v[0],v[1+n//3]-v[0]);N/=np.linalg.norm(N)
    return out([np.vstack([v,v]),np.vstack([np.tile(N,(n+1,1)),np.tile(-N,(n+1,1))]),np.vstack([u,u]),np.vstack([F,F+n+1])])
b64=lambda a:base64.b64encode(a.tobytes()).decode()
PK=[]
def pack(n,M,**ex):PK.append((n,join(M),ex))
def write(n,m,ex):
    V=m[0];assert len(V)<65536;k=float(np.abs(V).max());u=np.stack([m[2][:,0]/A.size[0],1-m[2][:,1]/A.size[1]],1);OUT[n]={'s':k/32000,'p':[b64(np.round(V/k*32000).astype('<i2'))],'i':b64(m[3].astype('<u2')),'n':b64(np.round(m[1]*127).astype('i1')),'uq':b64(np.round(np.clip(u,0,1)*65535).astype('<u2')),**ex};print(n,len(V),'verts',len(m[3]),'tris',V.min(0).round(2),V.max(0).round(2))
I_=lambda t:(lambda v:np.interp(v,[p[0] for p in t],[p[1] for p in t]))
def by(ty,ta=None): # half thickness by height and, if given, by place along
    f=I_(ty);g=I_(ta) if ta else None;return lambda y,a:np.minimum(f(y),g(a)) if g else f(y)
def heads(f,head,origin,places,neck,horns,crowns):
    """copies of one carved head, set about as in the picture; horns: (lat,y,al) paths on that head; crowns 'horn' or 'head'"""
    o=f.xyz(np.array([origin],float))[0];tips=[]
    for (la,y,al,yaw,k,n) in places:
        R=Ry(yaw)@Rx(.04);c=f.xyz(np.array([(la,y,al)],float))[0];T=lambda p:(R@(f.xyz(np.array(p,float).reshape(-1,3))-o).T*k).T+c;f.add(move([head[0]-o,head[1],head[2],head[3]],R,c,k))
        for sx in([1,-1] if n==2 else [0]):
            P=T([(sx*a+(0 if sx else 0),b,z) for a,b,z in horns['pair' if n==2 else 'one']]);t=np.linspace(0,len(P)-1,14);Q=np.stack([np.interp(t,range(len(P)),P[:,i]) for i in range(3)],1);Q[1:-1]=nd.gaussian_filter1d(Q,1.6,axis=0,mode='nearest')[1:-1];r=np.linspace(1,.05,14)**.8*horns['r']*k/f.unit;f.add(rod(Q,r,sw('bone'),9))
            if crowns=='horn':f.add(crown(Q[4],R,r[4]*1.7,1.5,7))
        if crowns=='head':f.add(crown(T([horns['crown']])[0],R,horns['cr']*k/f.unit,.95,9))
        tips.append([round(float(v),3) for v in T([horns['tip']])[0]]);B=f.xyz(np.array([neck['to'](la,y,al)],float))[0];E=T([neck['at']])[0];mid=(B+E)/2+np.array([0,.06*neck.get('arch',1),0]);P=np.stack([B*(1-u)**2+2*u*(1-u)*mid+E*u*u for u in np.linspace(0,1,9)]);f.add(rod(P,np.linspace(neck['r0'],neck['r1']*k,9)/f.unit,neck['uv'],12))
    return tips
def patch(f,k,b): # a strip of skin off the sheet for a neck
    p=f.uv(k,np.zeros(2),np.array([b[1],b[3]]),np.array([b[0],b[2]]));return lambda t,s:(p[0][0]+(p[1][0]-p[0][0])*s,p[0][1]+(p[1][1]-p[0][1])*abs((t*2)%2-1))
def finish(name,q=84):
    global A
    A=A.crop((0,0,AW,cur[1]+cur[2]))
    for p in PK:write(*p)
    json.dump(OUT,open(HERE+name+'.json','w'));A.save(HERE+name+'.jpg',quality=q);print([(n,os.path.getsize(HERE+n)//1024) for n in(name+'.json',name+'.jpg')],A.size)
