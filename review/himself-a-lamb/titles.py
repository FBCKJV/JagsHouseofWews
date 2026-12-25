"""Title card and three act cards: python3 titles.py <crimson-pro-600.ttf> <crimson-pro-700.ttf> <out folder> [--still]"""
import sys,subprocess,pathlib,numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from card import blank,IV,W,HH
f6,f7,out=sys.argv[1:4]; out=pathlib.Path(out); F=24; BK=(15,13,11); X=W/2
def rule(d,y,w=170):
    d.line([(X-w,y),(X-16,y)],fill=IV,width=2); d.line([(X+16,y),(X+w,y)],fill=IV,width=2); d.polygon([(X,y-8),(X+8,y),(X,y+8),(X-8,y)],fill=IV)
def crown(d,y):
    d.polygon([(X-62,y+34),(X-74,y-22),(X-36,y+4),(X,y-40),(X+36,y+4),(X+74,y-22),(X+62,y+34)],fill=IV)
    for px,py in ((-74,-28),(0,-48),(74,-28)): d.ellipse((X+px-8,y+py-8,X+px+8,y+py+8),fill=IV)
    d.line([(X-60,y+20),(X+60,y+20)],fill=BK,width=3)
def headdress(d,y):   # wrapped linen, cloth behind, and the plate on the front (Exodus 28:36-39)
    k=4; im=Image.new('L',(260*k,200*k)); q=ImageDraw.Draw(im); P=lambda *v:[c*k for c in v]
    def curve(a,b,c,w=3): q.line([tuple(k*((1-u)**2*a[m]+2*u*(1-u)*b[m]+u*u*c[m]) for m in (0,1)) for u in np.linspace(0,1,40)],fill=0,width=w*k)
    q.polygon(P(66,96,58,172,82,180,92,110,168,110,178,186,206,176,194,96),fill=255); q.ellipse(P(62,14,198,134),fill=255); q.ellipse(P(46,56,214,122),fill=255)
    q.ellipse(P(80,100,180,138),fill=0)
    curve((48,84),(92,40),(150,17)); curve((212,84),(168,40),(112,16)); curve((47,96),(84,66),(106,60)); curve((213,96),(176,66),(154,60)); curve((60,110),(86,90),(106,84)); curve((200,110),(174,90),(154,84))
    q.rounded_rectangle(P(103,48,157,98),4*k,fill=0); q.rounded_rectangle(P(107,52,153,94),3*k,fill=255)
    m=im.resize((195,150),1); d.bitmap((X-97,y-78),m,fill=IV)
def sceptre(d,y):
    d.rounded_rectangle((X-92,y-5,X+56,y+5),5,fill=IV); d.ellipse((X-104,y-11,X-82,y+11),fill=IV)
    for k in (-50,20): d.rounded_rectangle((X+k-5,y-10,X+k+5,y+10),3,fill=IV)
    d.ellipse((X+52,y-22,X+96,y+22),fill=IV); d.ellipse((X+64,y-10,X+84,y+10),fill=BK); d.polygon([(X+94,y-9),(X+114,y),(X+94,y+9)],fill=IV)
def make(name,act,title,icon,dur,no):
    im,d=blank(); T=lambda s,y,f,z: d.text((X,y),s,font=ImageFont.truetype(f,z),fill=IV,anchor='mm')
    if act: icon and icon(d,225); T(act,338,f7,46); T(title,432,f6,min(104,int(104*1000/ImageFont.truetype(f6,104).getlength(title)))); rule(d,526)
    elif '|' in title: rule(d,206,230); [T(l,q,f6,112) for l,q in zip(title.split('|'),(304,428))]; rule(d,532,230)
    else: rule(d,232,230); T(title,356,f6,min(150,int(150*1000/ImageFont.truetype(f6,150).getlength(title)))); rule(d,482,230)
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(.6))).astype('float32')
    if '--still' in sys.argv: Image.fromarray(a.astype('uint8')).save(out/f'{name}.png'); return
    rng=np.random.default_rng(no); sr=48000; n=int(dur*sr); t=np.arange(n)/sr   # soft projector sound
    hiss=np.convolve(rng.normal(0,1,n),np.ones(24)/24,'same')*.010; tick=np.zeros(n)
    for k in range(int(dur*F)): i=int(k/F*sr); m=min(300,n-i); tick[i:i+m]+=rng.normal(0,.010,m)*np.exp(-np.arange(m)/60)
    for i in rng.integers(0,n-200,int(dur*7)): tick[i:i+90]+=rng.normal(0,rng.uniform(.02,.06),90)*np.exp(-np.arange(90)/18)
    s=(hiss+tick)*np.clip(np.minimum(t/.3,(dur-t)/.3),0,1); wav=out/f'{name}.raw'; (np.repeat(s[:,None],2,1)*32767).astype('int16').tofile(wav)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{HH}','-r',str(F),'-i','-','-f','s16le','-ar','48000','-ac','2','-i',str(wav),'-pix_fmt','yuv420p','-c:v','libx264','-crf','18','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',str(out/f'{name}.mp4')],stdin=subprocess.PIPE)
    y,x=np.mgrid[0:HH,0:W]; r=np.hypot(x-X,y-HH/2)[...,None]
    for i in range(round(dur*F)):
        q=i/F; z=a+rng.normal(0,3,(HH,W,1))+4*np.sin(i*1.7); z=np.roll(z,int(rng.integers(0,2)),0)
        if q<.7: z=z*np.clip((760*(q/.7)**1.4-r)/14,0,1)      # iris opens
        if rng.random()<.25: k=int(rng.integers(120,W-120)); z[:,k]+=22   # film scratch
        z*=min(1,max(0,(dur-q)/.35)); p.stdin.write(np.clip(z,0,255).astype('uint8').tobytes())
    p.stdin.close(); p.wait(); wav.unlink()
from script import NAME,SHOTS
def star(d,x,y,r):
    d.polygon([(x+(r if k%2==0 else r*.24)*np.sin(k*np.pi/4),y-(r if k%2==0 else r*.24)*np.cos(k*np.pi/4)) for k in range(8)] if r<30 else [(x+(r if k%4==0 else r*.5 if k%4==2 else r*.17)*np.sin(k*np.pi/8),y-(r if k%4==0 else r*.5 if k%4==2 else r*.17)*np.cos(k*np.pi/8)) for k in range(16)],fill=IV)
def stars(d,y):                                    # the seed as the stars (Genesis 15:5)
    star(d,X,y-6,66)
    for a,b,z in ((-112,22,20),(-72,-48,13),(-164,-26,12),(112,22,20),(72,-48,13),(164,-26,12),(-60,48,9),(60,48,9)): star(d,X+a,y+b,z)
def altar(d,y):                                    # the altar, with the wood laid in order (Genesis 22:9)
    for k,(n,w) in enumerate(((4,46),(5,42))):
        for i in range(n): x=X-(n*w)/2+i*w; d.rounded_rectangle((x+2,y+10+k*30,x+w-2,y+37+k*30),9,fill=IV)
    for k,(a,b) in enumerate(((-78,70),(-66,80),(-74,62))): d.line([(X+a,y-4-k*17),(X+b,y-4-k*17)],fill=IV,width=11); d.ellipse((X+b-8,y-11-k*17,X+b+6,y+3-k*17),fill=BK,outline=IV,width=3)
def crosses(d,y):                                  # the one mount
    d.pieslice((X-190,y+30,X+190,y+120),180,360,fill=IV)
    for a,h,w in ((0,122,10),(-92,82,7),(92,82,7)): b=y+38+(8 if a else 0); d.rectangle((X+a-w/2,b-h,X+a+w/2,b),fill=IV); d.rectangle((X+a-h*.3,b-h*.76,X+a+h*.3,b-h*.76+w),fill=IV)
ICON={1:stars,2:altar,3:crosses}   # act number -> a drawing function(d,y); no entry = no picture
acts=[s for s in SHOTS if not s[3]]
make('title','',NAME.replace(' Provide ',' Provide|'),None,4.,0)
for n,(id,act,name,_) in enumerate(acts,1): make(id,act,name,ICON.get(n),3.,n)
