"""Files the author's pictures under scene names, 2000 wide, and makes the touch-ups done here: python file_art.py <uploads folder>"""
import sys,pathlib
from PIL import Image
U=pathlib.Path(sys.argv[1]); O=pathlib.Path(__file__).parent/'sheets'/'art'
M={
'c77f3a10':'noah-old','1893203c':'wife','33c22696':'sons','58cd9d2f':'wives','af8363ea':'ark-open','2297486c':'ark-shut','c70dc580':'inside',
'4f517a09':'01','ed611078':'33','e2469fb0':'24-hilltops','a97c0fda':'02','a9127562':'03','52d3f2f7':'04','6562e9f2':'05a','1c5f550f':'05b','22304b55':'06','f65a830b':'07',
'09f20349':'08','abf93737':'10','bab3916f':'13c','28bff798':'13d','2482f59a':'16','e12dc98d':'20','fc7a5904':'24','6e89b4a2':'28','6a3191e5':'29',
'a0521a5e':'30','1f1f4a2a':'31','51837308':'09','4521c683':'11','d2891336':'13a','fb4b97a9':'13b','3f1a7ff7':'14','5c679aed':'15','0fd4d694':'17a',
'ee7ff770':'15-laughing','af641185':'17a-second','63439b55':'17b','f75c8eb3':'18','ee05b8b5':'19','e880ab97':'17c','5d13c5ea':'23','6ab47fb9':'25','0f841c10':'26',
'3f2a0e72':'27','241ec22d':'32','ec4eced8':'20-flood'}
def lace(i,box,p,q):   # the crossed laces on the big man's shirt look like a star: smooth them away
    import cv2,numpy as np
    a=np.array(i)[:,:,::-1].copy(); x0,y0,x1,y1=box; g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); m=np.zeros_like(g)
    m[y0:y1,x0:x1]=(g[y0:y1,x0:x1]<np.median(g[y0:y1,x0:x1])-14)*255; m=cv2.dilate(m,np.ones((7,7),'uint8'))
    a=cv2.inpaint(a,m,5,cv2.INPAINT_TELEA); u=np.linspace(0,1,30)[:,None]; c=np.array([(p[0]+q[0])/2,(p[1]+q[1])/2+13])   # and join the collar line
    cv2.polylines(a,[np.round(((1-u)**2*np.array(p)+2*u*(1-u)*c+u*u*np.array(q))*16).astype('int32')],False,(28,28,28),3,cv2.LINE_AA,4)
    return Image.fromarray(a[:,:,::-1])
def christ(i):     # scene 30: one flat black shape, with hair to the shoulders instead of a bare head
    import cv2,numpy as np
    a=np.array(i)[:,:,::-1].copy(); g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); m=np.zeros_like(g); b=(slice(340,775),slice(865,1135)); m[b]=(g[b]<112)*255
    n,l,s,_=cv2.connectedComponentsWithStats(m); m=((l==1+np.argmax(s[1:,4]))*255).astype('uint8')
    c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(m,c,-1,255,-1)
    k=4; big=np.zeros((1125*k,2000*k),'uint8'); hair=[(1000, 349), (1009, 351), (1017, 356), (1022, 365), (1024, 376), (1024, 388), (1022, 399), (1021, 408), (1024, 417), (1027, 424), (1024, 428), (1014, 429), (986, 429), (976, 428), (973, 424), (976, 417), (979, 408), (978, 399), (976, 388), (976, 376), (978, 365), (983, 356), (991, 351)]
    cv2.fillPoly(big,[np.array(hair)*k],255); big=cv2.GaussianBlur(big,(0,0),2*k); m=np.maximum(m,cv2.resize((big>127).astype('uint8')*255,(2000,1125),interpolation=cv2.INTER_AREA))
    al=cv2.GaussianBlur(m,(0,0),1.1)[...,None]/255.; return Image.fromarray((a*(1-al)+np.array([10,10,10])*al).astype('uint8')[:,:,::-1])
TOUCH={'15':lambda i:lace(i,(1440,643,1508,692),(1456,640),(1507,640)),'20-flood':lambda i:lace(i,(1555,836,1620,888),(1578,832),(1623,839)),'30':christ}
for k,n in M.items():
    i=Image.open(U/f'{k}-image.jpg').convert('RGB').resize((2000,1125),Image.LANCZOS); TOUCH.get(n,lambda i:i)(i).save(O/f'{n}.jpg',quality=82)
print(len(M))
