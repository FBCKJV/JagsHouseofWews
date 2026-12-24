"""Cuts the seven portraits and the crown for the family tree (scenes 4 and 5) out of the author's Flow and Gemini art.
Every one gets the same oval frame."""
import pathlib,numpy as np,cv2
S=pathlib.Path(__file__).parent/'sheets'/'family'
load=lambda n:cv2.imread(str(S/n)).astype('float32')
OW,OH=114,140; IW,IH=99,123                       # half sizes of the oval frame, outside and inside
Y,X=np.mgrid[0:360,0:380].astype('float32'); CX,CY=170,190
ov=lambda a,b,s=1.5:np.clip((1-np.sqrt(((X-CX)/a)**2+((Y-CY)/b)**2))*min(a,b)/s+.5,0,1)[...,None]
tri=load('solomon-nathan-heli.jpg')
def trio(cx,cy): M=np.float32([[1,0,CX-cx],[0,1,CY-cy]]); return cv2.warpAffine(tri,M,(380,360),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
POS={'Solomon':(136.5,671.5),'Nathan':(378.5,671.5),'Heli':(621.5,671.5)}
ring=trio(*POS['Nathan'])
def done(img,extra=None):
    a=ov(OW,OH); 
    if extra is not None: a=np.maximum(a,extra)
    return np.dstack([img.clip(0,255),a*255]).astype('uint8')
def framed(inner,fig=None,pop=None):
    i=ov(IW,IH); out=inner*i+ring*(1-i)
    if fig is not None: out=out*(1-pop)+fig*pop
    return done(out,pop)
def move(src,cx,cy,h,flags=cv2.INTER_AREA):
    k=IH/h; M=np.float32([[k,0,CX-cx*k],[0,k,CY-cy*k]]); return cv2.warpAffine(src,M,(380,360),flags=cv2.INTER_LINEAR if k>.6 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
def poly(shape,pts,soft=2.2):
    m=np.zeros(shape[:2],'uint8'); cv2.fillPoly(m,[np.int32(pts)],255,cv2.LINE_AA); return cv2.GaussianBlur(m.astype('float32')/255,(0,0),soft)
wall=(205-55*np.sqrt(((X-CX)/IW)**2+((Y-CY)/IH)**2).clip(0,1.3)[...,None]*np.array([1.03,1,.98],'float32')).astype('float32')
def person(name,pts,cx,cy,h,popmask):
    s=load(name); m=poly(s.shape,pts); f=move(s,cx,cy,h); a=move(np.dstack([m]*3),cx,cy,h)[...,:1]
    inner=wall*(1-a)+f*a; pop=a*popmask if popmask is not None else None
    return framed(inner,f,pop) if pop is not None else framed(inner)
DAVID=[(158,95),(172,90),(188,108),(208,128),(203,112),(200,84),(214,82),(216,62),(232,58),(243,72),(262,98),(272,66),(284,78),(294,48),(306,40),(318,48),(334,84),(350,78),(352,56),(364,48),(376,58),(370,82),(378,130),(378,152),(384,178),(390,220),(410,250),(432,246),(462,262),(470,276),(462,292),(545,300),(552,280),(582,266),(612,272),(628,298),(620,325),(592,336),(588,372),(606,390),(609,436),(596,452),(594,470),(572,470),(552,505),(520,534),(480,546),(430,543),(385,530),(384,600),(300,600),(150,520),(163,440),(198,342),(178,312),(168,280),(186,262),(200,235),(206,196),(182,140)]
MARY=[(300,140),(345,92),(410,62),(480,54),(545,68),(612,88),(645,120),(656,165),(662,215),(655,255),(638,300),(622,350),(612,378),(636,398),(622,424),(596,430),(576,456),(584,520),(582,662),(556,686),(538,640),(552,740),(570,880),(150,880),(148,765),(130,764),(66,722),(40,655),(100,520),(175,390),(232,290),(262,205)]
CROWN=[(52,275),(76,262),(74,215),(98,205),(120,232),(178,325),(228,352),(258,290),(262,196),(250,160),(268,136),(296,134),(318,160),(306,188),(382,286),(452,312),(500,262),(524,150),(516,122),(530,100),(548,96),(568,118),(566,150),(616,276),(664,298),(706,240),(726,168),(724,128),(742,114),(762,134),(752,166),(752,330),(766,400),(764,460),(772,492),(752,530),(700,566),(600,600),(470,628),(330,640),(230,632),(180,614),(160,560),(146,486),(132,440),(78,310)]
def portraits():
    P={n:framed(trio(*c)) for n,c in POS.items()}
    top=np.clip((132-Y)/6,0,1)[...,None]; side=np.clip((X-216)/6,0,1)[...,None]
    P['David']=person('david-src.png',DAVID,318,338,240,np.maximum(top,side))
    P['Mary']=person('mary-src.png',MARY,372,440,402,None)
    t=load('tree-clip-frame.png'); g=np.hypot(np.arange(1280)[None]-449,np.arange(720)[:,None]-421).astype('float32'); q=move(np.dstack([np.clip((72-g)/6,0,1)]*3),449,407,86); P['Jeconiah']=framed(move(t,449,407,86)*q+wall*.97*(1-q)); P['Joseph']=framed(move(t,374,143,77))
    c=load('crown-src.png'); P['crown']=np.dstack([c,poly(c.shape,CROWN,1.6)*255]).clip(0,255).astype('uint8')
    return P
if __name__=='__main__':
    P=portraits(); bg=np.full((720,1560,3),60,'float32'); xs=0
    for i,(n,im) in enumerate(P.items()):
        im=im if n!='crown' else cv2.resize(im,(380,336)); a=im[...,3:]/255.; y,x=360*(i//4),390*(i%4); bg[y:y+im.shape[0],x:x+380]=bg[y:y+im.shape[0],x:x+380]*(1-a)+im[...,:3]*a
    cv2.imwrite('family-check.png',bg)
