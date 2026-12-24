"""Scene 2: python3 scene02.py <clip.mp4> <crimson-pro-700.ttf> <out.mp4>
Gold stays in the centre light only. Crown and mitre are black and white, and come out of shadow as the voice names them."""
import sys,subprocess,pathlib,numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
H=pathlib.Path(__file__).parent; clip,font,out=sys.argv[1:4]; W,HH=1280,720
CROP='1180:664:48:29'          # trims the paper border Gemini drew
SLOW=1.07; START=.9            # voice starts here
CROWN,MITRE=START+3.1,START+6.4 # "heir to David", "High Priest"
CX,CY=640,357
y,x=np.mgrid[0:HH,0:W].astype('float32')
sm=lambda a,b,v:(lambda k:k*k*(3-2*k))(np.clip((v-a)/(b-a),0,1))
keep=(1-sm(.42,1.04,np.sqrt(((x-CX)/218)**2+((y-CY)/380)**2)))[...,None]
side=lambda cx,cy:(1-sm(.55,1.0,np.sqrt(((x-cx)/235)**2+((y-cy)/265)**2)))[...,None]*(1-keep)
L,R=side(265,350),side(1015,360)
tint=np.array([1.02,.997,.90],'float32')
def label(t,cx,cy):
    f=ImageFont.truetype(font,40); im=Image.new('RGBA',(W,HH)); d=ImageDraw.Draw(im); w=d.textlength(t,font=f)
    d.rounded_rectangle((cx-w/2-22,cy-31,cx+w/2+22,cy+31),10,fill=(240,230,205,255),outline=(26,20,16,255),width=4); d.text((cx,cy-1),t,font=f,fill=(26,20,16,255),anchor='mm')
    a=np.asarray(im).astype('float32'); return a[...,:3],a[...,3:]/255
A,B=label('Heir to David',255,590),label('High Priest',1025,590)
g=Image.new('L',(W,HH),255); ImageDraw.Draw(g).rounded_rectangle((16,10,W-16,HH-10),105,fill=0); g=np.asarray(g.filter(ImageFilter.GaussianBlur(13))).astype('float32')[...,None]/255
END=START+8.95+.75; F=24
rd=subprocess.Popen(['ffmpeg','-v','error','-i',clip,'-vf',f'crop={CROP},scale={W}:{HH},setpts=PTS*{SLOW},fps={F}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
af=(f"[1:a]atempo={1/SLOW:.5f},aformat=sample_rates=48000:channel_layouts=stereo,volume=0.5[bg];[2:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(START*1000)}:all=1,volume=1.9,apad=whole_dur={END},asplit[w][k];"
    f"[bg][k]sidechaincompress=threshold=0.03:ratio=7:attack=60:release=450[d];[d][w]amix=inputs=2:duration=shortest:normalize=0,afade=out:st={END-.6:.2f}:d=0.55,loudnorm=I=-16:TP=-1.5[a]")
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{HH}','-r',str(F),'-i','-','-i',clip,'-i',str(H/'audio/02.wav'),'-filter_complex',af,'-map','0:v','-map','[a]','-t',f'{END}','-pix_fmt','yuv420p','-c:v','libx264','-crf','18','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',out],stdin=subprocess.PIPE)
for i in range(int(END*F)):
    b=rd.stdout.read(W*HH*3)
    if len(b)==W*HH*3: last=np.frombuffer(b,'uint8').reshape(HH,W,3).astype('float32')
    t=i/F; gray=(last@np.array([.31,.6,.09],'float32'))[...,None]*tint; f=last*keep+gray*(1-keep)
    c,m=sm(CROWN-.5,CROWN+.35,t),sm(MITRE-.5,MITRE+.35,t)
    f*=1-L*.72*(1-c); f*=1-R*.80*(1-m)
    for (rgb,a),k in ((A,sm(CROWN,CROWN+.3,t)),(B,sm(MITRE,MITRE+.3,t))): f=f*(1-a*k)+rgb*a*k
    f=f*(1-g)+np.array([14,11,7],'float32')*g; f*=min(1,t/.5,max(0,(END-t)/.45)); wr.stdin.write(np.clip(f,0,255).astype('uint8').tobytes())
rd.stdout.close(); rd.kill(); wr.stdin.close(); wr.wait(); print(out,round(END,2))
