# The people of the story, from the author's own sheets, each carved from its front, side and back:
#   python figures4.py <man in white> <woman in white> <common man> <soldier> <king> <Michael> <image of the beast> <Lamb> <scroll> <scroll, seal by seal>
# -> figures4.json, figures4.jpg. Marks are measured on a sheet 1344 across.
from plain import *
MAN,WOMAN,COMMON,SOLDIER,KING,MICHAEL,IMAGE,LAMB_,SCROLL,OPEN=range(10)
def cutout(i,y0=78):
    """the three views of one sheet: each its box and its mask, the white and the shadow on the floor taken off"""
    c=IM[i];k=c.shape[1]/1344;g=c.astype(int);mn=g.min(2);sat=g.max(2)-mn;near=(mn>236)&(sat<16);l,n=nd.label(near);bd=np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]]);ar=np.bincount(l.ravel());big=np.where(ar>(220*k*k if i not in(MAN,WOMAN) else 9e9))[0];m=~np.isin(l,np.r_[bd[bd>0],big[big>0]]);m[:int(y0*k)]=0
    low=np.arange(len(m))[:,None]>int(655*k)
    if i==IMAGE:low=np.arange(len(m))[:,None]>int(612*k)
    m&=~(low&(sat<26)&(mn>(150 if i!=IMAGE else 168)));m=nd.binary_opening(m,np.ones((3,3)));l,n=nd.label(m);z=nd.sum(m,l,range(1,n+1));o=[]
    for j in np.argsort(z)[::-1][:3]:q=l==j+1;b=nd.find_objects(q.astype(int))[0];w=q[b];h=nd.binary_fill_holes(w)&~w;hl,hn=nd.label(h);ha=np.bincount(hl.ravel());o.append((b,w|(h&(ha[hl]<120*k*k))))
    return c,k,sorted(o,key=lambda v:v[0][1].start)
def person(names,i,tall,edge=None,y0=78,st=4.6,tw=300,R=(26,40),lift=1.04,thick=1.9):
    """names: [(name, faces)]; edge: how far to the right the body itself reaches on the side view (leaves out what is held before it)"""
    c,k,V3=cutout(i,y0);h=440;P=[]
    for b,m in V3:
        e=nd.distance_transform_edt(~nd.binary_erosion(np.pad(m,4),iterations=2),return_indices=True)[1];p=np.pad(c[b],((4,4),(4,4),(0,0)),mode='edge')[e[0],e[1]][...,::-1];s=h/m.shape[0];q=tw/300.;im=Image.fromarray(np.clip(p*lift,0,255).astype('u1')).resize((int(p.shape[1]*s*q),int(p.shape[0]*s*q)),Image.LANCZOS);pos=place(im)
        M=cv2.resize(m.astype('f4'),(int(m.shape[1]*s),h),interpolation=cv2.INTER_AREA)>.5;P.append((M,pos,s,q,im.size,b))
    (F,fp,fs,q,fz,fb),(Sd,sp,ss_,_,sz,sb),(B,bp,bs,_,bz,bb)=P
    top=lambda M:np.where(M[int(h*.03):int(h*.14)].any(0))[0].mean() if i not in(SOLDIER,) else None
    foot=lambda M:np.where(M[int(h*.55):int(h*.7)].sum(0)>h*.06)[0].mean()
    fm,bm=foot(F),foot(B);D3=Sd.copy()
    if edge:D3[:,int((edge*k-sb[1].start)*ss_):]=0
    D3=nd.binary_opening(D3,np.ones((9,9)));ys=np.where(D3.any(1))[0];lo=np.array([np.where(D3[y])[0][0] for y in ys]);hi=np.array([np.where(D3[y])[0][-1] for y in ys]);Hh=np.interp(np.arange(h),ys,nd.gaussian_filter1d((hi-lo)/2.,3));C=np.interp(np.arange(h),ys,nd.gaussian_filter1d((hi+lo)/2.,5));cm=np.median(C[int(h*.3):int(h*.8)])
    D=nd.distance_transform_edt(F);O=nd.distance_transform_edt(~F);Y,X=np.mgrid[0:h,0:F.shape[1]];r=np.where(Y<h*.17,*R);H=np.minimum(Hh[:,None]*np.sqrt(np.clip(1-(1-np.clip(D/r,0,1))**2,0,1)),D*thick+.6);H=np.where(F,H,-O);H=nd.gaussian_filter(H,1.0);cz=np.broadcast_to((C-cm)[:,None],F.shape)
    gy=np.arange(-6,h+8,st);gx=np.arange(-8,F.shape[1]+8,st*.8);zz=float(Hh.max()+abs(C-cm).max()+8);gz=np.arange(-zz,zz,st);yy,xx=np.meshgrid(gy,gx,indexing='ij');a=nd.map_coordinates(np.pad(H,10,constant_values=-8),[yy+10,xx+10],order=1,mode='nearest');z=nd.map_coordinates(cz,[yy,xx],order=1,mode='nearest');Fd=np.minimum(a[...,None]-np.abs(gz[None,None]-z[...,None]),8)
    v0,f0,_,_=measure.marching_cubes(np.pad(Fd,1,constant_values=-8),0);v0=v0-1
    for name,n in names:
        v,fc=thinned(v0,f0,n);px=gx[0]+v[:,1]*st*.8;py=gy[0]+v[:,0]*st;pz=gz[0]+v[:,2]*st;V=np.stack([(px-fm)/h,(h-py)/h,pz/h],1)*tall
        if np.einsum('ij,ij->i',V[fc[:,0]],np.cross(V[fc[:,1]],V[fc[:,2]])).sum()<0:fc=fc[:,::-1]
        N=np.zeros_like(V);fn=np.cross(V[fc[:,1]]-V[fc[:,0]],V[fc[:,2]]-V[fc[:,0]])
        for j in range(3):np.add.at(N,fc[:,j],fn)
        N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None];fn/=np.maximum(np.linalg.norm(fn,axis=1),1e-9)[:,None]
        def to(pos,size,x):return np.stack([pos[0]+np.clip((x)*q+4*fs*q,2,size[0]-3),pos[1]+np.clip(py*q+4*fs*q,2,size[1]-3)],1)
        U=[to(fp,fz,px),to(sp,sz,pz+cm),to(bp,bz,bm-(px-fm))];w=np.where(np.abs(fn[:,0])>.8,1,np.where(fn[:,2]>=0,0,2));L=len(V);pack(name,[[np.vstack([V]*3),np.vstack([N]*3),np.vstack(U),fc+(w*L)[:,None]]])
def join(M):  # only the corners that are used
    o=0;F=[]
    for m in M:F.append(m[3]+o);o+=len(m[0])
    F=np.concatenate(F);V,N,T=[np.concatenate([m[i] for m in M]) for i in range(3)];u,i=np.unique(F,return_inverse=True);return [V[u],N[u],T[u],i.reshape(F.shape)]
import plain;carve.join=join
person([('man',900),('manlo',200)],MAN,.8);person([('wife',900),('wifelo',200)],WOMAN,.77)
person([('common',650),('commonlo',200)],COMMON,.8);person([('soldier',1000),('soldierlo',300)],SOLDIER,.92,edge=722)
person([('king',4200)],KING,1.62,edge=722,tw=420);person([('mich',7000),('michlo',1800)],MICHAEL,1.5,edge=728,tw=440);person([('idol',7000)],IMAGE,3.4,tw=440,lift=1.25)
# ---- "stood a Lamb as it had been slain, having seven horns and seven eyes" (5:6)
u=2000/1344.;f=Plain(LAMB_,{'f':(220.5*u,174*u,672*u,1),'s':(690*u,176*u,668*u,1),'b':(1126*u,182*u,672*u,-1)},1.0,1,q=.8,lift=1.04,sat=1.05)
sc=lambda P:[(x*u,y*u) for x,y in P]
body=[(405,275),(780,275),(800,235),(812,205),(905,200),(960,290),(960,340),(890,345),(850,440),(790,505),(720,505),(540,500),(470,470),(445,500),(405,500)]
fl=[(704,470),(782,470),(778,675),(730,675)];ff=[(760,470),(812,470),(812,664),(768,664)];hl=[(420,440),(545,440),(486,540),(486,672),(424,672)];hf=[(470,440),(556,440),(520,560),(548,660),(500,660),(468,560)]
face=[(150,205),(292,205),(292,330),(330,330),(330,480),(300,505),(140,505),(112,480),(112,330),(150,330)]
f.prep({'s':[sc(body),sc(fl),sc(ff),sc(hl),sc(hf)],'f':[sc([(105,170),(335,170),(335,676),(105,676)])],'b':[sc([(1015,180),(1238,180),(1238,676),(1015,676)])]})
w=440/((668-176)*u)*u;al=lambda x:750+(x-690)*w;yn=lambda y:100+(y-176)*w
HB=by([(yn(275),55*w),(yn(300),78*w),(yn(350),101*w),(yn(420),105*w),(yn(465),90*w),(yn(505),60*w)],[(al(408),16*w),(al(436),26*w),(al(452),70*w),(al(500),105*w),(al(700),105*w),(al(770),88*w),(al(815),66*w),(al(850),56*w),(al(885),46*w),(al(920),27*w),(al(952),17*w)])
HN=lambda y,a:np.where(a>al(800),np.minimum(I_([(al(800),74*w),(al(850),58*w),(al(885),47*w),(al(920),28*w),(al(952),17*w)])(a),200),HB(y,a))
parts=[dict(P=f.P('s',sc(body)),hw=HN,off=[0],R=60*w)]+[dict(P=f.P('s',sc(p)),hw=h_*w,off=[o*w],R=16*w) for p,h_,o in((fl,21,40),(ff,21,-40),(hl,24,66),(hf,24,-66))]
ear=lambda s:[(220.5+s*(x-220.5),y) for x,y in[(106,232),(130,222),(168,228),(172,250),(150,263),(122,256)]]
parts+=[dict(P=f.P('f',sc(ear(s))),front=1,hw=5.5*w,off=[al(826)],R=8*w) for s in(1,-1)]
f.thin=7000;M_=f.carve(parts,(-125*w,125*w,94,546,al(400),al(962)),4.2,flat=.62,rule=lambda a,y,l,o:((a>al(770)),(a<al(470))))
f.add(M_)
for (bx,by_),(tx,ty),ba,ta in(((172,216),(138,208),862,802),((184,212),(154,185),866,816),((201,210),(183,178),872,838),((220.5,209),(220.5,173),880,852),((240,210),(258,178),872,838),((256,212),(287,186),866,816),((268,216),(303,207),862,802)):
    p=[(bx-220.5,by_+8,ba),((bx*.55+tx*.45)-220.5,by_*.45+ty*.55-3,ba*.6+ta*.4),(tx-220.5,ty,ta)];q=np.array([[x*w,yn(y),al(a)] for x,y,a in p]);t=np.linspace(0,1,9)[:,None];Q=q[0]*(1-t)**2+2*q[1]*t*(1-t)+q[2]*t*t;f.add(f.rod(Q,np.linspace(6.5,.8,9)*w,sw('bone'),8))
pack('lambs',f.M)
# ---- "a book written within and on the backside, sealed with seven seals" (5:1)
I=IM[SCROLL];k=I.shape[1]/1344;L=[]
def piece(b,z=1.):c=I[int(b[1]*k):int(b[3]*k),int(b[0]*k):int(b[2]*k)][...,::-1];im=Image.fromarray(c);im=im.resize((int((b[2]-b[0])*z),int((b[3]-b[1])*z)),Image.LANCZOS);p=place(im);return lambda x,y:(p[0]+min(max((x-b[0])*z,1),im.size[0]-2),p[1]+min(max((y-b[1])*z,1),im.size[1]-2))
paper=piece((843,352,1226,446));wood=piece((1243,383,1284,416),1.);end=piece((632,358,714,440))
def lay(prof,uvf,n=28):
    V=[];N=[];T=[];Fc=[]
    for a,(x,r) in enumerate(prof):
        for j in range(n+1):
            t=j/n*2*np.pi;V.append((x,np.cos(t)*r,np.sin(t)*r));N.append((0,np.cos(t),np.sin(t)));T.append(uvf(x,np.cos(t),a))
            if a and j<n:e=(a-1)*(n+1)+j;Fc+=[(e,e+1,e+n+1),(e+1,e+n+2,e+n+1)]
    return out([np.array(V),np.array(N),np.array(T,float),np.array(Fc)])
g=1/240.;L.append(lay([(x*g,r*g) for x,r in((-193,51),(-120,49),(0,47.5),(120,49),(193,51))],lambda x,c,a:paper(1034.5+x/g,399-44*c)))
for s in(1,-1):
    V=[(s*193*g,0,0)]+[(s*193*g,np.cos(t)*51*g,np.sin(t)*51*g) for t in np.linspace(0,2*np.pi,29)];T=[end(673,399)]+[end(673+40*np.sin(t),399-40*np.cos(t)) for t in np.linspace(0,2*np.pi,29)];L.append(out([np.array(V),np.tile([s,0,0],(30,1)).astype(float),np.array(T,float),np.array([(0,1+j,2+j) for j in range(28)])]))
    L.append(lay([(s*x*g,r*g) for x,r in((190,19),(208,18),(214,13),(224,13),(230,20),(240,23),(250,20),(257,10),(258,0))],lambda x,c,a:wood(1264+18*np.sin(a*1.9),399-14*c),16))
pack('scroll',L)
se=piece((139,383,178,420),2.);V=[(0,0,.03)];T=[se(158.5,401.5)];Fc=[];n=20
for r,z in((.7,.03),(1,.02),(1,-.02)):
    for j in range(n):t=j/n*2*np.pi;w_=1+.05*np.sin(5*t);V.append((np.cos(t)*r*.078*w_,np.sin(t)*r*.078*w_,z));T.append(se(158.5+np.cos(t)*r*17,401.5-np.sin(t)*r*16.5))
for j in range(n):
    b=(j+1)%n;Fc.append((0,1+j,1+b))
    for a in(0,1):o=1+a*n;Fc+=[(o+j,o+n+j,o+b),(o+b,o+n+j,o+n+b)]
V=np.array(V);N=V*[1,1,0]*4+[0,0,1];N/=np.linalg.norm(N,axis=1)[:,None];T=np.array(T,float);Fc=np.array(Fc);side=V[Fc].mean(1)[:,0]>0
for n_,q in(('sealR',side),('sealL',~side)):pack(n_,[out([V,N,T,Fc[q]])]) # it breaks in two
# the parchment that comes down as the seals are opened: the last of the eight scrolls on the sheet
k=IM[OPEN].shape[1]/2000;c=IM[OPEN][int(509*k):int(776*k),int(1762*k):int(1914*k)][...,::-1];pg=Image.fromarray(c).resize((456,801),Image.LANCZOS);p=place(pg)
pack('page',[[np.array([(-.76,0,0),(.76,0,0),(-.76,-1,0),(.76,-1,0)],float),np.tile([0,0,1.],(4,1)),np.array([(p[0]+2,p[1]+2),(p[0]+453,p[1]+2),(p[0]+2,p[1]+798),(p[0]+453,p[1]+798)],float),np.array([(0,2,1),(1,2,3)])]])
finish('figures4',85)
