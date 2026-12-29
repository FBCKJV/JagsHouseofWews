# ---- "four and twenty elders sitting, clothed in white raiment; and they had on their heads crowns of gold" (4:4)
W=(905,690,1015,750)
f=Plain(ELDER,{'f':(361,160,1060,1),'s':(1000,160,1052,1),'b':(1641,160,1052,-1)},2.2,1,q=.62,lift=1.1,sat=1.1,fills=[('s',[(795,622),(1092,622),(1092,674),(1062,674),(1084,740),(1084,1060),(1036,1060),(1036,838),(805,838),(805,762),(1034,762),(1024,674),(795,674)],W),('b',[(1410,630),(1470,630),(1470,762),(1820,762),(1820,630),(1870,630),(1870,1060),(1815,1060),(1815,836),(1470,836),(1470,1060),(1410,1060)],(1560,620,1700,740)),('f',[(135,630),(186,630),(186,780),(135,780)],(300,730,420,800)),('f',[(537,630),(590,630),(590,780),(537,780)],(300,730,420,800))])
f.thin=6500
hs=[(872,195),(905,176),(950,170),(1000,182),(1012,215),(1012,245),(1026,290),(1018,320),(1027,400),(1018,430),(985,408),(950,350),(900,345),(820,405),(815,385),(842,325),(868,250)]
hf=[(300,200),(330,176),(361,170),(395,176),(425,200),(427,240),(440,290),(455,350),(415,365),(405,410),(361,428),(320,410),(308,365),(268,350),(285,290),(298,240)]
ts=[(875,345),(960,360),(1000,430),(1025,500),(1045,570),(1100,600),(1160,650),(1212,680),(1225,740),(1258,855),(1245,985),(1085,992),(1080,770),(815,765),(800,700),(802,560),(808,430),(840,370)]
tf=[(268,352),(455,352),(505,375),(530,440),(535,560),(530,640),(552,760),(562,900),(545,992),(180,992),(172,900),(178,760),(195,640),(192,560),(200,440),(222,375)]
bh=[(1577,200),(1641,172),(1704,200),(1722,300),(1740,352),(1700,400),(1650,420),(1590,395),(1548,350),(1565,290)];bt=[(1500,365),(1550,350),(1740,352),(1790,385),(1850,540),(1858,600),(1815,640),(1810,765),(1800,985),(1480,985),(1470,765),(1470,640),(1425,600),(1435,500)]
sl=[(858,385),(905,362),(950,400),(985,480),(1010,540),(1085,592),(1072,640),(960,636),(880,632),(856,560),(850,450)];hn=[(1072,602),(1110,598),(1160,625),(1197,662),(1188,676),(1150,672),(1098,652),(1070,632)]
ft=[(1112,985),(1200,978),(1240,1000),(1290,1022),(1292,1050),(1115,1050)];sf=[(222,375),(192,440),(150,555),(150,615),(205,632),(290,690),(300,640),(260,600),(262,420)];sf2=[(722-x,y) for x,y in sf];ff=[(238,970),(295,970),(300,1062),(208,1062)];ff2=[(722-x,y) for x,y in ff]
f.prep({'s':[hs,ts,sl,hn,ft],'f':[hf,tf,sf,sf2,ff,ff2],'b':[bh,bt]});G_=f.g('f');yy=lambda y:100+(y-160)*f.g('s')
T3=lambda t:I_([(yy(y),v*G_) for y,v in t]);ar=T3([(362,92),(420,132),(500,158),(560,172),(640,172)]);two=lambda g:[lambda y,c:g(y),lambda y,c:-g(y)]
f.add(f.cut([f.body(hf,hs,((0,60),(20,58),(34,46),(48,22)),R=36),f.body(tf,ts,((0,999),),R=52,sig=7),
 dict(P=f.P('s',sl),hw=by([(yy(362),26*G_),(yy(420),40*G_),(yy(600),42*G_)]),off=two(ar),R=20),dict(P=f.P('s',hn),hw=38*G_,off=two(lambda y:116*G_+0*y),R=9),
 dict(P=f.P('s',ft),hw=42*G_,off=two(lambda y:108*G_+0*y),R=12)],(-112,112,94,548,640,900),6.6,flat=.78,rule=lambda a,y,l,o:((o!=4)&~((o==0)&(np.abs(l)>30)&(y<yy(330)))&~((o==0)&(a<750+(935-1000)*f.g('s'))),(o!=4)&~((o==0)&(np.abs(l)>38)))))
# the crown stands off the head, eight points about
c=f.xyz(np.array([f.at(0,236,941)],float))[0];u=cloth(ELDER,(296,190,430,238));r0=69*G_/f.unit;T=[];n=64;H=lambda i:(40+(34 if i%8==0 else 22 if i%8 in(1,7) else 8 if i%8 in(2,6) else 0))*G_/f.unit
for i in range(n):
    P=[]
    for j in(i,i+1):
        a=j/n*2*np.pi;x=np.sin(a);z=np.cos(a);m=361+62*(abs((j/8)%2-1)*2-1)
        P+=[(c+np.array([x*r0,0,z*r0*1.05]),u(m,237)),(c+np.array([x*r0*1.07,H(j),z*r0*1.12]),u(m,237-min(H(j)*f.unit/G_,44)))]
    T+=quad(P[0],P[2],P[3],P[1])
m=flats(T);f.add(m,inside([m[0]*1.,m[1]*1.,m[2]*1.,m[3].copy()]))
# his seat
w=cloth(ELDER,(725,385,1095,1060),.62);gr=lambda h,t:w(758+30*t,470+abs(((h/280)%2)-1)*150);put=lambda x,y,t:tuple(f.xyz(np.array([f.at(t,y,x)],float))[0])
S=lambda P,a,b,mid=None:slab(P,mid or tuple(np.mean(P,0)),put,w,gr,a,b)
for k in(1,-1):
    f.add(S([(732,393),(768,393),(797,620),(812,765),(800,1052),(751,1052),(764,765),(750,560)],*sorted((k*166,k*208)),mid=(778,700)),
     S([(1026,668),(1060,668),(1080,740),(1080,1052),(1041,1052),(1040,765)],*sorted((k*176,k*218)),mid=(1055,800)),S([(797,630),(1060,630),(1085,636),(1090,652),(1080,668),(1060,671),(797,664)],*sorted((k*176,k*224)),mid=(930,650)),
     S([(808,768),(1041,768),(1041,833),(805,833)],*sorted((k*182,k*212))),S([(806,972),(1041,972),(1041,998),(804,998)],*sorted((k*186,k*206))))
bk=cloth(ELDER,(1470,768,1815,833),.62);bkw=lambda x,y:bk(1480+(x*13)%300,775+(y*7)%50)
def rail(x0,x1,y0,y1,la=188): # crosswise, its long face from the back view
    T=[];q=lambda x,y,t:put(x,y,t);b=lambda t,v:bk(1641+t*.85,770+60*v)
    for x in(x0,x1):T+=quad((q(x,y0,-la),b(-la,0)),(q(x,y0,la),b(la,0)),(q(x,y1,la),b(la,1)),(q(x,y1,-la),b(-la,1)))
    for y in(y0,y1):T+=quad((q(x0,y,-la),b(-la,.2)),(q(x0,y,la),b(la,.2)),(q(x1,y,la),b(la,.6)),(q(x1,y,-la),b(-la,.6)))
    m=flats(T);c=np.array(put((x0+x1)/2,(y0+y1)/2,0));s=np.einsum('ij,ij->i',m[1],m[0]-c)<0;m[1][s]*=-1;F=m[3];fl=s[F[:,0]];F[fl]=F[fl][:,::-1];return m
f.add(rail(740,764,415,475),rail(752,776,540,585),rail(780,1041,765,785),rail(770,806,785,833),rail(1041,1075,785,833),rail(900,935,975,995))
pack('elder',f.M)
# ---- "seven lamps of fire burning before the throne" (4:5)
u=cloth(LAMP,(200,272,585,1072),.9);Kq=2.1/790
def lath(P,seg=30,mid=390):
    V=[];N=[];U=[];F=[];P=np.array(P,float);d=np.gradient(P,axis=0)
    for i,(y,r) in enumerate(P):
        for j in range(seg+1):
            a=j/seg*2*np.pi;s=np.sin(a);c=np.cos(a);V.append(((r*s)*Kq,(1066-y)*Kq,r*c*Kq));h=np.hypot(*d[i])+1e-9;ny=d[i][1]/h;nr=d[i][0]/h;N.append((s*nr,ny,c*nr));U.append(u(mid+r*.97*np.sin(a*2 if 0 else a),y))
            if i and j<seg:e=(i-1)*(seg+1)+j;k=e+seg+1;F+=[(e,e+1,k),(e+1,k+1,k)]
    return out([np.array(V),np.array(N),np.array(U,float),np.array(F)])
cup=[(277,155),(292,155),(297,149),(320,149),(326,147),(350,145),(375,132),(395,112),(410,85),(420,52),(424,48),(436,40),(450,42),(458,54),(474,56),(482,50),(488,42),(505,36),(530,31),(540,33),(550,42),(566,44),(582,40),(590,32),(600,31),(700,32),(755,35),(764,42),(772,42),(778,36),(795,38),(806,52),(824,58),(842,52),(850,40),(862,33),(880,38),(890,48),(905,54),(925,70),(940,98),(960,120),(980,134),(996,140),(1000,147),(1034,147),(1036,20)]
L=[lath(cup)];bowl=lath([(277,154),(284,148),(296,120),(302,60),(303,2)]);L.append(inside(bowl) if bowl[1][5][1]<0 else bowl)
# four lion's feet
for k in range(4):
    V=[];U=[];F=[]
    for i in range(9):
        for j in range(13):
            a=i/8*np.pi;b=j/12*2*np.pi;V.append((np.sin(a)*np.sin(b)*36*Kq,(1040+28*-np.cos(a)*-1-28*0)*0+(1066-(1040-26*np.cos(a)))*Kq,(150+np.sin(a)*np.cos(b)*34)*Kq));U.append(u(387+np.sin(a)*np.sin(b)*36,1040-26*np.cos(a)))
            if i and j<12:e=(i-1)*13+j;F+=[(e,e+1,e+13),(e+1,e+14,e+13)]
    V=np.array(V);c=V.mean(0);N=V-c;N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None];L.append(move(out([V,N,np.array(U,float),np.array(F)]),Ry(k*np.pi/2),(0,0,0)))
pack('lamp7',L)
# ---- "and, behold, a throne was set in heaven" (4:2)
K_=1/79.;top=cloth(THRONE,(1348,318,1926,898),1.2);fr=cloth(THRONE,(284,384,444,690),2.);sd=cloth(THRONE,(918,384,1096,690),2.)
c=IM[THRONE];St=np.zeros((60,260,3),'u1') # one carved block of the lowest step, drawn out flat
for i in range(260):
    x=367+124*i/259;yb=783+49*np.sqrt(1-((x-364)/287)**2)
    for j in range(60):St[j,i]=c[int((yb-31+30*j/59)*SK),int(x*SK)][::-1]
p=place(Image.fromarray(St));T=[];n=96
for k,(R,y0,y1) in enumerate([(285,0,30),(256,30,60),(228,60,90),(201,90,120)]):
    rin=[256,228,201,0][k]
    for i in range(n):
        a,b=i/n*2*np.pi,(i+1)/n*2*np.pi;v=lambda a,r,y:(np.sin(a)*r*K_,y*K_,np.cos(a)*r*K_);tu=lambda a,r:top(1637+np.sin(a)*r,607+np.cos(a)*r);s=(i%6)/6
        T+=quad((v(a,R,y0),(p[0]+2+255*s,p[1]+57)),(v(b,R,y0),(p[0]+2+255*(s+1/6),p[1]+57)),(v(b,R,y1),(p[0]+2+255*(s+1/6),p[1]+2)),(v(a,R,y1),(p[0]+2+255*s,p[1]+2)))+quad((v(a,R,y1),tu(a,R)),(v(b,R,y1),tu(b,R)),(v(b,rin,y1),tu(b,rin)),(v(a,rin,y1),tu(a,rin)))
M=[flats(T)];B=120
put=lambda x,y,t:((x-363)*K_,(685-y+B)*K_,(t-985)*K_);puts=lambda x,y,t:(t*K_,(685-y+B)*K_,(x-985)*K_) # off the front view, off the side view
stone=lambda h,t:sd(928+12*t,470+abs(((h/160)%2)-1)*70)
back=[(297,600),(297,460),(300,440),(302,425),(308,404),(315,425),(318,440),(326,428),(340,412),(352,402),(363,387),(375,402),(388,412),(402,428),(409,440),(412,425),(419,404),(426,425),(428,440),(430,460),(430,600)]
M.append(slab(back,(363,520),put,fr,stone,922,952))
box=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
M+=[slab(box(287,440,600,685),(363,642),put,fr,lambda h,t:sd(925+120*t,610+min(h,60)),923,1047)]
ped=slab(box(926,1044,600,685),(985,642),puts,sd,stone,-78.6,78.6);M.append(ped) # its ends a little behind the carved front, its sides a little before: two faces in one place flicker
M.append(slab(box(315,412,570,601),(363,585),put,lambda x,y:fr(x,min(y,592)),lambda h,t:top(1595+80*t,560+min(h,70)),950,1040))
for a,b in((-76,-47),(47,76)):M.append(slab([(948,534),(1035,533),(1049,545),(1046,560),(1036,570),(1046,585),(1046,601),(948,601)],(990,568),puts,sd,lambda h,t:fr(292+24*t,540+min(h,50)),a,b))
M.append(slab(box(316,411,655,685),(363,670),put,fr,lambda h,t:top(1597+82*t,645+min(h,40)),1040,1090))
pack('throne',M)

# ---- "And I heard the number of them which were sealed: ... of all the tribes of the children of Israel" (7:4-8): twelve men, one of each tribe.
# The sheet shows them from before; the depth is a man's own, and the hair and robe are carried round behind.
KT=IM[TRIBES].shape[1]/2000;NAMES='juda reuben gad aser nepthalim manasses simeon levi issachar zabulon joseph benjamin'.split()
deep=I_([(0,.03),(.03,.058),(.1,.066),(.15,.055),(.19,.05),(.24,.066),(.33,.08),(.45,.078),(.55,.082),(.75,.088),(.88,.092),(.92,.05),(.95,.045),(.965,.075),(1,.08)]);fwd=I_([(0,0),(.13,.012),(.2,-.004),(.4,0),(.9,0),(.955,.004),(1,.03)])
for n_,name in enumerate(NAMES):
    x0=[208,524,841,1158,1475,1791][n_%6]-125;y0=[84,628][n_//6];c=IM[TRIBES][int(y0*KT):int((y0+436)*KT),int(x0*KT):int((x0+250)*KT)];g=c.astype(int);m=(g.min(2)<205)|((g.max(2)-g.min(2))>28);l,k=nd.label(m);m=nd.binary_fill_holes(l==np.argmax(nd.sum(m,l,range(1,k+1)))+1);ft_=np.arange(len(m))[:,None]>(436-54)*KT;m&=~(ft_&(g.min(2)>135)&(g.max(2)-g.min(2)<34));m=nd.binary_opening(m,np.ones((3,3)))
    e=nd.distance_transform_edt(~nd.binary_erosion(m,iterations=2),return_indices=True)[1];im=Image.fromarray(np.clip(c[e[0],e[1]][...,::-1]*1.06,0,255).astype('u1')).resize((250,436),Image.LANCZOS);p=place(im)
    M=cv2.resize(m.astype('f4'),(250,436),interpolation=cv2.INTER_AREA)>.5;ys=np.where(M.any(1))[0];t,b=ys[0],ys[-1];h=b-t;mid=125.;st=7.
    D=nd.distance_transform_edt(M);O=nd.distance_transform_edt(~M);Y,X=np.mgrid[0:436,0:250];q=(Y-t)/h;dp=deep(q)*h;R=np.where(q<.17,24,34);H=np.minimum(dp*np.sqrt(np.clip(1-(1-np.clip(D/R,0,1))**2,0,1)),D*1.9);H=np.where(M,H,-O);H=nd.gaussian_filter(H,1.6);cz=fwd(q)*h
    gy=np.arange(t-10,b+10,st);gx=np.arange(0,250,st*.8);gz=np.arange(-56,60,st);yy_,xx_=np.meshgrid(gy,gx,indexing='ij');a=nd.map_coordinates(H,[yy_,xx_],order=1,mode='nearest');z=nd.map_coordinates(cz,[yy_,xx_],order=1,mode='nearest');F=np.minimum(a[...,None]-np.abs(gz[None,None]-z[...,None]),8)
    v,fc,_,_=measure.marching_cubes(np.pad(F,1,constant_values=-8),0);v,fc=thinned(v-1,fc,2300);px=v[:,1]*st*.8;py=gy[0]+v[:,0]*st;pz=v[:,2]*st-56;V=np.stack([(px-mid)/h,(b-py)/h,pz/h],1)
    if np.einsum('ij,ij->i',V[fc[:,0]],np.cross(V[fc[:,1]],V[fc[:,2]])).sum()<0:fc=fc[:,::-1]
    N=np.zeros_like(V);fn=np.cross(V[fc[:,1]]-V[fc[:,0]],V[fc[:,2]]-V[fc[:,0]])
    for k in range(3):np.add.at(N,fc[:,k],fn)
    N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None];back=N[fc].mean(1)[:,2]<-.12;hd=np.where(M[t+int(.06*h)])[0];hw=(hd[-1]-hd[0])/2
    U1=np.stack([p[0]+np.clip(px,2,247),p[1]+np.clip(py,2,433)],1);qv=(py-t)/h;U2=U1.copy();k=qv<.165;U2[k,0]=p[0]+(hd[0]+hd[-1])/2+hw*(-.86+.2*np.minimum(np.abs(px[k]-mid)/hw,1));U2[k,1]=p[1]+t+h*(.045+np.clip(qv[k],0,.165)*.25) # behind the head, hair
    n0=len(V);F2=np.where(back[:,None],fc+n0,fc);pack(name,[[np.vstack([V,V]),np.vstack([N,N]),np.vstack([U1,U2]),F2]])
