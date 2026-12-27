# The holy city, from the author's own sheets: python city.py <gate> <palace 1> <palace 2> <palace 3> <tree of life> <jasper>
# Writes city.jpg (the skins), jasper.jpg, tree.webp (cut out) and city.json: each palace as rings measured on its front and side outlines.
import sys,os,json
import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
here=os.path.dirname(os.path.abspath(__file__));A=sys.argv[1:]
def sheet(p):
    im=np.asarray(Image.open(p).convert('RGB')).astype(np.float32);k=im.shape[1]/2000;return im,k
def solid(im,sat,dark=175):
    s=im.max(2)-im.min(2);m=(s>sat)|(im.max(2)<dark);return m
def views(m,k,y0):
    # the three figures under their names, left to right
    m=m.copy();m[:int(y0*k)]=0;l,n=nd.label(nd.binary_dilation(m,iterations=3));z=nd.sum(m,l,range(1,n+1));o=[]
    for i in np.argsort(z)[::-1][:3]:o.append(nd.find_objects((l==i+1).astype(np.int32))[0])
    return sorted(o,key=lambda b:b[1].start),l
S=512;H=1024;skin=Image.new('RGB',(2048,3*H),(214,168,70));out={}
# palaces: name, first row under the words, sheet's portico (front x half width, roof y as a part of the height, steps y), octagon from this height up
P=[('spire',170,.245,.375,.11,.43),('dome',250,.24,.262,.06,.66),('tower',95,.205,.17,.03,0)]
for n,(name,y0,px,pr,ps,octo) in enumerate(P):
    im,k=sheet(A[1+n]);m=solid(im,38);bx,_=views(m,k,y0)
    rows=[];tops=[b[0].start for b in bx]
    f,s,b=bx;h=f[0].stop-f[0].start
    # both views at one height; the front's own steps stand nearer and so a little lower
    base=b[0].stop;top=b[0].start;h=base-top
    def filled(bb):
        q=np.zeros(m.shape,bool);q[bb]=m[bb];q=nd.binary_closing(q,iterations=4);return nd.binary_fill_holes(q)
    F,Sd,B=[filled(v) for v in(f,s,b)]
    def ext(M,y,op):
        r=np.flatnonzero(M[y]);return (r[0],r[-1]) if len(r) else None
    cb=(b[1].start+b[1].stop)/2;cs=np.nonzero(Sd[top:top+h//8])[1].mean()
    ring=[]
    for y in range(top,base):
        e=ext(B,y,0);g=ext(Sd,y,0)
        if e is None or g is None:continue
        ring.append(((base-y)/h,(e[1]-e[0])/2/h,(cs-g[0])/h))   # the side is measured to the back: the porch is on the front
    ring=np.array(ring)[::-1]
    # pinnacles are thin: take them off the outline
    for c in(1,2):ring[:,c]=np.where(ring[:,0]<.93,nd.grey_opening(ring[:,c],size=int(h*.035)),ring[:,c])
    ring=ring[ring[:,0]>.008]
    # keep the turns of the outline only
    def dp(a,b,o):
        if b<=a+1:return
        t=(ring[a+1:b,0]-ring[a,0])/(ring[b,0]-ring[a,0]);d=np.abs(ring[a+1:b,1:]-(ring[a,1:]+t[:,None]*(ring[b,1:]-ring[a,1:]))).max(1);i=int(d.argmax())
        if d[i]>.0055:o.add(a+1+i);dp(a,a+1+i,o);dp(a+1+i,b,o)
    o={0,len(ring)-1};dp(0,len(ring)-1,o);R=ring[sorted(o)]
    g=np.flatnonzero(Sd[int(base-h*(pr*.9))]);porch=(g[-1]-cs)/h;steps=(np.nonzero(Sd[base-h//10:base])[1].max()-cs)/h
    # skins: front, side, back, each centred, one scale. The white behind the arches becomes light.
    w=max(max(cb-b[1].start,b[1].stop-cb),cs-s[1].start,s[1].stop-cs)*1.02;cf=(f[1].start+f[1].stop)/2;print(name,'rings',len(R),'half',round(w/h,3),'porch',round(porch,3),'steps',round(steps,3))
    for j,c in enumerate((cf,cs,cb)):
        q=np.full((int(h*1.06),int(2*w),3),0,np.float32);ya=top;xa=int(round(c-w));own=np.full_like(im,255);e=(f,s,b)[j][1];e=slice(max(0,e.start-4),e.stop+4);own[:,e]=im[:,e];pad=int(w);q=np.pad(own,((0,pad),(pad,pad),(0,0)),constant_values=255)[ya:ya+q.shape[0],xa+pad:xa+pad+q.shape[1]].copy();sat=q.max(2)-q.min(2)
        t=np.clip((62-sat)/40,0,1)[...,None]*np.clip((q.min(2)-150)/60,0,1)[...,None];q=q*(1-t)+np.array([255,226,150])*t
        skin.paste(Image.fromarray(q.clip(0,255).astype(np.uint8)).resize((S,H),Image.LANCZOS),(j*S,n*H))
    out[name]=dict(rings=[[round(float(v),4) for v in r] for r in R],half=round(w/h,4),over=1.06,porch=[px,pr,ps,round(float(porch),4),round(float(steps),4)],octo=octo,row=n)
# the gate of one pearl: its front and its side
im,k=sheet(A[0]);m=np.abs(im-im[5:40,5:40].mean((0,1))).max(2)>14
for j,(x0,x1) in enumerate(((150,710),(890,1110))):
    c=im[int(222*k):int(1002*k),int(x0*k):int(x1*k)];skin.paste(Image.fromarray(c.astype(np.uint8)).resize((512,1024),Image.LANCZOS),(3*S,j*H))
skin.save(here+'/city.jpg',quality=84)
json.dump(out,open(here+'/city.json','w'),separators=(',',':'))
# the tree of life, cut out: front and side
im,k=sheet(A[4]);sat=im.max(2)-im.min(2);a=np.clip((sat-16)/26,0,1);a=np.maximum(a,np.clip((190-im.max(2))/40,0,1));a[:int(330*k)]=0
l,n=nd.label(a<.6);z=nd.sum(a<.6,l,range(n+1));a[(z<140)[l]&(l>0)]=1   # bright leaves inside the crown are leaves, not sky
hard=nd.binary_closing(a>.5,iterations=1);T=Image.new('RGBA',(2048,900))
# colour runs out past the edge, so no white shows round the leaves
i=nd.distance_transform_edt(a<.85,return_distances=False,return_indices=True);col=im[i[0],i[1]]
for j,(x0,x1) in enumerate(((40,690),(700,1290))):
    cx={0:367,1:997}[j];w=(325,300)[j];y0,y1=340,872;bx=tuple(int(v*k) for v in(cx-w,y0,cx+w,y1));g=np.dstack([col,a*255])[bx[1]:bx[3],bx[0]:bx[2]].astype(np.uint8)
    T.paste(Image.fromarray(g).resize((1024,825),Image.LANCZOS),(j*1024,0))
T.crop((0,0,2048,825)).save(here+'/tree.webp',quality=82,method=6,exact=True)
Image.open(A[5]).convert('RGB').resize((1024,1024),Image.LANCZOS).save(here+'/jasper.jpg',quality=82)
