import sys,json,subprocess as sp
from stage import *
B=lambda *a:a
D={k:v['d'] for k,v in json.load(open('voice.json')).items()}
LEAD=.8
HILL=[(0,478),(155,457),(330,500),(480,512),(900,505),(1060,470),(1300,440),(1560,425),(1650,395),(1740,350),(1850,343),(2000,358)]
TN=[(175,650,60,70),(1815,650,70,90)]
def s02():
    n='02'; T0=LEAD
    st=Set(n,HILL,tents=TN); talk=lambda t,p=0:1+.42*abs(S(t,2.3,p))-.12
    P=[Person(n,'boy',front=('woman',),ph=1,breath=3,sway=2,joints=[J((330,420),None,78,34,(325,505),lambda t:3.5*S(t,.9)+2),J((290,575),None,45,32,(225,592),lambda t:9*S(t,1.1,1)),J((345,467),None,16,14,sy=lambda t:talk(t))],eyes=[(331,428,11,12),(367,428,10,11)],blinks=(1.4,4.6,7.2)),
     Person(n,'old',front=('woman','man'),ph=2,breath=3,joints=[J((670,430),None,66,28,(670,505),lambda t:4*S(t,1.2,.6)),J((800,425),(765,490),34,26,(712,525),lambda t:9*S(t,1.7)-3),J((687,468),None,18,14,sy=lambda t:talk(t,1.4))],eyes=[(668,428,9,9),(702,427,8,8)],blinks=(2.3,5.3)),
     Person(n,'woman',front=(),ph=3,breath=3,sway=2,joints=[J((530,440),None,92,36,(530,565),lambda t:3*S(t,.55)),J((690,592),(620,612),36,30,(585,600),lambda t:9*S(t,.8,2)),J((470,640),None,36,30,(400,640),lambda t:7*S(t,1.1))],eyes=[(522,431,13,13),(565,430,11,13)],blinks=(1.9,4.2,6.6)),
     Person(n,'man',ph=4,breath=3.5,sway=2,joints=[J((925,355),None,105,32,(930,480),lambda t:3.2*S(t,.45)+1),J((748,692),(795,640),46,26,(838,565),lambda t:5*S(t,.75,1)+1)],eyes=[(922,356,15,15),(968,352,11,14)],blinks=(1.1,3.1,5.8)),
     Person(n,'staff',breath=0,grow=4),
     Person(n,'moses',ph=.5,breath=2.5,sway=2.5,joints=[J((1440,290),None,125,60,(1445,430),lambda t:-1.5+3*S(t,.3)-5*ez(t,6.2,7.4)),J((1435,410),None,55,45,mv=lambda t:(3.5*S(t,.7),0))],eyes=[(1403,275,11,15),(1451,275,13,15)],blinks=(2.6,6.1,7.6,8.4))]
    def paint(t):
        C=st.frame(t)
        for p in P: p.put(C,t)
        return C
    a,b,c=T0+1.15,T0+4.0,T0+6.0; E=T0+D[n]+.9
    return paint,[(0,a,(1000,560,2000),(960,590,1840)),(a,b,(760,820,900),(690,850,760)),(b,c,(470,520,860),(520,500,760)),(c,E,(1430,420,1020),(1430,390,840))],E
def s04():
    n='04'; st=Set(n,HILL,tents=TN); sob=lambda t,p:2.2*S(t,2.6,p)*max(0,S(t,.35,p))
    P=[Person(n,'m1',front=('m2',),ph=0,breath=3,rate=.5,joints=[J((385,480),None,90,30,(370,590),lambda t:5*ez(t,.5,2)+1.5*S(t,.4)+.4*sob(t,0)),J((390,620),None,50,34,mv=lambda t:(0,sob(t,1)))],draw=drops([(372,502,3,26,.1),(429,505,-1,18,.6)])),
     Person(n,'w2',front=('w1',),ph=2,breath=3,rate=.5,joints=[J((970,535),None,88,32,(958,625),lambda t:5*ez(t,1,2.4)+1.5*S(t,.33,1)+.4*sob(t,2)),J((985,640),None,42,30,mv=lambda t:(0,sob(t,2)))],draw=drops([(972,538,-9,26,.4),(1014,541,-1,18,.85)])),
     Person(n,'w1',front=('m2',),ph=1,breath=3,rate=.5,joints=[J((785,490),None,88,30,(780,600),lambda t:-4*ez(t,1.6,3)+1.6*S(t,.36)),J((815,590),None,45,30,mv=lambda t:(0,-6*ez(t,3,4)+sob(t,.5)))],eyes=[(792,478,14,13),(832,476,9,11)],blinks=(1.2,3.5,6.),draw=drops([(783,491,-5,30,.25),(836,491,0,16,.7)])),
     Person(n,'m2',ph=3,breath=3.5,rate=.5,joints=[J((620,550),None,98,30,(605,665),lambda t:5*ez(t,.2,1.8)+1.8*S(t,.3,2)+.5*sob(t,3)),J((610,725),None,62,40,mv=lambda t:(0,sob(t,3)))],draw=drops([(602,567,-7,30,0.),(666,567,1,20,.5)])),
     Person(n,'moses',ph=.7,breath=3,sway=0,joints=[J((1430,320),None,135,60,(1445,480),lambda t:-5*ez(t,5.6,7.4)+2*S(t,.3)),J((1155,490),(1215,560),88,42,(1265,630),lambda t:14*ez(t,6.4,8.2)+4*S(t,.35)-3),J((1455,550),None,58,40,(1535,600),lambda t:-9*ez(t,6.4,8.2)+4*S(t,.35,1)),J((1410,363),None,22,16,sy=lambda t:1+.35*abs(S(t,1.7))*(t>LEAD+5.3)),J((1410,470),None,45,45,mv=lambda t:(3*S(t,.8),1.5*S(t,1.7)))])]
    L=Gold(1420,-60,900,(.98,1.0,1.02))
    def paint(t):
        C=st.frame(t)
        for p in P: p.put(C,t)
        g=ez(t,LEAD+7.3,LEAD+9.6); return L.on(C,t,g*.85) if g>0 else C
    a,b=LEAD+1.4,LEAD+5.4; E=LEAD+D[n]+1.1
    return paint,[(0,a,(1000,570,2000),(960,590,1860)),(a,b,(620,660,1060),(640,610,880)),(b,E,(1390,520,1080),(1400,430,1330))],E
def s05():
    n='05'; st=Set(n,HILL,tents=TN); up=LEAD+8.6
    phi=lambda t:-9.5*(1-ez(t,up-.5,up+1.0))+1.2*math.exp(-max(0,t-up-1.0)*2.2)*S(t-up-1,1.5)*(t>up+1.0); base=(1222,938)
    def look(t,k=0): return (2.5*S(t,.5,k) if t<LEAD+5.6 else 0)-7*ez(t,up-.3+.12*k,up+.8+.12*k)
    P=[Person(n,'p2',front=('p1','w1'),ph=1,breath=3,joints=[J((520,500),None,76,28,(520,585),lambda t:look(t,1))],eyes=[(524,490,9,9),(557,487,8,9)],blinks=(1.5,4.9,8.7)),
     Person(n,'p1',ph=2,breath=3,joints=[J((352,510),None,76,28,(350,595),lambda t:look(t,2)),J((275,775),None,36,30,(280,690),lambda t:5*S(t,.6))],eyes=[(359,507,8,11),(393,504,7,10)],blinks=(2.3,5.6,9.4)),
     Person(n,'w2',front=('w1',),ph=3,breath=3,sway=2,joints=[J((848,520),None,80,28,(848,608),lambda t:look(t,3)),J((945,725),None,34,28,(905,690),lambda t:7*S(t,.7))],eyes=[(846,514,11,11),(877,509,8,11)],blinks=(1.1,3.8,7.9)),
     Person(n,'w1',ph=0,breath=3,sway=2,joints=[J((685,520),None,80,28,(685,608),lambda t:look(t,0)),J((712,645),None,46,30,mv=lambda t:(0,3*S(t,1.2)))],eyes=[(686,515,11,11),(718,510,8,10)],blinks=(2.9,6.2,9.9))]
    def lean(t,X,Y):
        A=math.radians(phi(t)); c,q=math.cos(A),math.sin(A); w=ss((1440-X)/190)*ss((Y-385)/30)*ss((620-Y)/50); rx,ry=X-base[0],Y-base[1]; return w*(c*rx+q*ry-rx),w*(-q*rx+c*ry-ry)
    hm=cv2.imread('mk/05_hands.png',0); mo=cv2.imread('mk/05_moses.png',0); po=cv2.imread('mk/05p_pole.png',0)
    k=cv2.circle(np.zeros((9,9),'uint8'),(4,4),4,1,-1)
    # wood behind the gloves, so nothing opens up when they grip
    pa=cv2.imread('art/05.png')
    M=Person(n,'moses',ph=.7,breath=0,sway=0,mask=cv2.bitwise_and(mo,cv2.bitwise_not(cv2.dilate(hm,k)))|0,field=lean,joints=[J((1385,350),None,118,50,(1400,480),lambda t:4*(1-ez(t,up-.4,up+.9))-3*ez(t,up,up+1)+1.2*S(t,.3))],eyes=[(1346,327,8,9),(1387,330,10,10)],blinks=(8.2,10.6,11.8))
    rigid=[J((1200,500),None,3000,1,base,phi)]
    pole=Person('05p','pole',breath=0,grow=1,joints=rigid,mask=po); hands=Person(n,'hands',breath=0,joints=rigid,mask=hm)
    a,b=LEAD+5.75,LEAD+8.35; riser=Person('05p','pole',breath=0,grow=1,mask=po,move=lambda t:(0,430*(1-ez(t,LEAD+5.5,LEAD+7.9))+5*math.exp(-max(0,t-LEAD-7.9)*3)*S(t-LEAD-7.9,1.6)*(t>LEAD+7.9),0))
    def paint(t):
        C=st.frame(t)
        if a<=t<b: riser.put(C,t); return C
        for p in P: p.put(C,t)
        for p in (pole,M,hands): p.put(C,t)
        return C
    E=LEAD+D[n]+1.4
    return paint,[(0,a,(545,650,970),(560,610,800)),(a,b,(1165,215,700),(1165,225,640)),(b,E,(1000,530,1860),(1000,560,2000))],E
def lamp(C,t):
    f=1+.10*math.sin(t*23)+.08*math.sin(t*37+1); x,y=308,612; d=np.exp(-((XX-x)**2+(YY-y)**2)/(2*(70*f)**2)); C+=(d*42*f)[...,None]; return C
def glow(C,t,g):
    sat=np.exp(-(((XX-1440)/330)**2+((YY-470)/400)**2))*(g+.05*S(t,.4)); C*=(1+sat*.42)[...,None]; C+=sat[...,None]*np.array([6,30,44],'float32'); return C
CR=Person('07k','christ',color=True,breath=2,ph=1,joints=[J((1190,602),(1262,602),60,46,(1335,592),lambda t:5*S(t,.33)),J((1455,325),None,110,55,(1470,445),lambda t:1.8*S(t,.26))]) if any(a in('07','08') for a in sys.argv) else None
SK7=[(0,150),(560,260),(640,320),(950,330),(1000,60),(2000,0)]
def s07():
    n='07'; st=Set(n,SK7,drift=7,dust=.04,color=True); w0,w1=.2,LEAD+3.3
    def walk(t):
        u=np.clip((t-w0)/(w1-w0),0,1); x=-760*(1-u); on=1-ez(t,w1-.25,w1+.1); return x,-13*abs(S(t,1.15))*on,2.2*S(t,1.15)*on
    say=lambda t:LEAD+4.6<t<LEAD+6.1
    N=Person(n,'nic',color=True,ph=2,breath=2.5,move=walk,joints=[J((780,135),(812,255),122,42,(805,385),lambda t:7*ez(t,LEAD+4.4,LEAD+5.0)*(1-.55*ez(t,LEAD+5.7,LEAD+6.3))+2*S(t,.8)*(t>w1)),J((852,465),None,60,38,(935,505),lambda t:7*S(t,.7)*(t>LEAD+3.8)),J((818,301),None,20,16,sy=lambda t:1+.5*abs(S(t,2.4))*say(t)),J((640,690),None,48,36,(640,560),lambda t:6*S(t,1.15 if t<w1 else .3))],eyes=[(795,238,15,18),(845,238,12,18)],blinks=(1.8,LEAD+4.1,LEAD+5.6,LEAD+7.4))
    def paint(t):
        C=st.frame(t); C=lamp(C,t); C=glow(C,t,.2+.5*ez(t,LEAD+6,LEAD+7.6)); CR.put(C,t); N.put(C,t); return C
    a,b=LEAD+4.35,LEAD+6.05; E=LEAD+D[n]+1.2
    return paint,[(0,a,(960,480,1690),(1010,490,1560)),(a,b,(830,330,820),(835,315,720)),(b,E,(1330,480,1250),(1400,430,880))],E
def s08():
    n='08'; st=Set(n,SK7,drift=7,dust=.04,color=True)
    N=Person(n,'nic',color=True,ph=2,breath=2.5,joints=[J((780,135),(812,255),122,42,(805,385),lambda t:3.6*S(t,.42)+2*ez(t,.6,1.6)),J((850,390),None,34,24,mv=lambda t:(0,4*max(0,S(t,1.4))))],eyes=[(789,238,15,17),(846,238,12,17)],blinks=(.9,2.2,3.6))
    s5=Set('05',HILL); pole=Person('05p','pole',breath=0,grow=1); s9=Set('09',SK9,drift=8,dust=0,color=True); cr=Person('09','crosses',color=True,breath=0,grow=0)
    p0,p1=LEAD+3.35,LEAD+5.75; E=LEAD+D[n]+1.2
    def wide(t): C=st.frame(t); C=lamp(C,t); C=glow(C,t,.35+.35*ez(t,LEAD+2,LEAD+3)); CR.put(C,t); N.put(C,t); return C
    def vis(t): C=s5.frame(t); pole.put(C,t); return C
    def crs(t): C=s9.frame(t); C=spark9(C,t,.7); cr.put(C,t); return C
    def out(t,tc):
        def A(): return cam(wide(t),(0,LEAD+1.95,(850,330,860),(840,310,740)) if tc<LEAD+1.95 else (LEAD+1.95,p0+.5,(1190,470,1500),(1330,470,1200)),tc)
        def B_(): return cam(vis(t),(p0,p1,(1165,330,1100),(1165,330,980)),tc)
        def G(): return cam(crs(t),(p1,E,(1010,330,940),(1000,320,800)),tc)
        u,v=ez(tc,p0,p0+.55),ez(tc,p1,p1+.8)
        if v>0: return G() if v>=1 else B_()*(1-v)+G()*v
        if u>0: return B_() if u>=1 else A()*(1-u)+B_()*u
        return A()
    return out,None,E
SK9=[(0,505),(110,495),(480,525),(560,470),(720,390),(900,335),(1100,340),(1230,390),(1330,470),(1480,520),(1650,505),(2000,515)]
RS=np.random.default_rng(8); SP=[(RS.uniform(640,1360),RS.uniform(100,420),RS.uniform(18,46),RS.uniform(0,6.3),RS.uniform(1.6,3.4)) for _ in range(46)]
G9=np.exp(-(((XX-1000)/300)**2+((YY-270)/210)**2)).astype('float32'); T9=np.arctan2(XX-1000,300-YY)
def spark9(C,t,g):
    r=.5+.5*np.sin(T9*13+t*.45)*np.sin(T9*8-t*.3); f=np.exp(-np.hypot(XX-1000,YY-290)/330)*r*ss((560-YY)/260)
    a=(G9*(.35+.06*S(t,.45))+f*.40)*g; C=C*(1+a*.55)[...,None]+a[...,None]*np.array([22,96,132],'float32')
    for x,y,v,ph,rr in SP:
        yy=y-(v*t)%330+60; tw=(.5+.5*math.sin(t*5+ph))*g; xx=x+9*math.sin(t+ph)
        if 6<yy<400: X,Y=int(xx),int(yy); s=(slice(Y-6,Y+7),slice(X-6,X+7)); d=np.exp(-((YY[s]-yy)**2+(XX[s]-xx)**2)/(rr*rr)); C[s]+=d[...,None]*tw*np.array([70,170,225],'float32')
    return C
def s09():
    n='09'; st=Set(n,SK9,drift=11,dust=0,color=True); cr=Person(n,'crosses',color=True,breath=0,grow=0)
    def paint(t): C=st.frame(t); C=spark9(C,t,.35+.75*ez(t,.5,LEAD+5)); cr.put(C,t); return C
    E=LEAD+D[n]+1.6; return paint,[(0,E,(1000,620,1960),(1000,330,1020))],E
def s10():
    n='10'; HL=[(0,440),(210,405),(500,440),(960,480),(1130,470),(1450,455),(1760,408),(2000,440)]; st=Set(n,HL,part=9.,dust=0)
    L=Gold(1000,-20,560); k=lambda t,p:-3.5*ez(t,LEAD+3.6+.1*p,LEAD+4.8+.1*p)
    def hd(c,r,p,side): return J(c,None,r,26,(c[0],c[1]+r+22),lambda t:(2.6*S(t,.36,p))+side*k(t,p%3))
    Q=[('teen',('gran',),(1195,590),60,[J((1080,660),(1128,700),38,30,(1160,735),lambda t:12*S(t,.7))],[(1173,585,8,9),(1201,588,8,10)],-1),('girl',('gran','big'),(1410,625),58,[],[(1394,615,7,8),(1421,616,7,9)],-1),('oman',('big','hw'),(1740,610),60,[],[(1710,601,7,7),(1741,603,7,7)],-1),
     ('oldw',('old','man'),(400,600),62,[J((420,735),None,32,24,mv=lambda t:(0,3*S(t,.9)))],[(389,597,8,8),(419,594,7,8)],1),('old',(),(245,590),72,[J((255,712),None,48,30,mv=lambda t:(0,3*S(t,.6)))],[(240,570,8,9),(270,566,7,9)],1),('man',(),(580,590),70,[],[(576,587,9,10),(606,584,8,10)],1),('woman',(),(895,610),70,[J((915,725),None,38,28,(960,750),lambda t:6*S(t,.5))],[(877,608,11,11),(909,606,10,11)],1),
     ('child',(),(745,785),56,[],[(745,792,8,10),(776,784,7,9)],1),('gran',(),(1295,625),62,[J((1203,720),None,34,28,(1240,760),lambda t:10*S(t,.6,1)),J((1320,728),None,34,26,(1355,760),lambda t:7*S(t,.6))],[(1277,616,6,6),(1304,619,8,7)],-1),('big',(),(1595,580),72,[J((1560,712),None,44,30,(1510,745),lambda t:5*S(t,.45))],[(1565,571,7,8),(1595,574,7,9)],-1),('hw',(),(1845,635),68,[J((1820,745),None,40,28,mv=lambda t:(0,3*S(t,.7)))],[(1816,627,7,8),(1848,628,8,9)],-1)]
    P=[Person(n,a,front=f,ph=i*1.3,breath=3 if a not in('man','woman','child') else 1.2,joints=[hd(c,r,i,sd)]+js,eyes=e,blinks=[(.7+i*.63)%2.9,(.7+i*.63)%2.9+2.7+.1*i,6.6+.17*i]) for i,(a,f,c,r,js,e,sd) in enumerate(Q)]
    def paint(t):
        C=st.frame(t)
        for p in P: p.put(C,t)
        return L.on(C,t,.25+.8*ez(t,LEAD+3.2,LEAD+6.2))
    a=LEAD+3.25; E=LEAD+D[n]+1.5
    return paint,[(0,a,(560,720,960),(1420,720,960)),(a,E,(960,600,1500),(1000,540,2000))],E
def s11():
    n='11'; st=Set(n,None,leaves=5,dust=.05,smoke=[(1215,75,470,800),(1480,85,400,775)])
    bow=lambda t,p,A:-A*(.5+.5*S(t,.27,p))
    P=[Person(n,'w2',breath=2,joints=[J((590,610),(690,560),80,52,(520,745),lambda t:bow(t,0,8)),J((670,560),None,62,28,(620,630),lambda t:3*S(t,.27,1))]),
     Person(n,'w1',front=('m1',),breath=2,joints=[J((300,680),(400,625),80,52,(230,820),lambda t:bow(t,1.6,8)),J((390,630),None,66,28,(340,700),lambda t:3*S(t,.27,2.4))]),
     Person(n,'m2',breath=1.5,joints=[J((880,720),(1050,840),112,55,(790,850),lambda t:bow(t,.8,10))]),
     Person(n,'m1',breath=1.5,joints=[J((520,850),(760,980),135,60,(400,1000),lambda t:bow(t,2.4,10))]),Person(n,'pole',breath=0,grow=4)]
    r=np.random.default_rng(3); PF=[(q,r.uniform(0,1),r.uniform(-1,1)) for q in (0,0,0,0,1,1,1,1,1)]
    def paint(t):
        C=st.frame(t)
        for p in P: p.put(C,t)
        for q,ph,s in PF:
            u=(t/4.2+ph)%1; x0,y0=((1238,815),(1462,795))[q]; x=x0+s*20+26*math.sin(u*7+ph*9)-30*u; y=y0-430*u; R=16+62*u; o=.26*min(1,u*5)*(1-u)
            X0,X1,Y0,Y1=int(max(x-2.4*R,0)),int(min(x+2.4*R,W)),int(max(y-2.4*R,0)),int(min(y+2.4*R,H)); sl=(slice(Y0,Y1),slice(X0,X1)); d=(np.exp(-((XX[sl]-x)**2+((YY[sl]-y)*.8)**2)/(R*R))*o)[...,None]; C[sl]=C[sl]*(1-d)+205*d
        return C
    a=LEAD+2.55; E=LEAD+D[n]+1.2
    return paint,[(0,a,(1345,300,780),(1345,330,900)),(a,E,(700,760,1240),(1000,570,1960))],E
def s13():
    n='13'; HL=[(0,478),(155,457),(330,500),(640,520),(1000,490),(1200,475),(1420,430),(1560,400),(1700,380),(1850,343),(2000,358)]; st=Set(n,HL,part=9.,tents=[(175,650,60,70),(355,620,45,50)],dust=.05); L=Gold(1000,-20,640)
    e2=LEAD+D['13']+1.0; k=lambda t:ez(t,1.2,2.6)
    P=[Person(n,'man',ph=0,breath=2,sway=2,joints=[J((805,320),None,112,36,(805,450),lambda t:2.4*S(t,.33)-4*k(t))],eyes=[(808,314,15,15),(852,308,11,14)],blinks=(.6,3.4,6.8,9)),
     Person(n,'woman',ph=2,breath=2,sway=3,joints=[J((1320,360),None,102,42,(1320,480),lambda t:2.4*S(t,.3,1)+3*k(t)),J((1322,525),None,46,30,mv=lambda t:(0,3*S(t,.6))),J((1462,650),(1470,745),30,34,mv=lambda t:(9*S(t,.6),3*S(t,.6,1)))],eyes=[(1285,350,14,13),(1331,351,16,13)],blinks=(1.5,4.3,7.6)),
     Person(n,'boy',ph=1,breath=2,joints=[J((1050,585),None,86,28,(1050,695),lambda t:4*S(t,.55)-3*k(t))],eyes=[(1048,600,13,15),(1095,592,11,14)],blinks=(2.2,5.2,8.2))]
    def paint(t):
        C=st.frame(t)
        for p in P: p.put(C,t)
        return L.on(C,t,.3+.65*ez(t,.8,4.5)+.1*ez(t,e2,e2+3))
    E=e2+4.6; return paint,[(0,e2,(1080,600,1500),(1070,540,1900)),(e2,E,(1060,440,1120),(1040,430,1400))],E
def s12(late=0):   # after the blow, and again after the card
    st=Set('x',None,dust=0,art='art/12.png');  dd=st.dn
    hem=np.exp(-(((XX-1000)/90)**2+((YY-240)/110)**2)).astype('float32')
    def paint(t):
        t0=t; t=t+late; q=(5*np.sin(t*3.4+YY/40)+2)*hem; sh=9*math.exp(-t*5)*math.sin(t*46) if t<1 else 0
        C=cv2.remap(st.b,XX+q,YY+sh,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('float32'); o=int(t*70)%1300
        k=(np.clip(.95*math.exp(-t*.95)+.05,0,1)*np.clip(dd[:,1300-o:1300-o+W]*.7+.45,0,1)*np.exp(-(((XX-1000)/900)**2+((YY-640)/520)**2)))[...,None]; return C*(1-k)+190*k
    E=.6+D['12']+.9 if not late else LEAD+D['12b']+1.3
    return paint,[(0,E,(1000,560,1940),(1040,600,1500)) if not late else (0,E,(1040,640,1450),(1270,700,760))],E
def s12b(): return s12(9)
def frames(n):
    r=globals()['s'+n](); p,sh,E=r; last=None
    for i in range(int(round(E*24))):
        t=i/24; q=int(t*12)/12
        if sh is None: yield p(q,t); continue
        s=next((x for x in sh if t<x[1]),sh[-1])
        qs=max(q,s[0]) if s[0]>0 else q
        if last is None or last[0]!=qs: last=(qs,p(qs))
        yield cam(last[1],s,t)
def finish(f): return np.clip(f,0,255)
if __name__=='__main__':
    n=sys.argv[1]
    if len(sys.argv)>2 and sys.argv[2]=='test':
        r=globals()['s'+n](); p,sh,E=r; N=12; L=[]
        for i in range(N):
            t=(i+.5)*E/N; q=int(t*12)/12; f=p(q,t) if sh is None else cam(p(q),next((x for x in sh if t<x[1]),sh[-1]),t); f=np.clip(cv2.resize(f.astype('float32'),(640,360),interpolation=cv2.INTER_AREA),0,255).astype('uint8'); cv2.putText(f,f'{n} {t:.1f}',(6,20),0,.6,(0,0,255),2); L.append(f)
        cv2.imwrite(f'st/t_{n}.png',np.vstack([np.hstack(L[j:j+3]) for j in range(0,N,3)])); print(n,round(E,2))
    else:
        w=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',f'st/s{n}.mp4'],stdin=sp.PIPE)
        for f in frames(n): w.stdin.write(finish(f).astype('uint8').tobytes())
        w.stdin.close(); w.wait(); print(n,'done')
