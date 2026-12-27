# Babylon's tower and merchant's house, and the merchant ship, from the author's own sheets (the solids are made as in buildings.py):
#   python babylon.py <tower> <merchant's house> <ship> <palace>   -> babylon.json, babylon.jpg. Marks are measured on a sheet 2000 across.
import os
exec(open(os.path.dirname(os.path.abspath(__file__))+'/buildings.py').read().split('# ---- the temple at Jerusalem')[0].replace('=range(7)','=range(7)'))
from scipy import ndimage as _nd
def _clean(a): # the white of the sheet, and its edge, take the colour of the nearest stone or wood, so no white line shows at a corner
    q=a.astype(float);m=_nd.binary_dilation(_nd.binary_opening((q.min(2)>205)&(q.max(2)-q.min(2)<16),iterations=2),iterations=5);i=_nd.distance_transform_edt(m,return_distances=False,return_indices=True);return a[i[0],i[1]]
IM[:]=[_clean(i) for i in IM]
KS=[i.shape[1]/2000 for i in IM];TOWER,HOUSE,SHIP,PALACE=range(4)
def crest(o,W,D,y0,y1,y2,cs,lo,hi,cl,ch,th): # stepped battlements on all four sides
    for z0,z1 in((D-th,D),(-D,-D+th)):
        for c in cs:o.box(c-lo,c+lo,y1,y2,z0,z1);o.box(c-hi,c+hi,y0,y1,z0,z1)
        for m in(1,-1):a=sorted((m*W,m*(W-cl)));o.box(a[0],a[1],y1,y2,z0,z1);a=sorted((m*W,m*(W-ch)));o.box(a[0],a[1],y0,y1,z0,z1)
    for x0,x1 in((W-th,W),(-W,-W+th)):
        for c in cs:c*=D/W;o.box(x0,x1,y1,y2,c-lo,c+lo);o.box(x0,x1,y0,y1,c-hi,c+hi)
# ---- the tower
f=view(TOWER,(284,160,521,1070),.62);s=view(TOWER,(882,160,1160,1070),.62);b=view(TOWER,(1479,160,1716,1070),.5);o=Solid(1067,1/903.,f,s,b,spread(f,(300,896,350,990)),402.5,1000,1597)
o.box(-109,109,207,1018,-109,109);o.box(-116,116,1018,1067,-116,116);o.box(-113,113,224,238,-113,113);crest(o,109,109,164,184,207,(-50,0,50),18,8,28,16,14)
for i in range(3):o.box(-62+i*8,62-i*8,1059-i*8,1067-i*8,116,154-i*13)
o.done('btower')
# ---- the merchant's house, its porch and balcony on the front
f=view(HOUSE,(134,228,604,1002),.9);s0=view(HOUSE,(730,228,1260,1002),.8);s=lambda x,y:s0(2095-x,y);b=view(HOUSE,(1400,228,1866,1002),.6);o=Solid(1000,1/768.,f,s,b,spread(f,(180,429,266,450)),368.5,1047.5,1631)
o.box(-222,222,270,1000,-204,204);o.box(-230,230,272,308,-212,212);crest(o,222,204,232,248,272,[-155+51.7*i for i in range(7)],20,10,28,17,16)
o.box(-107,107,786,822,204,308,skip='u');o.box(-107,107,628,650,204,308,skip='u')
for y0,y1 in((586,628),(747,786)):o.box(-104,104,y0,y1,298,306);o.box(-104,-96,y0,y1,204,300);o.box(96,104,y0,y1,204,300)
o.box(-88,88,650,664,300,305)
for m in(1,-1):
    pc=lambda q,y:f(282+q*13,y);o.column(m*88,290,[(822,20),(850,14),(860,12),(935,13),(985,14),(988,18),(1000,18)],pc,8);o.column(m*92,292,[(650,13),(668,9),(786,9)],lambda q,y:f(272+q*6,y+30 if y<700 else y),8)
o.done('bhouse')
# ---- the great palace: five tiers, the stair and porch on the front, the golden shrine on the top
f=view(PALACE,(75,245,605,965),1.);s=view(PALACE,(684,245,1352,956),.8);b=view(PALACE,(1402,245,1926,956),.6);o=Solid(952,1/704.,f,s,b,spread(f,(100,855,240,912)),339.5,937,1664)
for W,D,y0,y1 in((260,248,822,952),(216,206,703,822),(177,168,595,703),(140,132,492,595),(103,99,412,492)):
    o.box(-W,W,y0,y1,-D,D);n=round(2*W/18.5);m=round(2*D/18.5)
    for i in range(n):x=-W+(i+.5)*2*W/n;[o.box(x-6,x+6,y0-17,y0,z0,z1) for z0,z1 in((D-6,D),(-D,-D+6)) if W<260 or z0<0 or abs(x)>84]
    for i in range(1,m-1):z=-D+(i+.5)*2*D/m;[o.box(x0,x1,y0-17,y0,z-6,z+6) for x0,x1 in((W-6,W),(-W,-W+6))]
brick=lambda x,y:f(110+(x-79.5)%130,y-95);o.box(-260,260,952,1052,-248,248,f=lambda x,y:f(x,y-95) if abs(x-339.5)>95 else f(110+(x-240)/2,y-95),b=lambda x,y:b(x,y-95),sd=lambda x,y:s(x,y-95))
o.box(-81,81,687,822,206,233)
for i in range(9):o.box(-81+i*18,-69+i*18,671,687,227,233)
for i in range(16):o.box(-68,68,826+i*8,(834+i*8) if i<15 else 960,240,256+i*9,t=lambda x,z,y=826+i*8:f(339.5+x,y+3))
for m in(1,-1):
    a=sorted((m*67,m*80));o.prism([(1183,803),(1326,900),(1326,952),(1183,952)],a[0],a[1],'z',s,lambda p,q,nx,ny:s(p[0],min(max(p[1]+6,(p[0]-1183)*.68+812),940)));a=sorted((m*66,m*92));o.box(a[0],a[1],900,960,386,412)
gold=lambda x,z:f(339.5+x*.8,300)
o.box(-66,66,281,322,-66,66,t=gold);o.box(-27,27,322,412,-27,27);o.column(0,0,[(249,.5),(255,5),(262,4),(265,9),(282,60)],lambda q,y:f(339.5+(q-.5)*30,max(y,254)),8)
for x in(-57,-26,26,57):
    for z in(-57,-26,26,57):
        if max(abs(x),abs(z))>50:o.column(x,z,[(322,9),(345,8),(350,5),(400,5),(412,7)],lambda q,y:f(290+q*20,299+(y-322)*.06),6)
o.done('bpalace')
# ---- the ship: her hull drawn out rib by rib between the outline of her side and the breadth of her deck
f=view(SHIP,(96,300,540,882),.8);s=view(SHIP,(608,298,1258,882),.95);t=view(SHIP,(1325,436,1925,882),.8);C=955.;o=Solid(822,1.9/640,f,s,f,t,317.5,C)
rim=I_([(618,662),(660,690),(700,706),(780,742),(950,750),(1100,727),(1180,702),(1246,660)]);keel=I_([(618,682),(632,730),(660,790),(700,836),(760,868),(850,877),(1050,877),(1130,862),(1190,812),(1225,755),(1246,690)]);half=I_([(618,5),(660,45),(712,82),(780,112),(870,126),(960,127),(1060,112),(1140,80),(1200,42),(1246,5)])
X=np.linspace(618,1246,25);Q=np.linspace(0,1,8);P=lambda x,q,m:(m*half(x)*(1-(1-q)**2.3)**.5,keel(x)+(rim(x)-keel(x))*q**1.35,x-C)
for a,b_ in zip(X,X[1:]):
    for m in(1,-1):
        for p,q in zip(Q,Q[1:]):
            c=[(o.v(*P(x,k,m)),s(x,P(x,k,m)[1])) for x,k in((a,p),(b_,p),(b_,q),(a,q))];o.T+=quad(*(c if m<0 else c[::-1]))
        dk=lambda x:min(rim(x)+26,keel(x)-6);c=[(o.v(m*half(x)*k,y,x-C),s(x,min(rim(x)+14,860))) for x,k,y in((a,.97,rim(a)),(b_,.97,rim(b_)),(b_,.93,dk(b_)),(a,.93,dk(a)))];o.T+=quad(*(c[::-1] if m<0 else c))
        c=[(o.v(m*half(x)*k,rim(x)-(0 if k==1 else 1),x-C),s(x,rim(x)+5)) for x,k in((a,1.03),(b_,1.03),(b_,.95),(a,.95))];o.T+=quad(*(c[::-1] if m<0 else c))
    top=lambda x,m:(o.v(m*half(x)*.94,dk(x),x-C),t(1327+(x-613)/639*595,659+m*half(x)*.82));o.T+=quad(top(a,-1),top(b_,-1),top(b_,1),top(a,1))
n=0
for P_,w in(([(622,690),(613,662),(620,628),(640,605),(664,600),(668,612),(650,622),(640,642),(642,690)],8),([(1222,735),(1240,672),(1233,641),(1250,638),(1253,668),(1238,740)],7)):o.prism(P_,-w,w,'z',s,lambda p,q,nx,ny:s(1238,680+q*20))
for m in(1,-1):a=sorted((m*98,m*105));o.prism([(728,672),(740,676),(692,785),(688,800),(657,868),(638,866),(640,848),(670,792)],a[0],a[1],'z',s,lambda p,q,nx,ny:s(660,845))
wood=lambda q,y:s(955+q*4,460+(y%150));o.column(0,0,[(304,5),(330,6),(748,8)],wood,7);o.box(-217,217,383,391,8,16,f=lambda x,y:f(200,y),b=lambda x,y:f(200,y),sd=lambda x,y:f(200,y),t=lambda x,z:f(200,387))
g=lambda c,x0,x1,y0,y1:[o.box(l-w,l+w,y0,y1+6,x0-C,x1-C,f=lambda x,y:s(x0+4+(x-317.5-l+w)/(2*w)*(x1-x0-8),min(y,y1)),b=lambda x,y:s(x0+4+(x-317.5-l+w)%(x1-x0-8),min(y,y1)),t=lambda x,z:s(x0+6+(x-l+w)/(2*w)*(x1-x0-12),y0+8)) for l,w in c]
g(((-62,24),(62,24)),806,856,714,744);g(((-62,24),(62,24)),876,925,716,746);g(((-72,20),(72,20)),1084,1126,720,738)
for l in(-78,-52,52,78):
    for x in(1000,1027):o.column(l,x-C,[(711,5),(716,5),(720,4),(727,11),(745,8),(758,6)],lambda q,y:s(1000+q*8,min(y,740)),7)
# the sail, filled, to be seen from both sides
G=[[None]*9 for _ in range(9)]
for i in range(9):
    for j in range(9):
        r=i/8;h=j/4-1;w=192-26*r;y=395+(238+20*h*h)*r;z=12+(66*np.sin(np.pi*r**.85*.86)+6*r)*(1-.35*h*h);G[i][j]=((h*w,y,z),f(317.5+h*(w-3),min(y,650) if r<1 else y-5))
sm=[]
for k in(1,-1):
    T=[]
    for i in range(8):
        for j in range(8):c=[(o.v(p[0],p[1],p[2]+k*.6),u) for p,u in(G[i+1][j],G[i+1][j+1],G[i][j+1],G[i][j])];T+=quad(*(c if k>0 else c[::-1]))
    sm.append(flats(T))
line=lambda a,b_:rod([o.v(*a),o.v(*b_)],np.full(2,1.6*o.u),lambda t_,s_:s(680,790),3)
pack('ship',[flats(o.T),*sm,line((0,330,0),(0,690,705-C-30)),line((0,330,0),(0,690,1226-C)),*[line((m*h,330 if h==0 else 387,8),e) for m in(1,-1) for h,e in((0,(m*205,384,12)),(212,(m*70,700,700-C)))],*[line((0,345,0),(m*118,745,x-C)) for m in(1,-1) for x in(870,900)]])
finish('babylon',84)
