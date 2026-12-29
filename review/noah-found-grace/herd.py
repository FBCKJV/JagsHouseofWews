"""Chris: the first line of animals comes round again on the far road, turned about and small, going up to the ramp while the second line passes in front.
The empty road is rebuilt from the drawings where it shows (the animals are darker than the ground), and whatever stands in front of it is the animal."""
import numpy as np,cv2
PAIRS={'elephants':(1230,930,2240,1400),'camels':(850,930,1330,1300)}     # rough boxes in the first drawing; they move right with the walk
STEP={'elephants':8.8,'camels':6.}
def bare(a,b): return np.percentile(np.concatenate([a[::3,900:1420,800:2560],b[::3,900:1420,800:2560]]),88,axis=0).astype('float32')   # x from 800, y from 900
def main(m): c,l,s,_=cv2.connectedComponentsWithStats(m); return (l==1+int(np.argmax(s[1:,4]))).astype('uint8')
def cut(y,B,box,only):
    x0,y0,x1,y1=box; p=y[y0:y1,x0:x1]; g=B[y0-900:y1-900,x0-800:x1-800]; O=np.ones
    d=(cv2.GaussianBlur(g,(0,0),2)-cv2.GaussianBlur(p.astype('float32'),(0,0),1.3)>13).astype('uint8'); d=cv2.morphologyEx(d,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(27,27)))
    if only=='camels':                                # their coats are as pale as the far grass: trust the ground only above and below that strip
        d[1032-y0:1085-y0]=0; d[:,:36]=0
    ink=(cv2.GaussianBlur(p,(0,0),1.)<128).astype('uint8'); ink=cv2.morphologyEx(ink,cv2.MORPH_CLOSE,O((9,9)))
    f=cv2.copyMakeBorder(ink,1,1,1,1,cv2.BORDER_CONSTANT,value=0); c,l=cv2.connectedComponents(1-f,connectivity=4); m=(l!=l[0,0]).astype('uint8')[1:-1,1:-1]     # what a flood of paint can't reach
    m=main(cv2.morphologyEx(m|d,cv2.MORPH_CLOSE,O((9,9))))
    c,l,s,_=cv2.connectedComponentsWithStats(1-m,connectivity=4)
    for i in range(1,c):
        w=l==i
        if s[i][4]<2600 or (p[w].mean()<205 and not(w[0].any() or w[-1].any() or w[:,0].any() or w[:,-1].any())): m[w]=1        # grey inside is hide; white inside is road between the legs
    gap=cv2.morphologyEx(((p>222)&(m>0)).astype('uint8'),cv2.MORPH_OPEN,O((15,15))); c,l,s,_=cv2.connectedComponentsWithStats(gap)
    for i in range(1,c):
        if s[i][4]>1500 and s[i][1]+s[i][3]>(y1-y0)*.5: m[cv2.dilate((l==i).astype('uint8'),O((7,7)))>0]=0
    return p,main(cv2.morphologyEx(m,cv2.MORPH_OPEN,O((4,4))))

class Far:
    """the elephants, and the camels behind them, on the road back to the ramp: drawing k of the second line's walk"""
    # where their feet are on the far road: (x,y) at the first drawing and at the last; size against the near road
    WAY={'camels':((2700,992),(2520,972),.44),'elephants':((2395,968),(2215,930),.44)}
    def __init__(s,a,b): s.a=a; s.B=bare(a,b)
    def on(s,N,E,k,n):
        N=N.copy(); E=E.copy()
        for name,((xa,ya),(xb,yb),z) in s.WAY.items():
            q=PAIRS[name]; d=min(k,28) if name=='elephants' else k; dx=int(d*STEP[name]); p,m=cut(s.a[d],s.B,(q[0]+dx,q[1],q[2]+dx,q[3]),name); m=m[:,::-1]; p=p[:,::-1].astype('float32')
            ys,xs=np.nonzero(m); f=k/(n-1); cx=xa+(xb-xa)*f; cy=ya+(yb-ya)*f; ox=cx-z*(xs.min()+xs.max())/2; oy=cy-z*np.percentile(ys,99)
            M=np.float32([[z,0,ox],[0,z,oy]]); sz=(N.shape[1],N.shape[0]); mm=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))).astype('float32'),(0,0),1.6)
            pp=cv2.GaussianBlur(np.where(m>0,p,cv2.blur(p,(9,9))),(0,0),.8); A=cv2.warpAffine(mm,M,sz); Q=cv2.warpAffine(pp,M,sz,borderMode=cv2.BORDER_REPLICATE)
            Q=Q*.93+17; N=N*(1-A)+Q*A; E=np.maximum(E,(cv2.GaussianBlur(A,(0,0),2)>.02).astype('float32'))                        # a touch paler, being farther off
        return N,E
