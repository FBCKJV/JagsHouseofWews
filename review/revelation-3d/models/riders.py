# The four horsemen (Revelation 6:1-8), carved from the author's own turnaround sheet: front, side and back views.
#   python riders.py <sheet.jpg>   ->  riders.json (bodies, jointed legs), riders.jpg (skin).  Needs numpy pillow scikit-image scipy opencv-python-headless
# The four are drawn alike, so one set of outlines (measured on the first) serves all; dx, dy move each onto it.
import sys,os,json,base64,cv2
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from skimage import measure
HERE=os.path.dirname(os.path.abspath(__file__))+'/';I=cv2.imread(sys.argv[1]);K=I.shape[1]/2000;U=172.;Q=1.2;st=5.4;CX,CY=540,545
C=[dict(dx=0,dy=0,f=((105,140,340,560),212),s=(345,140,705,560),b=((712,140,940,560),842),lift=1.12),dict(dx=968,dy=-2,f=((1070,120,1325,560),1190),s=(1322,118,1692,560),b=((1718,125,1945,560),1823),lift=1.35),
   dict(dx=0,dy=503,f=((125,645,340,1072),212),s=(345,645,705,1072),b=((722,645,930,1072),846),lift=.92),dict(dx=968,dy=505,f=((1095,655,1275,1072),1188),s=(1322,655,1692,1072),b=((1740,655,1925,1072),1826),lift=1.12)]
def cut(b): # figure from its dark background
    c=I[int(b[1]*K):int(b[3]*K),int(b[0]*K):int(b[2]*K)];h,w=c.shape[:2];g=cv2.GaussianBlur(c,(0,0),1).astype(np.float32);t=np.linspace(0,1,w)[None,:,None];bg=g[:,:6].mean(1)[:,None]*(1-t)+g[:,-6:].mean(1)[:,None]*t
    d=np.abs(g-bg);d=d.max(2)+2.2*np.abs((g[...,2]-g[...,0])-(bg[...,2]-bg[...,0]));m=np.full((h,w),2,'u1');m[d>16]=3;m[d>45]=1;m[d<5]=0;m[:3]=0;m[:,:3]=0;m[:,-3:]=0
    cv2.grabCut(np.clip(g*2.2,0,255).astype('u1'),m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);f=cv2.morphologyEx(((m==1)|(m==3)).astype('u1'),cv2.MORPH_CLOSE,np.ones((5,5)));_,l,s,_=cv2.connectedComponentsWithStats(f);return c,l==1+np.argmax(s[1:,4])
def skin(c,m,lift):
    e=nd.distance_transform_edt(~nd.binary_erosion(m,iterations=3),return_indices=True)[1];a=c[e[0],e[1]][...,::-1]/255.;return Image.fromarray(np.clip(a**.85*255*lift,0,255).astype('u1'))
A=Image.new('RGB',(2010,1090),(60,50,45));pos=[(0,0),(1004,0),(0,520),(1004,520)]
SW={'gold':(196,150,62),'wood':(96,62,38),'string':(200,190,170),'steel':(170,172,178)};d=ImageDraw.Draw(A)
for i,c in enumerate(SW.values()):d.rectangle((i*40,1056,i*40+36,1086),fill=c)
b64=lambda a:base64.b64encode(a.tobytes()).decode();I_=lambda x,t:np.interp(x,[p[0] for p in t],[p[1] for p in t])
X=np.arange(345,722,st);Y=np.arange(146,560,st);XX,YY=np.meshgrid(X,Y);Z=np.arange(-84,85,st)
def poly(P):
    im=Image.new('L',(800,600));ImageDraw.Draw(im).polygon([tuple(p) for p in P],fill=1);return np.asarray(im)>0
HEAD=[(345,225),(425,225),(470,255),(505,300),(505,425),(455,420),(438,395),(428,362),(430,340),(418,312),(402,318),(388,345),(345,350)]
BODY=[(428,350),(470,300),(500,298),(600,303),(668,315),(674,360),(668,440),(610,425),(560,412),(470,428),(438,400)]
TAIL=[(652,322),(674,326),(702,380),(716,480),(655,482),(662,400),(658,345)]
FARM=[(478,262),(528,240),(528,312),(478,312)]
FRONT=[(460,385),(504,385),(503,440),(501,480),(502,520),(500,548),(455,548),(468,520),(476,480),(472,440)]
HIND=[(588,380),(672,380),(664,430),(666,455),(664,500),(664,530),(655,550),(616,550),(630,518),(642,480),(636,452),(610,425)]
def sheet(ci,c):
    ox,oy=pos[ci];S,ms=cut(c['s']);F,mf=cut(c['f'][0]);B,mb=cut(c['b'][0]);off={};x=ox
    for k,(im,m,b) in dict(s=(S,ms,c['s']),f=(F,mf,c['f'][0]),b=(B,mb,c['b'][0])).items():
        w,h=int((b[2]-b[0])*Q),int((b[3]-b[1])*Q);A.paste(skin(im,m,c['lift']).resize((w,h),Image.LANCZOS),(x,oy));off[k]=(x,oy,b,w,h);x+=w+3
    full=np.zeros((600,800),bool);b=c['s'];m=cv2.resize(ms.astype('u1'),(b[2]-b[0],b[3]-b[1]),interpolation=cv2.INTER_AREA)>0;y0,x0=b[1]-c['dy'],b[0]-c['dx'];full[y0:y0+m.shape[0],x0:x0+m.shape[1]]=m;return off,full
def uv(off,k,px,py):
    x,y,b,w,h=off[k];return np.stack([x+np.clip((px-b[0])*Q,1,w-2),y+np.clip((py-b[1])*Q,1,h-2)],1)
def carve(parts,full):
    """parts: (outline on the side view, half thickness there, distance from the middle, rounding)"""
    f=np.full(XX.shape+(len(Z),),-9.);own=np.zeros(f.shape,int)
    for n,(P,hw,offs,R) in enumerate(parts):
        m=poly(P)&full;D=nd.distance_transform_edt(m);d=nd.map_coordinates(D,[YY,XX],order=1);D2=nd.distance_transform_edt(~m);o=nd.map_coordinates(D2,[YY,XX],order=1);H=hw(XX,YY)*np.ones(XX.shape);r=np.minimum(R,H);t=H*np.sqrt(np.clip(1-(1-np.clip(d/r,0,1))**2,0,1));t=nd.gaussian_filter(t,.6);t=np.where(d>0,np.maximum(t,.8),-o*.8-.4)
        for s in offs:
            q=np.minimum(t[:,:,None]-np.abs(Z[None,None,:]-s(XX,YY)[...,None] if callable(s) else t[:,:,None]*0+np.abs(Z-s)[None,None,:]),9) if not callable(s) else np.minimum(t[:,:,None]-np.abs(Z[None,None,:]-(s(XX,YY)*np.ones(XX.shape))[...,None]),9)
            own[q>f]=n;f=np.maximum(f,q)
    f=np.pad(f,1,constant_values=-9);v,fc,_,_=measure.marching_cubes(f,0);v=v-1;g=nd.map_coordinates(own.astype(float),np.clip(v,0,None).T,order=0).astype(int)
    p=np.stack([Z[0]+v[:,2]*st,Y[0]+v[:,0]*st,X[0]+v[:,1]*st],1);q=np.stack([p[:,0]/U,(CY-p[:,1])/U,(CX-p[:,2])/U],1)
    if np.einsum('ij,ij->i',q[fc[:,0]],np.cross(q[fc[:,1]],q[fc[:,2]])).sum()<0:fc=fc[:,::-1]
    n=np.zeros_like(q);fn=np.cross(q[fc[:,1]]-q[fc[:,0]],q[fc[:,2]]-q[fc[:,0]])
    for k in range(3):np.add.at(n,fc[:,k],fn)
    return p,q,n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None],fc,g
def paint(c,off,p,q,n,fc,g,rule):
    """each face takes its colour from the view that sees it best"""
    fn=n[fc].mean(1);ctr=p[fc].mean(1);view=rule(ctr,fn,g[fc[:,0]]);key={};V=[];N=[];T=[];F=[]
    side=uv(off,'s',p[:,2]+c['dx'],p[:,1]+c['dy']);front=uv(off,'f',c['f'][1]+p[:,0],p[:,1]+c['dy']);back=uv(off,'b',c['b'][1]-p[:,0],p[:,1]+c['dy']);src=[side,front,back]
    for t,w in zip(fc,view):
        r=[]
        for i in t:
            k=(i,w)
            if k not in key:key[k]=len(V);V.append(q[i]);N.append(n[i]);T.append(src[w][i])
            r.append(key[k])
        F.append(r)
    return [np.array(V),np.array(N),np.array(T),np.array(F)]
def pack(m,shift=(0,0,0)):
    V=m[0]-np.array(shift);k=float(np.abs(V).max());u=np.stack([m[2][:,0]/A.size[0],1-m[2][:,1]/A.size[1]],1);return {'s':k/32000,'p':[b64(np.round(V/k*32000).astype('<i2'))],'i':b64(m[3].astype('<u2')),'n':b64(np.round(m[1]*127).astype('i1')),'c':b64(np.full((len(V),3),255,'u1')),'uv':b64(u.astype('<f4'))}
def rod(P,r,uvf,seg=8,flat=1): # bow, sword and balances are true shapes; points are (from middle, height, along) on the sheet
    P=np.array([[x/U,(CY-y)/U,(CX-z)/U] for x,y,z in P],float);V=[];N=[];T=[];F=[]
    for i,p in enumerate(P):
        t=P[min(i+1,len(P)-1)]-P[max(i-1,0)];t/=np.linalg.norm(t);a=np.cross(t,[.8,0,.6]);a/=np.linalg.norm(a);b=np.cross(t,a);ri=(r[i] if hasattr(r,'__len__') else r)/U
        for j in range(seg+1):th=j/seg*2*np.pi;V.append(p+(a*np.cos(th)+b*np.sin(th)*flat)*ri);N.append(a*np.cos(th)*flat+b*np.sin(th));T.append(uvf(i/(len(P)-1),abs(j/seg*2-1)))
        if i:
            for j in range(seg):e=(i-1)*(seg+1)+j;k=e+seg+1;F+=[(e,k,e+1),(e+1,k,k+1)]
    N=np.array(N);return [np.array(V),N/np.linalg.norm(N,axis=1)[:,None],np.array(T),np.array(F)]
def disc(c,r):
    m=rod([(c[0],c[1]-1,c[2]),(c[0],c[1]+1,c[2]),(c[0],c[1]+5,c[2]),(c[0],c[1]+6.5,c[2])],[r,r,r*.55,.5],sw('gold'),14);return m
sw=lambda k:(lambda a,b:(list(SW).index(k)*40+6+24*b,1062+18*a))
def join(M):
    o=0;F=[]
    for m in M:F.append(m[3]+o);o+=len(m[0])
    return [np.concatenate([m[i] for m in M]) for i in range(3)]+[np.concatenate(F)]
out=[]
for ci,c in enumerate(C):
    off,full=sheet(ci,c);ragged=ci>1
    headw=lambda x,y:np.where(x+(y-300)*.6>432,I_(y,[(240,14),(290,24),(330,36),(365,45),(425,40)]),0)+np.where(x+(y-300)*.6>432,0,I_(y,[(236,20),(252,23),(280,26),(310,21),(345,16)]))
    TORSO=[(508,150),(563,150),(566,200),(600,290),(664,322),(660,352),(590,372),(560,340),(505,322),(520,300),(520,240),(508,205)] if ci else [(508,150),(563,150),(566,178),(584,178),(594,280),(604,300),(664,315),(658,352),(596,378),(560,340),(505,322),(520,300),(520,240),(508,205)]
    LEG=[(498,300),(560,296),(590,325),(592,415),(550,425),(490,440),(492,400),(500,380),(496,335)] if ragged else [(498,300),(560,296),(572,330),(545,375),(548,425),(490,428),(494,400),(503,380),(496,335)]
    tw=lambda x,y:np.minimum(I_(y,[(155,17),(204,20),(212,32),(222,50),(250,55),(290,54),(320,50),(380,46)]),np.where((x>574)&(y<285),13,99))
    lo=lambda s:(lambda x,y:s*I_(y,[(305,34),(340,52),(380,58),(415,64)]))
    parts=[(HEAD,headw,[0],20),(BODY,lambda x,y:I_(y,[(305,26),(330,38),(360,45),(400,45),(428,26)]),[0],34),(TAIL,lambda x,y:I_(y,[(330,8),(380,12),(480,6)]),[0],10),(TORSO,tw,[0],22),
           (FARM,lambda x,y:9.,[lambda x,y:I_(x,[(480,24),(528,48)]),lambda x,y:-I_(x,[(480,24),(528,48)])],9),(LEG,lambda x,y:I_(y,[(305,20),(340,15),(380,12),(420,11)]),[lo(1),lo(-1)],13)]
    if ci==2:parts.append(([(464,146),(492,146),(548,205),(545,228),(518,222),(484,182),(466,172)],lambda x,y:8.,[lambda x,y:I_(x,[(470,70),(505,74),(545,46)])],8))
    if ci==1:parts.append(([(444,214),(468,212),(528,262),(528,290),(505,285),(452,240)],lambda x,y:9.,[lambda x,y:-I_(x,[(450,64),(490,62),(528,48)])],9))
    p,q,n,fc,g=carve(parts,full)
    def rule(ct,fn,own):
        ax=np.abs(fn[:,0]);x,y,z=ct[:,0],ct[:,1],ct[:,2];fr=(fn[:,2]>0)&(ax<.72);bk=(fn[:,2]<0)&(ax<.72)
        okf=((own==0)&(z<425))|((own==0)&(y>345))|((own==1)&(z<470)&(y>345))|((own==3)&((y<232)|(np.abs(x)>36)))|(own==5)
        okb=((own==3)&(y<352))|((own==1)&(z>610))|((own==5)&(np.abs(x)>50))
        if ci==1:okf&=~((own==3)&(y<262)&(x>-30+(262-y)*.0)&(y<262-(x+20)*.62+14)&(y>262-(x+20)*.62-26));okb&=~((own==3)&(y<215)&(y<215))
        if ci==2:okf&=~((own==3)&(x>20)&(y>185)&(y<268))
        return np.where(fr&okf,1,np.where(bk&okb,2,0))
    M=[paint(c,off,p,q,n,fc,g,rule)]
    if ci==0:M+=[rod([(-90,215,442),(-64,230,455),(-40,258,461),(-4,286,476),(44,302,502),(82,308,540),(118,334,592)],[1.6,3.4,3.8,4.2,3.8,3.2,1.4],sw('wood')),rod([(-90,215,442),(118,334,592)],.8,sw('string'),5)]
    if ci==1:
        bl=lambda a,b:(uv(off,'s',np.array([1492+126*a+(b-.5)*7]),np.array([210-73*a+(b-.5)*13]))[0]);gr=lambda a,b:(uv(off,'s',np.array([1424+36*a]),np.array([249-24*a+(b-.5)*5]))[0])
        T=lambda t:(-88+204*t,266-126*t,452+190*t);M+=[rod([T(0),T(.03),T(.05),T(.24)],[2,6,3.2,3.2],gr),rod([T(.25),T(.9),T(1)],[10.5,9.5,.6],bl,8,.22)];g0=np.array(T(.25));M.append(rod([g0+[-14,-24,4],g0+[0,0,0],g0+[14,24,-4]],[2,4,2],sw('steel')))
    if ci==2:
        a,b=(38,194,462),(104,194,494);M+=[rod([a,(71,190,478),b],[2,3,2],sw('gold')),rod([(71,166,478),(71,200,478)],2.2,sw('gold'))]
        for e in(a,b):
            M.append(disc((e[0],262,e[2]),17))
            for k in range(3):M.append(rod([e,(e[0]+16*np.cos(k*2.1),262,e[2]+16*np.sin(k*2.1))],.7,sw('gold'),4))
    body=join(M);side=lambda ct,fn,own:np.zeros(len(ct),int);o={'body':pack(body)};nt=len(body[3])
    for nm,P,hw,hip,kn in(('front',FRONT,[(385,17),(420,17),(450,12),(500,9.5),(548,13)],(484,408),(486,474)),('hind',HIND,[(380,20),(425,18),(455,11),(500,9.5),(550,13)],(634,402),(654,456))):
        for part,cl in(('U',(380,kn[1]+7)),('L',(kn[1]-7,552))):
            pp=poly(P);yy=np.arange(600)[:,None];z=full&pp&(yy>=cl[0])&(yy<=cl[1]);r=carve([([(340,140),(720,140),(720,560),(340,560)],lambda x,y,h=hw:I_(y,h),[0],14)],z);m=paint(c,off,*r,side);pv=hip if part=='U' else kn;o[nm+part]=pack(m,(0,(CY-pv[1])/U,(CX-pv[0])/U));nt+=2*len(m[3])
        o[nm+'At']=[[0,(CY-hip[1])/U,(CX-hip[0])/U],[0,(hip[1]-kn[1])/U,(hip[0]-kn[0])/U]]
    out.append(o);print(ci,len(body[0]),'verts',nt,'tris')
json.dump(out,open(HERE+'riders.json','w'));A.save(HERE+'riders.jpg',quality=84);print([(n,os.path.getsize(HERE+n)//1024) for n in('riders.json','riders.jpg')],A.size)
