# The things of the story, from the author's own sheets: python things.py <tomb> <ark> <winepress> <millstone> <key, sword, sickle, harp, palm, censer>  -> things.json, things.jpg, palm.webp
import os,re
src=open(os.path.dirname(os.path.abspath(__file__))+'/buildings.py').read().split('# ---- the temple at Jerusalem')[0];exec(src)
from scipy import ndimage as nd
import cv2
def _clean(a,t=205):
    q=a.astype(float);m=nd.binary_dilation(nd.binary_opening((q.min(2)>t)&(q.max(2)-q.min(2)<16),iterations=2),iterations=5);i=nd.distance_transform_edt(m,return_distances=False,return_indices=True);return a[i[0],i[1]]
RAW=IM[4];IM[:]=[_clean(i,232 if n in(0,2) else 205) for n,i in enumerate(IM)];KS=[i.shape[1]/2000 for i in IM];TOMB,ARK,PRESS,MILL,SIX=range(5)
# ---- the tomb, shut and open: "the graves"
f=view(TOMB,(95,512,760,765),.5);s=view(TOMB,(842,512,1160,765),.5);lid=view(TOMB,(140,470,720,512),.6);slab=view(TOMB,(1395,560,1770,770),.6);ins=view(TOMB,(1330,503,1800,556),.6)
top=lambda x,z:slab(1410+(x+330)/660*340,600+(z+158)/316*130)
o=Solid(764,1/316.,f,s,f,top,427.5,1001,427.5);o.box(-315,315,566,764,-144,144);o.box(-329,329,520,568,-156,156);o.done('tomb')
o=Solid(764,1/316.,f,s,f,top,427.5,1001,427.5)
for a in((-315,315,566,764,110,144),(-315,315,566,764,-144,-110),(-315,-275,566,764,-110,110),(275,315,566,764,-110,110)):o.box(*a)
o.box(-275,275,735,764,-110,110)
A0=[o.v(*p) for p in((-250,556,150),(300,590,150),(270,764,262),(-280,730,262))];q=[slab(1400+x*350,565+y*190) for x,y in((0,0),(1,.18),(1,1),(0,.8))];o.T+=quad(*zip(A0,q));B0=[np.subtract(p,(0,.09,.1)) for p in A0];o.T+=quad(*list(zip(B0,q))[::-1])
for i in range(4):j=(i+1)%4;o.T+=quad((A0[j],q[j]),(A0[i],q[i]),(B0[i],np.add(q[i],3)),(B0[j],np.add(q[j],3)))
o.done('tombopen')
# ---- "the ark of his testament" (11:19)
f=view(ARK,(55,355,800,866),.8);s=view(ARK,(870,355,1270,866),.8);t0=view(ARK,(1475,365,1800,868),.8);o=Solid(860,1/325.,f,s,f,lambda x,z:t0(1637+z*.98,616-x*.98),427.5,1072,427.5)
o.box(-231,231,625,840,-150,150);o.box(-250,250,582,626,-167,167);o.box(-195,195,533,582,-115,115)
for x0,x1,z0,z1 in((-236,236,146,152),(-236,236,-152,-146),(-236,-230,-146,146),(230,236,-146,146)):o.box(x0,x1,540,582,z0,z1)
for x in(-216,216):
    for z in(-134,134):o.box(x-26,x+26,822,860,z-26,z+26)
g=lambda q,y:f(300+q*40,688+(y%12)-6);L=[flats(o.T)]
for z in(-178,178):L.append(rod([o.v(-365,688,z),o.v(365,688,z)],np.full(2,11*o.u),lambda a,b:f(80+a*690,680+b*16),8));L+=[rod([o.v(x+dx,688+18*np.cos(h),z+18*np.sin(h)) for h in np.linspace(0,2*np.pi,11)],np.full(11,6*o.u),lambda a,b:f(202+b*12,670+a*34),6) for x in(-217,217) for dx in(0,)]
from carve import Fig,pmask
import carve
class C2(Fig): # the cherubims, taken out of the front view and given thickness from the side view
    pass
def solidcut(i,box,H,Z,tex,erode=2,st=3.,cz=0,thr=205,n=0,xmid=None): # a shape cut out of one picture, H(d,x,y) half as thick as it is asked to be
    k=KS[i] if i!=SIX else RAW.shape[1]/2000;I0=(IMR[i])[int(box[1]*k):int(box[3]*k),int(box[0]*k):int(box[2]*k)];w,h=int(box[2]-box[0]),int(box[3]-box[1]);c=cv2.resize(I0,(w,h),interpolation=cv2.INTER_AREA).astype(int);m=~(((c.min(2)>thr)&(np.ptp(c,axis=2)<20))|((np.arange(h)[:,None]+box[1]>905)&(i==SIX)&(c.min(2)>135)&(np.ptp(c,axis=2)<26)));l,q=nd.label(m);m=l==1+np.argmax(nd.sum(m,l,range(1,q+1)));m=np.pad(m,6);D=nd.gaussian_filter(nd.distance_transform_edt(m)-nd.distance_transform_edt(~m),.8);ys=np.arange(0,m.shape[0],st);xs=np.arange(0,m.shape[1],st);yy,xx=np.meshgrid(ys,xs,indexing='ij');d=nd.map_coordinates(D,[yy,xx],order=1);t=np.where(d>0,np.maximum(H(d,xx-6+box[0],yy-6+box[1]),st*.6),d);zs=np.arange(-Z,Z+st,st);F=np.minimum(t[...,None]-np.abs(zs),9);F=np.pad(F,1,constant_values=-9);v,fc,_,_=carve.measure.marching_cubes(F,0);v=v-1;v,fc=carve.thinned(v,fc,n);x=xs[0]+v[:,1]*st-6+box[0];y=v[:,0]*st-6+box[1];z=zs[0]+v[:,2]*st;return x,y,z,fc
def mesh_(P,uv,fc):
    P=np.array(P);nn=np.zeros_like(P);fn=np.cross(P[fc[:,1]]-P[fc[:,0]],P[fc[:,2]]-P[fc[:,0]])
    for j in range(3):np.add.at(nn,fc[:,j],fn)
    vol=np.einsum('ij,ij->i',P[fc[:,0]],np.cross(P[fc[:,1]],P[fc[:,2]])).sum()
    if vol<0:fc=fc[:,::-1];nn=-nn
    return [P,nn/np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None],np.array(uv,float),fc]
IMR=[carve.cv2.imread(p) for p in sys.argv[1:]]
x,y,z,fc=solidcut(ARK,(240,355,424,536),lambda d,x,y:np.where(x>300+(y-400)*.4,np.minimum(d*1.4,8),np.minimum(d*1.6,34)),40,None,thr=215,n=1500)
wing=(x>318)&(y<470);z=np.where(wing,z+np.sign(z+1e-6)*0,z)
for m in(1,-1):
    X=(x-427.5)*m;P=[o.v(a,b,c) for a,b,c in zip(X,y,z)];L.append(mesh_(P,[f(a,b) for a,b in zip(427.5+(x-427.5),y)],fc))
pack('ark',L)
# ---- "the great winepress of the wrath of God" (14:19)
f=view(PRESS,(76,610,610,806),.7);s=view(PRESS,(686,610,1222,806),.7);t0=view(PRESS,(1410,325,1924,960),.8);o=Solid(804,1/270.,f,s,s,lambda x,z:t0(1666+x*.95,573+z*.95),343,955,955)
W=265;w=62
o.box(-W,W,615,804,-W,-W+w);o.box(-W,-W+w,615,804,-W+w,W-w);o.box(W-w,W,615,804,-W+w,W-w);o.box(-W,-38,615,804,W-w,W);o.box(38,W,615,804,W-w,W);o.box(-38,38,672,804,W-w,W+52,t=lambda x,z:t0(1666+x*.8,790+(z-W+w)*.7))
n=12;gr=lambda x,z:t0(1666+x*.93,573+z*.93);hy=lambda x,z:650-(1-(x/206)**4)*(1-(z/206)**4)*72-13*np.sin(x*.09+z*.05)*np.cos(z*.1-x*.03)
G=[[(o.v(x,hy(x,z),z),gr(x,z)) for x in np.linspace(-206,206,n)] for z in np.linspace(-206,206,n)]
for i in range(n-1):
    for j in range(n-1):o.T+=quad(G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1])
bz=lambda x,y:f(100+(x-233)*.5,700+(y-740)*.8)
for a in((-108,108,735,838,W+30,W+48),(-108,108,735,838,W+128,W+146),(-108,-88,735,838,W+48,W+128),(88,108,735,838,W+48,W+128)):o.box(*a,f=bz,sd=bz,b=bz,t=lambda x,z:t0(1666+x*.9,573+z*.95))
o.box(-88,88,770,838,W+48,W+128,f=bz,sd=bz,b=bz,t=lambda x,z:t0(1666+x*.06,800+z*.05));o.done('press')
# ---- "a stone like a great millstone" (18:21)
f=view(MILL,(110,280,782,950),.7);e=view(MILL,(1222,527,1888,706),.6);R=330;g=1/R;T=[];n=36;h=95
P=lambda a,r,z:(np.cos(a)*r*g,np.sin(a)*r*g,z*g);U=lambda a,r:f(445+np.cos(a)*r*.985,616-np.sin(a)*r*.985);sq=lambda a:64/max(abs(np.cos(a)),abs(np.sin(a)))
for i in range(n):
    a,b=np.array([i,i+1])/n*2*np.pi
    for m in(1,-1):
        for r0,r1,z0,z1 in((sq,lambda a:200,h+4,h+2),(lambda a:200,lambda a:314,h+2,h),(lambda a:314,lambda a:330,h,h-16)):c=[(P(a,r0(a),m*z0),U(a,r0(a))),(P(a,r1(a),m*z1),U(a,r1(a))),(P(b,r1(b),m*z1),U(b,r1(b))),(P(b,r0(b),m*z0),U(b,r0(b)))];T+=quad(*(c if m>0 else c[::-1]))
    q=lambda k,z:e(1240+abs(((k/n*2)%2)-1)*630,616+z*.88);T+=quad((P(a,330,79),q(i,79)),(P(a,330,-79),q(i,-79)),(P(b,330,-79),q(i+1,-79)),(P(b,330,79),q(i+1,79)))
    T+=quad((P(b,sq(b),99),U(b,80)),(P(b,sq(b),-99),U(b,70)),(P(a,sq(a),-99),U(a,70)),(P(a,sq(a),99),U(a,80)))
pack('mill',[flats(T)])
# ---- the key, the sword, the sickle, the harp and the censer: each cut from its picture and given its own thickness
def item(name,box,H,Z,n,tall,at,st=3.,q=.7,extra=None):
    v_=view(SIX,box,q);x,y,z,fc=solidcut(SIX,box,H,Z,None,st=st,thr=212,n=n);u=tall/(box[3]-box[1]);p=np.stack([(x-at[0])*u,(at[1]-y)*u,z*u],1);M=[mesh_(p,[v_(a,b) for a,b in zip(x,y)],fc)];M+=extra(v_,u,at) if extra else [];pack(name,M)
rd=lambda d,k:np.sqrt(np.clip(2*d*k-d*d,0,None))*(d<k)+k*(d>=k)
item('key',(82,298,304,958),lambda d,x,y:np.where((y>795)&(x>214),np.minimum(d,8),rd(d,19)),24,900,1.,(193,500))
item('sword',(418,296,612,956),lambda d,x,y:np.where(y>495,np.minimum(d*.34,8),rd(d,16)),20,700,1.,(516,955))
item('sickle',(700,304,972,958),lambda d,x,y:np.where(y>705,rd(d,27),np.minimum(d*.4,7)),30,900,1.,(834,830))
def strings(v_,u,at):
    return [rod([((x0-at[0])*u,(at[1]-y0)*u,0),((x1-at[0])*u,(at[1]-y1)*u,0)],np.full(2,1.7*u),lambda a,b:v_(1052,560),3) for x0,y0,x1,y1 in((1093,395,1110,835),(1110,390,1130,800),(1128,395,1149,765),(1146,408,1166,730),(1164,432,1182,695),(1182,460,1199,660),(1202,480,1215,628),(1222,492,1232,596),(1242,494,1249,565),(1260,488,1265,540))]
item('harp',(1010,300,1320,962),lambda d,x,y:np.where(y>885,rd(d,30)+14,np.where(x>1130,rd(d,22)+8,rd(d,24))),48,1300,1.,(1130,955),extra=strings)
v_=view(SIX,(1688,296,1930,960),.7);u=1/660.;at=(1807,300);K_=lambda x,y,z=0:((x-at[0])*u,(at[1]-y)*u,z*u);M=[];n=16;pr=[(652,5),(668,10),(690,24),(730,38),(742,64),(765,82),(795,96),(806,99),(820,93),(850,86),(880,62),(898,30),(908,30),(925,52),(945,66),(955,62)];T=[]
for (y0,r0),(y1,r1) in zip(pr,pr[1:]):
    for i in range(n):
        a,b=np.array([i,i+1])/n*2*np.pi;c=[((np.cos(t)*r*u,(at[1]-y)*u,np.sin(t)*r*u),v_(at[0]+np.cos(t)*r*.93,y)) for t,r,y in((a,r0,y0),(b,r0,y0),(b,r1,y1),(a,r1,y1))];T+=quad(*c)
M.append(flats(T));gd=lambda a,b:v_(1760+b*60,828);M.append(rod([K_(1807+28*np.cos(h),331+28*np.sin(h)) for h in np.linspace(0,2*np.pi,15)],np.full(15,4*u),gd,5))
for h in np.linspace(0,2*np.pi,4)[:3]+.5:M+=carve.chain([K_(1807,360),K_(1807+np.cos(h)*106,800,np.sin(h)*106)],5.5*u,'gold')
pack('censer',M)
t=np.linspace(0,1,40);pack('chain',carve.chain([(a*1.5,-.55*np.sin(np.pi*a)-.75*a,.12*np.sin(a*5)) for a in t]+[(1.5,-.75-b,.0) for b in np.linspace(.1,1,10)],.045,'iron')) # "a great chain in his hand" (20:1)
finish('things',85)
c=RAW;k=c.shape[1]/2000;b=c[int(300*k):int(958*k),int(1335*k):int(1636*k)].astype(np.float32);m=np.ptp(b,axis=2)>24;m=nd.binary_opening(m,iterations=1);e=nd.distance_transform_edt(~nd.binary_erosion(m),return_distances=False,return_indices=True);r=np.dstack([b[e[0],e[1]][...,::-1],np.clip(nd.gaussian_filter(m.astype(float),1)*1.35,0,1)*255]).clip(0,255).astype('u1');Image.fromarray(r).resize((234,512),Image.LANCZOS).save(HERE+'palm.webp',quality=82)
