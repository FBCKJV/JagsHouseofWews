# The white horse, the saints on white horses, the horsemen of the kings, the horsemen with heads as of lions, and the frog, from the author's own sheets (front, side, back):
#   python horses.py <saint on a white horse> <white horse> <lion-headed horse and rider> <horseman of the kings> <frog>   -> horses.json, horses.jpg
# The outlines are marked on the first sheet, 2000 across; "to" moves them onto the others, and each sheet's own silhouette trims them.
from plain import *
SAINT,WHITE,LION,WAR,FROG=range(5)
def sil(i): # everything that is not the white of the sheet or the shadow on the floor
    c=IM[i];k=c.shape[1]/2000;c=cv2.resize(c,(2000,int(c.shape[0]/k)),interpolation=cv2.INTER_AREA);g=c.astype(int);mn=g.min(2);sat=g.max(2)-mn;near=(mn>(249 if i in(SAINT,WHITE) else 238))&(sat<9);l,n=nd.label(near);bd=np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]]);ar=np.bincount(l.ravel());ar[0]=0;m=~np.isin(l,np.r_[bd[bd>0],np.where(ar>160)[0]]);m[:165]=0;y=np.arange(len(m))[:,None]
    fl={SAINT:960,WHITE:960,LION:940,WAR:985,FROG:740}[i];m&=~((y>fl)&(sat<14)&(mn>(224 if i in(SAINT,WHITE) else 170)));m=nd.binary_opening(m,np.ones((3,3)));l,n=nd.label(m);z=nd.sum(m,l,range(1,n+1));return np.isin(l,1+np.argsort(z)[::-1][:3]),k
class Horse(Plain):
    def prep(s,boxes):
        M,k=sil(s.sheet)
        for v,(x0,y0,x1,y1) in boxes.items():
            m,t,b,d=s.w[v];f=M[y0:y1,x0:x1];c=IM[s.sheet][int(y0*k):int(y1*k),int(x0*k):int(x1*k)];T=cv2.resize(c,(int((x1-x0)*k*s.q),int((y1-y0)*k*s.q)),interpolation=cv2.INTER_AREA);F=cv2.resize(f.astype('u1'),(T.shape[1],T.shape[0]))>0
            ok=nd.binary_erosion(F,iterations=s.er);ok&=(s.sheet in(SAINT,WHITE))|~nd.binary_dilation((T.min(2)>165)&(np.ptp(T.astype(int),axis=2)<30),iterations=2) # no white of the sheet on a dark horse
            e=nd.distance_transform_edt(~ok,return_indices=True)[1];a=T[e[0],e[1]][...,::-1]/255.;l=a.mean(2,keepdims=True);a=np.clip((l+(a-l)*s.sat)*s.lift,0,1);im=Image.fromarray((a*255).astype('u1'));pos=place(im);g=s.g(v)
            full=cv2.warpAffine(f.astype('u1')*255,np.float32([[g,0,750+(x0-m)*g],[0,g,100+(y0-t)*g]]),(1500,2000),flags=cv2.INTER_LINEAR)>127;s.v[v]=((x0,y0),750,d,pos,im.size,full)
SKK=SK
P_=dict(
 trunk=[(664,540),(740,500),(860,500),(1090,495),(1185,515),(1245,640),(1240,700),(1180,775),(1000,778),(840,758),(700,790),(664,660)],
 neck=[(1075,520),(1125,455),(1200,395),(1290,365),(1340,345),(1392,400),(1335,520),(1300,545),(1250,650),(1238,700),(1150,690),(1090,620)],
 head=[(1285,380),(1390,380),(1440,540),(1430,600),(1370,600),(1285,530)],ears=[(1310,335),(1390,335),(1390,402),(1310,402)],
 tail=[(596,570),(690,530),(712,560),(690,700),(692,800),(684,930),(596,930)],
 foreN=[(1088,690),(1205,690),(1168,800),(1147,900),(1166,1040),(1088,1040),(1092,900)],foreF=[(1100,700),(1215,700),(1190,830),(1172,920),(1205,1035),(1100,1035),(1106,900)],
 hindN=[(668,620),(830,620),(795,720),(745,800),(728,880),(718,960),(740,1040),(666,1040),(680,940),(664,830),(690,740)],hindF=[(728,830),(790,700),(860,690),(850,770),(805,830),(788,920),(832,990),(832,1030),(766,1030),(755,920)],
 torso=[(900,300),(1012,300),(1052,420),(1062,520),(1000,570),(888,545),(905,440)],arm=[(935,330),(1000,330),(1045,420),(1112,436),(1112,484),(1040,510),(975,485),(935,420)],
 poll=[(938,200),(1036,200),(1038,320),(945,320)],leg=[(915,480),(1062,500),(1098,640),(1066,730),(1106,758),(998,758),(1020,650),(945,640)])
O=['trunk','neck','head','tail','foreN','foreF','hindN','hindF','ears','torso','arm','poll','leg','cloak']
def horse(names,i,views,boxes,to,tall,rider=1,lion=0,cloak=None,q=.6,lift=1.,sat=1.,st=5.2,extra=None):
    f=Horse(i,views,tall,1,q=q,lift=lift,sat=sat,er=3);f.prep(boxes);sx,sy=to[0][1],to[1][1];gx=lambda x:to[0][0]+(x-680)*sx;gy=lambda y:to[1][0]+(y-520)*sy
    G=f.g('s');W=G*sx;X=lambda x:750+(gx(x)-f.w['s'][0])*G;Y=lambda y:100+(gy(y)-f.w['s'][1])*G;pp=lambda P:f.P('s',[(gx(x),gy(y)) for x,y in P])
    J=lambda t:(lambda y,a=0,q=I_([(Y(y),v*W) for y,v in t]):q(y));K_=lambda t:I_([(X(x),v*W) for x,v in t])
    both=lambda ty,ta:(lambda y,a:np.minimum(J(ty)(y),K_(ta)(a)))
    D={'trunk':dict(hw=both([(495,42),(540,85),(620,111),(700,107),(760,72),(792,46)],[(664,46),(700,90),(760,112),(1000,112),(1150,106),(1200,86),(1245,48)]),R=80*W),
     'neck':dict(hw=(lambda y,a:K_([(1080,92),(1180,82),(1260,80),(1330,74)])(a)) if lion else (lambda y,a:np.minimum(K_([(1080,92),(1180,66),(1260,46),(1320,43),(1390,38)])(a)+np.clip((y-Y(560))*.35,0,40),105*W)),R=44*W),
     'head':dict(hw=J([(380,40),(430,72),(500,76),(560,64),(600,40)]) if lion else J([(380,33),(450,43),(520,31),(600,23)]),R=30*W),
     'tail':dict(hw=J([(540,16),(800,20),(830,16)] if lion else [(545,14),(700,30),(850,28),(925,7)]),R=18*W),
     'foreN':dict(hw=J([(690,45),(800,27),(850,25),(890,18),(960,16),(1000,24),(1025,26)]),off=[-52*W],R=20*W),'hindN':dict(hw=J([(630,48),(740,44),(820,28),(860,26),(900,18),(970,17),(1010,26)]),off=[-60*W],R=22*W)}
    D['foreF']={**D['foreN'],'off':[52*W]};D['hindF']={**D['hindN'],'off':[60*W]}
    if not lion:D['ears']=dict(hw=11*W,off=[33*W,-33*W],R=9*W)
    if rider:
        D['torso']=dict(hw=J([(300,24),(318,46),(340,84),(400,88),(460,80),(520,92),(560,96)]),R=40*W);D['arm']=dict(hw=J([(330,8),(355,20),(400,24),(500,22)]),off=[lambda y,a,s=s:s*np.minimum(K_([(950,90),(1040,92),(1105,62)])(a),J([(330,70),(400,90),(500,96)])(y)) for s in(1,-1)],R=20*W)
        D['poll']=dict(hw=J([(204,10),(225,28),(250,35),(290,32),(318,24)]),R=30*W);D['leg']=dict(hw=J([(490,40),(560,40),(650,30),(690,16),(735,17),(755,22)]),off=[lambda y,a,s=s:s*J([(490,62),(560,96),(640,122),(750,138)])(y) for s in(1,-1)],R=22*W)
    if cloak:D['cloak']=dict(hw=J([(300,60),(420,90),(560,112),(700,108)]),R=26*W)
    keys=list(D);parts=[dict(P=pp(cloak if k=='cloak' else P_[k]),**{'off':[0],**D[k]}) for k in keys];ix={k:n for n,k in enumerate(keys)};isn=lambda o,*k:np.isin(o,[ix[j] for j in k if j in ix])
    def rule(a,y,l,o):
        l=np.abs(l)/W
        F=(isn(o,'trunk','neck')&(a>X(1185))&(y>Y(560)))|(isn(o,'head')&((a>X(1330))|(lion>0)))|isn(o,'foreN','ears')|(isn(o,'foreF')&(l>30))|(isn(o,'torso','arm')&((y<Y(340 if not lion else 395))|(l>58)))|isn(o,'poll')|(isn(o,'leg')&((y>Y(600))|(l>120)))
        B=(isn(o,'trunk')&(a<X(790))&(y>Y(530)))|isn(o,'hindN','hindF','poll','cloak','ears')|(isn(o,'tail')&(lion==0))|(isn(o,'torso','arm')&(y<Y(500)))|(isn(o,'leg')&(l>116))
        return F,B
    x0,x1=X(540 if lion else 590)-6,X(1445)+8
    for n,t in names:
        f.thin=t;M=[f.carve(parts,(-175*W,175*W,Y(195) if rider else Y(330),Y(1045)+4,x0,x1),st,flat=.66,rule=rule)]
        if extra:M+=extra(f,t)
        pack(n,M)
    return f
B0=lambda x0,x1,y0,y1:(x0,y0,x1,y1)
horse([('saint',7000),('saintlo',900)],SAINT,{'s':(957,210,1022,1),'f':(320,210,1027,1),'b':(1679,210,1027,-1)},{'s':(600,195,1440,1040),'f':(140,195,500,1040),'b':(1500,195,1860,1040)},((680,1),(520,1)),1.95)
horse([('white1',9000)],WHITE,{'s':(939,228,1020,1),'f':(293,228,1020,1),'b':(1707,228,1020,-1)},{'s':(552,215,1486,1019),'f':(140,215,446,1019),'b':(1550,215,1864,1019)},((640,1.077),(436,1.16)),1.9,rider=0,q=.9)
def spear(f,t):
    s=f.skin('s',(1062,180,1072,560));P=[(-104,788,1030),(-112,480,1066),(-121,300,1087)];lo=t<2000;sk=lambda a,b:(lambda q:q)(s(a*.0+.9 if a<.0 else .75-.6*a,b))
    i=IM[WAR];return [f.bar(P,[4.5,4.5,4.5],lambda a,b:f.skin('s',(1063,470,1073,300))(a*.5,b),4 if lo else 7),f.bar([(-121,302,1087),(-122,290,1088),(-124,235,1093),(-126,168,1101)],[5,6,12,.8],sw('iron'),4 if lo else 8,.35)]
horse([('cavalry',6500),('cavalrylo',900)],WAR,{'s':(957,168,1042,1),'f':(345,168,1048,1),'b':(1656,172,1045,-1)},{'s':(640,160,1405,1056),'f':(180,160,515,1056),'b':(1490,160,1825,1056)},((705,.965),(555,.975)),2.05,cloak=[(900,300),(985,300),(960,380),(935,500),(928,600),(915,690),(870,660),(800,560),(790,520),(880,515)],sat=1.1,lift=1.08,extra=spear)
horse([('lionh',7000),('lionhlo',1000)],LION,{'s':(957,212,1000,1),'f':(342,212,1003,1),'b':(1658,212,1003,-1)},{'s':(560,200,1430,1016),'f':(165,200,520,1016),'b':(1480,200,1830,1016)},((700,.96),(517,.965)),2.0,lion=1,sat=1.1,lift=1.15)
# ---- "three unclean spirits like frogs" (16:13)
f=Horse(FROG,{'s':(1000,437,824,1),'f':(358,437,824,1)},.7,1,q=.7);f.prep({'s':(695,425,1310,835),'f':(65,425,655,835)});g=f.g('s');P=lambda q:f.P('s',q);y_=lambda y:100+(y-437)*g;a_=lambda x:750+(x-1000)*g;Hy=lambda t:(lambda y,a=0,q=I_([(y_(y),v*g) for y,v in t]):q(y));Ha=lambda t:I_([(a_(x),v*g) for x,v in t])
bw=lambda y,a:np.minimum(Hy([(440,62),(480,105),(560,140),(700,158),(785,95)])(y),Ha([(742,70),(830,165),(950,160),(1080,128),(1180,122),(1250,100),(1300,42)])(a))
parts=[dict(P=P([(742,690),(742,600),(850,510),(960,455),(1080,440),(1240,440),(1305,500),(1300,555),(1230,615),(1120,720),(1030,775),(930,790),(870,700)]),hw=bw,off=[0],R=95*g),dict(P=P([(1155,430),(1240,430),(1245,520),(1155,520)]),hw=30*g,off=[85*g,-85*g],R=28*g),
 dict(P=P([(698,700),(740,650),(850,615),(935,680),(915,770),(1000,812),(985,830),(880,830),(745,790)]),hw=Hy([(640,36),(720,48),(780,40),(800,52),(828,48)]),off=[165*g,-165*g],R=34*g),dict(P=P([(995,650),(1070,615),(1115,650),(1095,700),(1130,770),(1235,795),(1230,812),(1195,828),(1040,810),(1060,770),(1005,700)]),hw=Hy([(620,34),(760,28),(790,40),(826,56)]),off=[lambda y,a,s=s:s*Hy([(620,122),(700,150),(800,98)])(y) for s in(1,-1)],R=26*g)]
f.thin=2600;m=f.carve(parts,(-260*g,260*g,96,546,a_(690),a_(1312)),5.,flat=.6,rule=lambda a,y,l,o:(((o==0)&(a>a_(1130)))|((o==1)&(a>a_(1215)))|((o==3)&(y>y_(600))),np.zeros(len(y),bool)))
M,k=sil(FROG);x0,y0,x1,y1=1355,290,1930,925;c=IM[FROG][int(y0*k):int(y1*k),int(x0*k):int(x1*k)];c=cv2.resize(c,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA);q=M[y0:y1,x0:x1]&(np.ptp(c.astype(int),axis=2)>34);e=nd.distance_transform_edt(~nd.binary_erosion(nd.binary_opening(q,np.ones((3,3))),iterations=3),return_indices=True)[1];pos=place(Image.fromarray(c[e[0],e[1]][...,::-1]))
V,N,T,F=m;n=N[F].mean(1);c_=V[F].mean(1);n/=np.linalg.norm(n,axis=1)[:,None];up=(np.abs(c_[:,0])<.27)&((n[:,1]>.62)|(n[:,2]<-.6))&(c_[:,1]>.2)&~((c_[:,2]>.2)&(n[:,2]>.3)) # the back wears the view from above
r=570/(V[:,2].max()-V[:,2].min());t=np.stack([pos[0]+np.clip(1641-V[:,0]*r-x0,2,x1-x0-3),pos[1]+np.clip(300+(V[:,2].max()-V[:,2])*r-y0,2,y1-y0-3)],1);F=F.copy();F[up]+=len(V);pack('frog',[[np.vstack([V,V]),np.vstack([N,N]),np.vstack([T,t]),F]])
finish('horses',84)
