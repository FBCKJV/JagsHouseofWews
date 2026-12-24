"""Silent-era title card for every Scripture quotation: card(text, ref, font600, font700) -> 1280x720 float array."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
W,HH=1280,720; IV=(236,229,208)
def blank():
    """The black card with its ivory border, shared by verse, title and act cards."""
    im=Image.new('RGB',(W,HH),(15,13,11)); d=ImageDraw.Draw(im)
    a,b,c,e=92,62,W-92,HH-62; n=34
    def notched(i,w):
        x0,y0,x1,y1,k=a+i,b+i,c-i,e-i,n
        d.line([(x0+k,y0),(x1-k,y0),(x1-k,y0+k),(x1,y0+k),(x1,y1-k),(x1-k,y1-k),(x1-k,y1),(x0+k,y1),(x0+k,y1-k),(x0,y1-k),(x0,y0+k),(x0+k,y0+k),(x0+k,y0)],fill=IV,width=w)
    notched(0,4); notched(12,1)
    for px,py in ((a+17,b+17),(c-17,b+17),(a+17,e-17),(c-17,e-17)): d.polygon([(px,py-9),(px+9,py),(px,py+9),(px-9,py)],fill=IV)
    return im,d
def wrap(text,f,m):
    L=['']
    for w in text.split():
        if L[-1] and f.getlength(L[-1]+' '+w)>m: L.append(w)
        else: L[-1]=(L[-1]+' '+w).strip()
    return L
def card(text,ref,f6,f7):
    im,d=blank()
    for size in range(60,33,-2):
        f=ImageFont.truetype(f6,size); L=wrap(text,f,880)
        lh=round(size*1.24)
        if len(L)*lh<=385: break
    if len(L)>1 and f.getlength(L[-1])<.35*max(f.getlength(l) for l in L):   # no stray word alone on the last line
        L=next(q for m in range(300,881,10) if len(q:=wrap(text,f,m))==len(L))
    fr=ImageFont.truetype(f7,36); h=len(L)*lh+80; y=HH/2-h/2+lh/2
    for l in L: d.text((W/2,y),l,font=f,fill=IV,anchor='mm'); y+=lh
    y+=2; d.line([(W/2-120,y),(W/2-14,y)],fill=IV,width=2); d.line([(W/2+14,y),(W/2+120,y)],fill=IV,width=2); d.polygon([(W/2,y-7),(W/2+7,y),(W/2,y+7),(W/2-7,y)],fill=IV)
    d.text((W/2,y+42),ref+' KJV',font=fr,fill=IV,anchor='mm')
    return np.asarray(im.filter(ImageFilter.GaussianBlur(.6))).astype('float32')
