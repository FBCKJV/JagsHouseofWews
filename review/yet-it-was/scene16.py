"""Scene 16: python3 scene16.py <clip.mp4> <voice.wav> <out.mp4 | out.png>
The clip drew flames in the manger. They are replaced with the unlit straw from its first frames and a soft gold glow."""
import sys,json,subprocess,pathlib,numpy as np
from PIL import Image,ImageDraw,ImageFilter
W,HH,F=1280,720,24; H=pathlib.Path(__file__).parent; clip,voice,out=sys.argv[1:4]
raw=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',clip,'-f','rawvideo','-pix_fmt','rgb24','-']),'uint8').reshape(-1,HH,W,3); N=len(raw)
base=np.median(raw[2:10],0).astype('float32'); Y,X=np.mgrid[0:HH,0:W].astype('float32')
sm=lambda a,b,v:(lambda k:k*k*(3-2*k))(np.clip((v-a)/(b-a),0,1))
patch=(sm(488,512,X)*(1-sm(800,824,X))*sm(350,392,Y)*(1-sm(522,540,Y)))[...,None]
CX,CY=650,486; r=lambda sx,sy:np.exp(-(((X-CX)/sx)**2+((Y-CY)/sy)**2))[...,None]
core,mid,wide=r(92,30),r(175,82),r(330,235)
join=np.exp(-(((X-CX)/150)**2+((Y-392)/62)**2))[...,None]*patch   # carries the clip's own glow down into the patched part
gold=np.array([1.,.74,.30],'float32')
gate=Image.new('L',(W,HH),255); ImageDraw.Draw(gate).rounded_rectangle((16,10,W-16,HH-10),105,fill=0); gate=np.asarray(gate.filter(ImageFilter.GaussianBlur(13))).astype('float32')[...,None]/255
def frame(ct,t):
    g=raw[int(np.clip(ct*F,0,N-1))].astype('float32'); g=g*(1-patch)+base*patch
    k=sm(.5,5.2,ct)*(1+.035*np.sin(t*2.1)+.02*np.sin(t*3.7+1)); L=(core*np.array([1.,.96,.80],'float32')*1.05+mid*gold*.62+wide*gold*.26+join*gold*.42)*k
    return 255*(1-(1-np.clip(g/255,0,1))*np.exp(-1.25*L))
WORD,END=4.6,10.6; ct=lambda t:min(t*1.02,(N-1)/F)
if out.endswith('.png'): Image.fromarray(np.vstack([frame(c,c) for c in (3.5,8.)]).clip(0,255).astype('uint8')).save(out); sys.exit()
s=next(q for q in json.load(open(H/'timing.json'))['shots'] if q['id']=='16'); a,b=s['start']+s['segs'][0]['a'],s['start']+s['segs'][0]['b']
# the fire's crackle is filtered out of the clip's sound
af=(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,lowpass=f=700,volume=0.25,afade=in:d=1,afade=out:st={END-2}:d=2,apad=whole_dur={END}[bg];[2:a]atrim={a}:{b+.15},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,adelay={int(WORD*1000)}:all=1,volume=1.9,apad=whole_dur={END}[w];[bg][w]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.84[a]")
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{HH}','-r',str(F),'-i','-','-i',clip,'-i',voice,'-filter_complex',af,'-map','0:v','-map','[a]','-t',f'{END}','-pix_fmt','yuv420p','-c:v','libx264','-crf','18','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',out],stdin=subprocess.PIPE)
D=np.hypot(X-CX,(Y-CY))[...,None]
for i in range(int(END*F)):
    t=i/F; im=frame(ct(t),t)*(1-gate)+np.array([14,11,7],'float32')*gate
    if t>6.7:                                  # the old cartoon circle closes on the manger, waits, then shuts
        q=sm(6.7,8.5,t); R=860*(1-q)+185*q
        if t>9.5: R*=1-sm(9.5,10.2,t)
        im=im*np.clip((R-D)/10,0,1)
    wr.stdin.write(np.clip(im*min(1,t/.6),0,255).astype('uint8').tobytes())
wr.stdin.close(); wr.wait(); print(out,END)
