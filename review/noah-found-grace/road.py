"""The road in the two lines of animals (17A, 17A2). Chris: the animals leave the picture at the right, and the road to the door comes back in from the right,
as if the bend were off screen. ground(clean drawing) -> the new ground and where it changed; relaid(drawing) puts it behind the animals."""
import numpy as np,cv2
def soft(p,shape,f): m=np.zeros(shape,'uint8'); cv2.fillPoly(m,[np.array(p,'int32')],255); return cv2.GaussianBlur(m,(0,0),f).astype('float32')/255
def curve(p,n=4):
    p=np.array(p,'float32')
    for _ in range(n): p=np.concatenate([p[:1],np.stack([p[:-1]*.75+p[1:]*.25,p[:-1]*.25+p[1:]*.75],1).reshape(-1,2),p[-1:]])
    return p
def ink(y,p,w=5,dark=95,a=.85,seed=1):
    r=np.random.default_rng(seed); q=curve(p); q[:,1]+=cv2.GaussianBlur(r.normal(0,6,(len(q),1)).astype('float32'),(0,0),4)[:,0]; m=np.zeros(y.shape,'uint8')
    for i in range(len(q)-1): cv2.line(m,tuple(int(v) for v in q[i]),tuple(int(v) for v in q[i+1]),255,max(2,int(w+1.5*np.sin(i*.21))),cv2.LINE_AA)
    m=cv2.GaussianBlur(m,(0,0),1.1).astype('float32')/255*a; return y*(1-m)+dark*m
LINK=[(1690,1112),(1830,1070),(1960,1038),(2070,1000),(2128,962),(2140,940),(2300,935),(2310,985),(2250,1066),(2120,1135),(1990,1192),(1905,1226),(1850,1210),(1770,1160)]
TOP=[(2140,888),(2230,922),(2330,950),(2440,962),(2590,966)]; LOW=[(2085,926),(2150,958),(2240,986),(2360,1003),(2470,1008),(2590,1006)]
def ground(P):
    y=P.astype('float32').copy(); s=y.shape; r=np.random.default_rng(3)
    m=np.zeros(s,'uint8'); cv2.fillPoly(m,[np.array(LINK,'int32')],255); m=cv2.dilate(m,np.ones((13,13)))
    k=8; sm=cv2.resize(y,(s[1]//k,s[0]//k),interpolation=cv2.INTER_AREA); mm=(cv2.resize(m,(s[1]//k,s[0]//k))>0); base=sm.copy(); base[mm]=202
    for _ in range(900): b=cv2.blur(base,(3,3)); base[mm]=b[mm]*.985+202*.015
    wash=cv2.GaussianBlur(r.normal(0,1,(s[0]//k,s[1]//k)).astype('float32'),(0,0),9,sigmaY=1.6); wash=wash/wash.std()*4.5
    g=cv2.resize(base+wash,(s[1],s[0]),interpolation=cv2.INTER_CUBIC); a=cv2.GaussianBlur(m,(0,0),5).astype('float32')/255; y=y*(1-a)+g*a
    for i,p in enumerate(([(1860,1128),(1930,1120),(2010,1126)],[(2030,1078),(2110,1066),(2170,1071)],[(1960,1176),(2030,1168),(2075,1172)],[(2190,1046),(2250,1040),(2290,1044)],[(1790,1102),(1850,1094),(1900,1099)])): y=ink(y,p,3,120,.6,i)
    for x,q in ((1985,1100),(2215,1092),(1880,1168)):
        for d in (-14,-4,7,17): y=ink(y,[(x+d*.4,q),(x+d*.8,q-16),(x+d*1.5,q-30+abs(d)*.6)],4,90,.8,x)
    road=np.concatenate([curve(TOP),curve(LOW)[::-1]]); a=soft(road,s,3); tone=234+cv2.resize(wash,(s[1],s[0]))*.6; y=y*(1-a)+tone*a
    y=ink(y,TOP,5,100,.8,21); y=ink(y,LOW,5,100,.8,22); y=ink(y,[(2170,930),(2300,966),(2420,980)],3,170,.6,23); y=ink(y,[(2330,988),(2450,994),(2540,992)],3,170,.6,24)
    # the near road's own far edge, carried on where the link used to join it
    y=ink(y,[(1690,1112),(1770,1160),(1840,1205),(1905,1226),(1990,1240)],5,120,.75,25)
    e=cv2.dilate((np.abs(y-P)>1.5).astype('uint8'),np.ones((9,9))); return y,cv2.GaussianBlur(e.astype('float32'),(0,0),3)
def relaid(f,P,N,E):
    f=f.astype('float32'); d=(cv2.absdiff(cv2.GaussianBlur(f,(0,0),2),cv2.GaussianBlur(P.astype('float32'),(0,0),2))>15).astype('uint8')
    d=cv2.morphologyEx(d,cv2.MORPH_CLOSE,np.ones((9,9))); c,l,st,_=cv2.connectedComponentsWithStats(d); d=np.isin(l,[i for i in range(1,c) if st[i][4]>9000]).astype('uint8')
    c,l,st,_=cv2.connectedComponentsWithStats(1-d); d[np.isin(l,[i for i in range(1,c) if st[i][4]<5200])]=1       # inside the outline, but not between the legs
    a=cv2.GaussianBlur(cv2.dilate(d,np.ones((5,5))).astype('float32'),(0,0),1.6); k=E*(1-a); return np.clip(f*(1-k)+N*k,0,255).astype('uint8')
