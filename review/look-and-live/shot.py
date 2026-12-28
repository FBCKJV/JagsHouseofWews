import sys; from scenes import *
n=sys.argv[1]; r=globals()['s'+n](); p,sh,E=r; L=[]
for t in map(float,sys.argv[2:]):
    q=int(t*12)/12; f=p(q,t) if sh is None else cam(p(q),next((x for x in sh if t<x[1]),sh[-1]),t); L.append(np.clip(cv2.resize(f.astype('float32'),(960,540),interpolation=cv2.INTER_AREA),0,255).astype('uint8'))
cv2.imwrite(f'st/z_{n}.png',np.vstack([np.hstack(L[i:i+2]) for i in range(0,len(L),2)]))
