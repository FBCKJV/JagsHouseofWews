"""Scene 13A: Gemini's hammer always swung behind the peg and burst on the beam (three tries). The blow is redrawn here from its own drawings:
python hammer.py 13a.npy out-dir   (13a.npy: every drawing of gif/13a.gif from gifclip.drawings)"""
import numpy as np,cv2,sys
def poly(p,shape,f=3,shrink=0):
    m=np.zeros(shape,'uint8'); cv2.fillPoly(m,[np.array(p,'int32')],255); m=cv2.erode(m,None,iterations=shrink) if shrink else m; return cv2.GaussianBlur(m,(0,0),f/2).astype('float32')/255
def put(b,src,m): return b*(1-m)+src*m
HEAD=[(1312,167),(1330,143),(1360,106),(1400,110),(1428,126),(1454,152),(1450,168),(1477,215),(1470,235),(1440,268),(1412,268),(1391,256),(1386,232),(1352,222),(1336,194)]
def smooth(p,n=3):
    for _ in range(n): p=np.concatenate([p[:1],np.stack([p[:-1]*.75+p[1:]*.25,p[:-1]*.25+p[1:]*.75],1).reshape(-1,2),p[-1:]])
    return p
def head(a,cx,cy,turn,sc=1.):
    """the hammer's head alone, cut from drawing 6, turned and set down at cx,cy"""
    M=cv2.getRotationMatrix2D((1394,188),-turn,sc); M[:,2]+=(cx-1394,cy-188); sh=(a.shape[2],a.shape[1])
    return cv2.warpAffine(a[6].astype('float32'),M,sh,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),cv2.warpAffine(poly(HEAD,a.shape[1:],2.5,4),M,sh)
def blow(a,down=0,lines=0):
    s=a.shape[1:]; b=a[8].astype('float32'); six=a[6].astype('float32')
    b=put(b,six,poly([(1040,655),(1366,655),(1366,720),(1350,760),(1362,806),(1500,806),(1500,930),(1040,905)],s,4))
    b=put(b,six,poly([(1000,905),(1500,925),(1640,985),(1640,1090),(1000,1040)],s,36))                     # the beam, melted into its own grain
    b=put(b,six,poly([(1352,880),(1450,880),(1450,1000),(1352,1000)],s,8))
    arm=np.array([(1452,552),(1400,566),(1352,592),(1322,620),(1318,640),(1334,656),(1380,672),(1450,672)],'float32')
    arm=smooth(arm); b=put(b,np.full(s,214.,'float32'),poly(arm,s,3)); b=put(b,np.full(s,150.,'float32'),poly([(1345,632),(1450,600),(1450,672),(1380,672),(1338,655)],s,16)*poly(arm,s,3))
    cv2.polylines(b,[arm.astype('int32')],False,30.,7,cv2.LINE_AA)            # his sleeve, elbow out, behind the hammer
    h,m=head(a,1402,612+down,42); b=put(b,h,m)
    if lines:   # short ink strokes of the blow, as the old cartoons drew them
        for t,r0,r1 in ((-158,100,150),(-176,104,140),(166,104,150)):
            t=np.radians(t); c=np.array([1402,676]); u=np.array([np.cos(t),np.sin(t)]); p,q=c+u*r0*lines,c+u*r1*lines
            cv2.line(b,tuple(int(v) for v in p),tuple(int(v) for v in q),28.,7,cv2.LINE_AA)
    return np.clip(b,0,255).astype('uint8')
# one blow, by drawing: up and set, down, the hit held, back up; W wide, C closer on Noah
SET=[0,2,4,5,6]; HIT=[7,'a','b','c',7,17]
PLAN=[('W',SET+HIT+[18,19,20,21,22,23]),('W',[24,26]+[5,6]+HIT+[18,20]),('C',[22,24,26,28,4,6]+HIT+[18,19,20,21,22,23]),('C',[24,25,26,4,5,6]+HIT+[18,20,22,24,26,28])]
if __name__=='__main__':
    from gifclip import film
    a=np.load(sys.argv[1],mmap_mode='r'); H={'a':blow(a,0,1),'b':blow(a,5,1.18),'c':blow(a,0)}; w=film(sys.argv[2]); t=0; done=0
    for shot,ks in PLAN:
        for k in ks:
            y=H[k] if k in H else a[k]
            y=y[95:95+810,740:2180] if shot=='C' else y
            y=cv2.resize(y,(1280,720),interpolation=cv2.INTER_AREA if shot=='W' else cv2.INTER_CUBIC); t+=.1
            while done<round(t*24): w.stdin.write(y.tobytes()); done+=1
    w.stdin.close(); w.wait(); print(sys.argv[2],round(t,1),'s')
