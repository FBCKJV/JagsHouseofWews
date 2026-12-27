# The buildings, the great white throne and the opened book, from the author's own sheets:
#   python buildings.py <temple at Jerusalem> <temple in heaven> <gate tower> <wall> <second house> <great white throne> <open book>
# -> buildings.json, buildings.jpg. Every piece is a true solid, measured on its sheet, wearing the picture that faces it. x and z are in the sheet's own points.
from carve import *
TEMPLE,HEAVEN,TOWER,WALL,HOUSE,THRONE,BOOK=range(7);KS=[i.shape[1]/(1344 if n<5 else 2000) for n,i in enumerate(IM)]
def view(i,b,q=1.,fix=None): # a piece of a sheet laid in the skin; gives back where a mark on the sheet falls
    k=KS[i];c=IM[i][int(b[1]*k):int(b[3]*k),int(b[0]*k):int(b[2]*k)][...,::-1].copy()
    if fix:c=fix(c.astype(float),k).clip(0,255).astype('u1')
    im=Image.fromarray(c).resize((int((b[2]-b[0])*q),int((b[3]-b[1])*q)),Image.LANCZOS);p=place(im);w,h=im.size
    return lambda x,y:(p[0]+min(max((x-b[0])*q,1.5),w-2.5),p[1]+min(max((y-b[1])*q,1.5),h-2.5))
def flats(T):
    V=np.array([p for t in T for p,_ in t],float);U=np.array([u for t in T for _,u in t],float);F=np.arange(len(V)).reshape(-1,3);n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);l=np.linalg.norm(n,axis=1);k=l>1e-9;n=n/np.maximum(l,1e-9)[:,None];return [V,np.repeat(n,3,0),U,F[k]]
def quad(a,b,c,d):return [(a,b,c),(a,c,d)]
def clip(P): # cut an outline into triangles
    P=[tuple(p) for p in P];cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    if sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))<0:P=P[::-1]
    o=[];g=0
    while len(P)>3 and g<999:
        g+=1
        for i in range(len(P)):
            a,b,c=P[i-1],P[i],P[(i+1)%len(P)]
            if cr(a,b,c)>1e-9 and not any(cr(a,b,p)>=0 and cr(b,c,p)>=0 and cr(c,a,p)>=0 for p in P if p not in(a,b,c)):o.append((a,b,c));P.pop(i);break
        else:P.pop(0)
    return o+[tuple(P)]
class Solid:
    """y runs down as on the sheet, from the ground line y0; f,s,b,t give the skin for the front, side, back and top"""
    def __init__(s,y0,u,f,sd,b,t,cx,cz,cb=None):s.y0=y0;s.u=u;s.f=f;s.s=sd;s.b=b;s.t=t;s.cx=cx;s.cz=cz;s.cb=cb if cb is not None else cx;s.T=[]
    def v(s,x,y,z):return (x*s.u,(s.y0-y)*s.u,z*s.u)
    def box(s,x0,x1,y0,y1,z0,z1,f=None,sd=None,b=None,t=None,skip=''):
        f=f or s.f;sd=sd or s.s;b=b or s.b;t=t or s.t;v=s.v;X=lambda x,y:f(s.cx+x,y);Z=lambda z,y:sd(s.cz+z,y);B=lambda x,y:b(s.cb-x,y)
        if 'f' not in skip:s.T+=quad((v(x0,y1,z1),X(x0,y1)),(v(x1,y1,z1),X(x1,y1)),(v(x1,y0,z1),X(x1,y0)),(v(x0,y0,z1),X(x0,y0)))
        if 'b' not in skip:s.T+=quad((v(x1,y1,z0),B(x1,y1)),(v(x0,y1,z0),B(x0,y1)),(v(x0,y0,z0),B(x0,y0)),(v(x1,y0,z0),B(x1,y0)))
        s.T+=quad((v(x1,y1,z1),Z(z1,y1)),(v(x1,y1,z0),Z(z0,y1)),(v(x1,y0,z0),Z(z0,y0)),(v(x1,y0,z1),Z(z1,y0)))+quad((v(x0,y1,z0),Z(z0,y1)),(v(x0,y1,z1),Z(z1,y1)),(v(x0,y0,z1),Z(z1,y0)),(v(x0,y0,z0),Z(z0,y0)))
        if 't' not in skip:
            m=getattr(t,'n',0);cut=lambda a,b:[a]+([m*j for j in range(int(np.ceil(a/m+1e-6)),int(np.floor(b/m-1e-6))+1)] if m else [])+[b]
            for xa,xb in zip(cut(x0,x1),cut(x0,x1)[1:]):
                for za,zb in zip(cut(z0,z1),cut(z0,z1)[1:]):
                    e=1e-4;s.T+=quad((v(xa,y0,zb),t(xa+e,zb-e)),(v(xb,y0,zb),t(xb-e,zb-e)),(v(xb,y0,za),t(xb-e,za+e)),(v(xa,y0,za),t(xa+e,za+e)))
        if 'u' in skip:s.T+=quad((v(x0,y1,z0),t(x0,z0)),(v(x1,y1,z0),t(x1,z0)),(v(x1,y1,z1),t(x1,z1)),(v(x0,y1,z1),t(x0,z1)))
    def spikes(s,x0,x1,z0,z1,y,h,step,g): # the little gold points along a roof
        for (ax,az),(bx,bz) in(((x0,z1),(x1,z1)),((x0,z0),(x1,z0)),((x0,z0),(x0,z1)),((x1,z0),(x1,z1))):
            n=max(2,int(np.hypot(bx-ax,bz-az)/step))
            for i in range(n):
                q=(i+.5)/n;x=ax+(bx-ax)*q;z=az+(bz-az)*q;r=step*.4;c=[s.v(x+dx*r,y,z+dz*r) for dx,dz in((-1,0),(0,1),(1,0),(0,-1))];p=s.v(x,y-h,z)
                for j in range(4):s.T.append(((c[j],g(.1,.2)),(c[(j+1)%4],g(.1,.8)),(p,g(.9,.5))))
    def column(s,x,z,prof,pic,n=14): # prof: (y, radius); pic: the picture of it across its own width
        for (ya,ra),(yb,rb) in zip(prof,prof[1:]):
            for i in range(n):
                a,b=i/n*2*np.pi,(i+1)/n*2*np.pi;P=lambda t,y,r:(s.v(x+np.sin(t)*r,y,z+np.cos(t)*r),pic(np.sin(t),y));s.T+=quad(P(a,yb,rb),P(b,yb,rb),P(b,ya,ra),P(a,ya,ra))
    def prism(s,P,off0,off1,along,face,edge):
        """an outline given thickness. along 'x': the outline is on the front view and runs back from off1 to off0; along 'z': on the side view"""
        put=(lambda p,t:s.v(p[0]-s.cx,p[1],t)) if along=='x' else (lambda p,t:s.v(t,p[1],p[0]-s.cz));T=[]
        for t in clip(P):
            for o in(off0,off1):
                q=[(put(p,o),face(*p)) for p in t];n=np.cross(np.subtract(q[1][0],q[0][0]),np.subtract(q[2][0],q[0][0]))[2 if along=='x' else 0]
                T.append(q if (n>0)==(o==off1) else q[::-1])
        m=np.array(P,float);ar=sum(m[i][0]*m[(i+1)%len(m)][1]-m[(i+1)%len(m)][0]*m[i][1] for i in range(len(m)))
        for i in range(len(P)):
            a,b=P[i],P[(i+1)%len(P)];nx,ny=(b[1]-a[1],-(b[0]-a[0])) if ar>0 else (-(b[1]-a[1]),b[0]-a[0])
            q=quad(*[(put(p,o),edge(p,(o-off0)/(off1-off0),nx,ny)) for p,o in((a,off0),(b,off0),(b,off1),(a,off1))]);n=np.cross(np.subtract(q[0][1][0],q[0][0][0]),np.subtract(q[0][2][0],q[0][0][0]));w=n@(np.array([nx,-ny,0]) if along=='x' else np.array([0,-ny,nx]))
            T+=q if w>0 else [t[::-1] for t in q]
        s.T+=T
    def done(s,n):pack(n,[flats(s.T)])
gold=lambda t,u:sw('gold')(t,u)
def spread(p,b,n=60.):  # a plain patch laid over and over (turned about at each edge)
    tri=lambda v:abs((v/n)%2-1)
    f=lambda x,z:p(b[0]+(b[2]-b[0])*tri(x),b[1]+(b[3]-b[1])*tri(z));f.n=n;return f
def without(b,cols,src): # take painted pillars off the wall behind them: cols [(x0,x1,y0,y1)], src: how wide a strip beside to use
    def f(c,k):
        for x0,x1,y0,y1,d in cols:
            X0,X1,Y0,Y1=[int(v*k) for v in(x0-b[0],x1-b[0],y0-b[1],y1-b[1])];w=X1-X0;s=int(src*k);e=int(d*k)
            st=c[Y0:Y1,(X1+1 if e>0 else X0-s-1):(X1+1+s if e>0 else X0-1)];t=np.concatenate([st,st[:,::-1]],1);c[Y0:Y1,X0:X1]=np.tile(t,(1,w//t.shape[1]+1,1))[:,:w]
        return c
    return f
# ---- the temple at Jerusalem
b=(50,222,402,580);f=view(TEMPLE,b,1.25,without(b,[(148,184,344,528,1),(269,304,344,528,-1)],7));s=view(TEMPLE,(446,222,916,580),1.);bk=view(TEMPLE,(944,222,1294,580),.8);fc=view(TEMPLE,(145,342,187,528),1.4);st=spread(s,(470,538,540,568));cb=1118
o=Solid(576,1/351.,f,s,bk,st,226,640,cb);o.box(-172,172,531,576,-190,189)
for i in range(9):o.box(-163+i*4,163-i*4,531+i*5,576,189,196+i*9.2,skip='b',t=lambda x,z:f(226+x,533+(z-189)*.45))
o.box(-161,161,400,531,-181,89);o.box(-166,166,379,400,-185,93);o.spikes(-164,164,-183,91,379,10,9,gold)
o.box(-108,108,320,531,-130,135);o.box(-115,115,294,320,-132,137);o.spikes(-113,113,-130,135,294,10,9,gold);o.box(-86,86,294,342,135,193,skip='ub');o.spikes(-84,84,137,191,294,9,9,gold)
o.box(-82,82,258,294,-81,115);o.box(-85,85,236,258,-85,118);o.spikes(-83,83,-83,116,236,10,9,gold)
for x in(-61,61):o.column(x,168,[(343,17),(365,14.5),(372,12.5),(512,13),(520,16),(531,16)],lambda q,y:fc(166+q*13.5,min(y,526)))
o.done('temple')
# ---- the temple of God in heaven, its doorway standing open
b=(50,218,420,580);f=view(HEAVEN,b,1.25,without(b,[(117,147,376,534,1),(166,194,376,534,-1),(276,305,376,534,1),(324,354,376,534,-1)],8));s=view(HEAVEN,(468,218,886,580),1.);bk=view(HEAVEN,(928,218,1294,580),.8);fc=view(HEAVEN,(116,376,148,536),1.6);st=spread(f,(70,410,82,470));T_=spread(s,(556,300,574,318))
o=Solid(575,1/353.,f,s,bk,T_,235,678,1111);o.box(-179,179,535,575,-204,42)
for i in range(10):o.box(-138-i*4.4,138+i*4.4,535+i*4,575,42,56+i*16.4,skip='b',t=lambda x,z:f(235+x,540+(z-42)*.2))
o.box(-171,171,376,535,-198,74);o.box(-179,179,338,376,-205,80);o.box(-118,118,338,376,80,138,skip='ub');o.box(-109,109,285,338,-154,70);o.box(-117,117,257,285,-160,80);o.box(-108,108,245,257,-150,70)
for x in(-112,112):
    for z in(-153,73):o.column(x+(5 if x<0 else -5),z,[(222,0),(232,2.5),(240,4),(257,4.5)],lambda q,y:gold(.5,.5+q*.4),8)
for x in(-172,172):
    for z in(-198,74):o.column(x,z,[(302,0),(314,2.5),(322,4),(338,4.5)],lambda q,y:gold(.5,.5+q*.4),8)
for x in(-103,-55,55,103):o.column(x,114,[(376,15),(396,12.5),(402,10.5),(522,11),(528,13.5),(535,13.5)],lambda q,y:fc(132+q*11,y))
o.done('templeH')
# ---- a gate tower, open through the midst
def dark(b):
    def g(c,k):m=(c.min(2)>232)&(c.max(2)-c.min(2)<14);m=nd.binary_dilation(m,iterations=2);Y=np.arange(c.shape[0])[:,None]>(440-b[1])*k;c[m&Y]=(34,27,21);return c
    return g
f=view(TOWER,(90,158,421,674),1.);bs=(539,158,806,674);s=view(TOWER,bs,1.,dark(bs));bk=view(TOWER,(925,158,1256,674),.8);st=spread(f,(100,330,160,390));o=Solid(672,1/512.,f,s,bk,st,255.5,672,1089.5)
W,D,T0=161,130,193;ax=np.linspace(-52,52,15);ay=lambda x:470+(abs(x)/52)**1.9*62 if abs(x)<51.9 else 672
o.box(-W,-52,T0,672,-D,D,skip='');o.box(52,W,T0,672,-D,D);v=o.v
for x0,x1 in zip(ax,ax[1:]):
    y0,y1=[470+(abs(x)/52)**1.9*62 for x in(x0,x1)]
    o.T+=quad((v(x0,y0,D),f(255.5+x0,y0)),(v(x1,y1,D),f(255.5+x1,y1)),(v(x1,T0,D),f(255.5+x1,T0)),(v(x0,T0,D),f(255.5+x0,T0)))+quad((v(x1,y1,-D),bk(1089.5-x1,y1)),(v(x0,y0,-D),bk(1089.5-x0,y0)),(v(x0,T0,-D),bk(1089.5-x0,T0)),(v(x1,T0,-D),bk(1089.5-x1,T0)))
    for za,zb in zip((-D,-120,-60,0,60,120),(-120,-60,0,60,120,D)):o.T+=quad((v(x0,T0,zb),st(x0,zb)),(v(x1,T0,zb),st(x1,zb)),(v(x1,T0,za),st(x1,za)),(v(x0,T0,za),st(x0,za)))+quad((v(x0,y0,za),st(x0,za)),(v(x1,y1,za),st(x1,za)),(v(x1,y1,zb),st(x1,zb)),(v(x0,y0,zb),st(x0,zb)))
for a,b_ in((-162,-113),(-92,-42),(-24,24),(42,92),(113,162)):
    o.box(a,b_,161,T0,D-16,D);o.box(a,b_,161,T0,-D,-D+16)
for a,b_ in((-129,-80),(-72,-34),(-24,24),(36,72),(80,129)):
    o.box(-W,-W+16,161,T0,a,b_);o.box(W-16,W,161,T0,a,b_)
cy=[(sx*(W-16),sz*(D-16)) for sx in(-1,1) for sz in(-1,1)]
for x,z in cy:o.box(x-32,x+32,228,300,z-32,z+32,f=lambda X,Y:f(119+(X-255.5-x)*.8,Y),b=lambda X,Y:f(119+(X-1089.5+x)*.8,Y),sd=lambda Z,Y:s(569+(Z-672-z)*.8,Y),skip='u')
for z,m in((D,1),(-D,-1)):o.box(-25,25,220,300,min(z,z+m*16),max(z,z+m*16),skip='u')
o.done('tower')
# ---- a length of the wall
f=view(WALL,(52,274,540,545),.9);s=view(WALL,(600,272,740,545),1.);bk=view(WALL,(806,274,1294,545),.7);st=spread(f,(60,420,140,470));o=Solid(543,1/268.,f,s,bk,st,295,672,1050)
o.box(-242,242,325,543,-50,50);o.box(-242,242,305,325,19,50);o.box(-242,242,336,360,-62,-50,skip='u',b=bk)
for a,b_ in((53,109),(126,180),(197,250),(268,322),(341,393),(411,464),(483,537)):o.box(a-295,b_-295,276,305,19,50)
o.box(-27,27,304,352,50,66,skip='u')
o.done('wall')
# ---- the second house, low and wide, with its dome
f=view(HOUSE,(50,364,442,518),1.);s=view(HOUSE,(490,368,778,518),1.);bk=view(HOUSE,(903,364,1296,518),.8);st=spread(f,(60,385,100,412));dm=view(HOUSE,(243,304,334,348),1.6);dr=view(HOUSE,(232,344,346,368),1.2);o=Solid(515,1/207.,f,s,bk,st,246,634,1098.5)
o.box(-192,192,382,515,-141,141,t=st);H=366
for a in((-195,195,-144,-130),(-195,195,130,144),(-195,-181,-130,130),(181,195,-130,130)):o.box(a[0],a[1],H,384,a[2],a[3],skip='u')
o.box(-14,72-14,344,384,-48,58,f=lambda x,y:dr(x+43-0 if False else 232+(x-232)*.9,min(y,366)),sd=lambda z,y:dr(236+(z-586)*1.,min(y,366)),b=lambda x,y:dr(236+(1112.5-x+0)%110,min(y,366)))
pr=[(344-46*np.sin(q),46*np.cos(q)) for q in np.linspace(np.pi/2,0,8)];o.column(24,5,pr,lambda q,y:dm(288.5+q*42,y+3),20)
o.box(-52,10,503,515,141,166);o.done('house2')
# ---- "And I saw a great white throne" (20:11)
f=view(THRONE,(88,248,676,1004),.8);s=view(THRONE,(744,248,1300,1004),.75);t=view(THRONE,(1360,344,1892,902),.7);M=spread(s,(830,470,866,590),70);X=381;Z=1021
o=Solid(1000,1/140.,f,s,M,lambda x,z:t(1626+x/1.1,min(max(623.5+z/1.1,350),896)),X,Z)
for h,y0,y1,z0,z1 in((288,963,1000,747,1295),(256,928,963,775,1248),(223,893,928,785,1200),(197,855,893,789,1155)):o.box(-h,h,y0,y1,z0-Z,z1-Z)
ed=lambda p,q,nx,ny:M(p[0]+p[1],q*50);z0,z1=822-Z,882-Z
o.prism([(262,855),(262,455),(255,440),(255,418),(300,418),(318,385),(345,358),(381,326),(417,358),(444,385),(462,418),(507,418),(507,440),(500,455),(500,855)],z0,z1,'x',f,ed)
for m in(1,-1):
    F=lambda P:[(X+m*(x-X),y) for x,y in P]
    o.prism(F([(264,420),(264,408),(279,337),(295,408),(295,420)]),z0+18,z1-18,'x',f,ed);o.prism(F([(350,362),(320,345),(306,315),(304,288),(326,265),(333,300),(354,335)]),z0+22,z1-22,'x',f,ed)
o.prism([(381,340),(360,322),(364,308),(349,300),(358,282),(372,276),(381,252),(390,276),(404,282),(413,300),(398,308),(402,322)],z0+18,z1-18,'x',f,ed)
o.box(-96,96,735,855,882-Z,1040-Z);o.box(-94,94,690,735,882-Z,1050-Z)
for m in(1,-1):
    a,b_=(92,150) if m>0 else(-150,-92)
    def lion(p,q,nx,ny):return f(X+a+(b_-a)*q,p[1]) if nx>abs(ny)*.45 else M(p[0],q*50)
    o.prism([(865,855),(865,602),(888,600),(898,622),(925,642),(1015,642),(1035,632),(1065,642),(1083,670),(1078,700),(1070,715),(1081,745),(1060,775),(1070,800),(1084,828),(1084,855)],a,b_,'z',s,lion)
    p0=(m*200,104,748,893);p1=(m*247,252,830,963);
    for x,z,ya,yb in(p0,p1):o.box(x-17,x+17,ya,yb,z-17,z+17,f=lambda u,v_:s(812+(u-X-x)*.8,765+(v_-ya)*.8),sd=lambda u,v_:s(812+(u-Z-z)*.8,765+(v_-ya)*.8),t=lambda x_,z_:M(x_,z_));o.box(x-21,x+21,ya-8,ya+4,z-21,z+21,f=M,sd=M,t=M,skip='u')
    for i in range(1,5):q=i/5;x=p0[0]+(p1[0]-p0[0])*q;z=104+148*q;y=762+82*q;o.column(x,z,[(y,6),(y+22,5),(y+50,11),(y+78,6),(y+112,8)],lambda q_,y_:M(q_*20,y_),8)
    n=8;c=[]
    for q in(0,1):
        x=p0[0]+(p1[0]-p0[0])*q;z=104+148*q;y=752+84*q;c.append([o.v(x+dx,y+dy,z) for dx,dy in((-9,0),(9,0),(9,20),(-9,20))])
    cc=np.mean(c,(0,1))
    for j in range(4):
        q=quad((c[0][j],M(0,0)),(c[1][j],M(148,0)),(c[1][(j+1)%4],M(148,20)),(c[0][(j+1)%4],M(0,20)));nn=np.cross(np.subtract(q[0][1][0],q[0][0][0]),np.subtract(q[0][2][0],q[0][0][0]));mid=np.mean([c[0][j],c[1][j],c[0][(j+1)%4],c[1][(j+1)%4]],0);o.T+=q if nn@(mid-cc)>0 else [t_[::-1] for t_ in q]
o.done('wthrone')
# ---- "and the books were opened" (20:12)
t=view(BOOK,(1322,402,1930,820),.85);e=view(BOOK,(795,652,1222,708),.9);u=1/600.;T=[];V=lambda x,y,z:(x*u,y*u,z*u);tx=lambda x,z:t(1626+x,610+z)
def slab(x,z,y0,y1,skin):
    for a in(quad((V(-x,y0,z),skin(-x,0)),(V(x,y0,z),skin(x,0)),(V(x,y1,z),skin(x,1)),(V(-x,y1,z),skin(-x,1))),quad((V(x,y0,-z),skin(-x,0)),(V(-x,y0,-z),skin(x,0)),(V(-x,y1,-z),skin(x,1)),(V(x,y1,-z),skin(-x,1))),quad((V(x,y0,z),skin(-z,0)),(V(x,y0,-z),skin(z,0)),(V(x,y1,-z),skin(z,1)),(V(x,y1,z),skin(-z,1))),quad((V(-x,y0,-z),skin(-z,0)),(V(-x,y0,z),skin(z,0)),(V(-x,y1,z),skin(z,1)),(V(-x,y1,-z),skin(-z,1)))):T.extend(a)
slab(300,205,0,16,lambda a,b:sw('wood')(.3+b*.3,(a+300)/600));T+=quad((V(-300,16,205),tx(-300,205)),(V(300,16,205),tx(300,205)),(V(300,16,-205),tx(300,-205)),(V(-300,16,-205),tx(-300,-205)));T+=quad((V(-300,0,-205),sw('wood')(.2,.2)),(V(300,0,-205),sw('wood')(.2,.8)),(V(300,0,205),sw('wood')(.8,.8)),(V(-300,0,205),sw('wood')(.8,.2)))
xs=np.r_[-280,np.linspace(-250,-6,11),0,np.linspace(6,250,11),280];hh=lambda x:16 if abs(x)>=279 else 16+58*np.sin(np.clip((abs(x)+6)/256,0,1)**.42*np.pi*.5)*(1-.18*(abs(x)/250)**2)+6*np.sin(abs(x)/250*np.pi)
for a,b_ in zip(xs,xs[1:]):
    ha,hb=hh(a),hh(b_);T+=quad((V(a,ha,193),tx(a,190)),(V(b_,hb,193),tx(b_,190)),(V(b_,hb,-193),tx(b_,-193)),(V(a,ha,-193),tx(a,-193)))
    ez=lambda x,h:e(800+(x+280)*.74,704-(h-16)*.8);T+=quad((V(a,16,193),ez(a,16)),(V(b_,16,193),ez(b_,16)),(V(b_,hb,193),ez(b_,hb)),(V(a,ha,193),ez(a,ha)))+quad((V(b_,16,-193),ez(b_,16)),(V(a,16,-193),ez(a,16)),(V(a,ha,-193),ez(a,ha)),(V(b_,hb,-193),ez(b_,hb)))
pack('openbook',[flats(T)])
finish('buildings',85)
