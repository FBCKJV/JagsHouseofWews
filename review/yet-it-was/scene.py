"""Set one Gemini clip to its narration: python3 scene.py <scene id> <clip.mp4> <out.mp4> <hit> <word_at> [--gold]

hit      seconds into the clip where the key action lands (scene 1: the scroll hits the fire, 6.75)
word_at  seconds into the narration of the word it should land on (scene 1: "destroyed", 5.66)
Black and white unless --gold (scenes 2, 9, 16 and the light in 4 and 5: gold is saved for Christ).
"""
import subprocess,sys,json,pathlib
from PIL import Image,ImageDraw,ImageFilter
H=pathlib.Path(__file__).parent; a=[x for x in sys.argv[1:] if x!='--gold']; id,clip,out,hit,word=a[0],a[1],a[2],float(a[3]),float(a[4])
P=lambda f:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
n=P(clip); voice=str(H/'audio'/f'{id}.wav'); v=P(voice)
A=1.1; start=max(.5,hit*A-word); tail=start+v+.45-hit*A; B=max(1.0,tail/(n-hit)); end=round(hit*A+(n-hit)*B,3)
if B>1.7: print(f'warning: the end of the clip is slowed {B:.2f} times; a second clip would look better')
m=Image.new('L',(1280,720),255); ImageDraw.Draw(m).rounded_rectangle((16,10,1264,710),105,fill=0)
g=Image.new('RGBA',(1280,720),(14,11,7,0)); g.putalpha(m.filter(ImageFilter.GaussianBlur(13))); g.save(H/'gate.png')
mono='null' if '--gold' in sys.argv else 'colorchannelmixer=.31:.6:.11:0:.303:.587:.107:0:.27:.525:.095'
def tempo(x): # atempo takes 0.5 and up
    r=[]
    while x<.5: r.append('atempo=0.5'); x/=.5
    return ','.join(r+[f'atempo={x:.5f}'])
f=(f"[0:v]scale=1280:720,split[a][b];[a]trim=0:{hit},setpts=(PTS-STARTPTS)*{A}[v1];[b]trim={hit},setpts=(PTS-STARTPTS)*{B:.5f}[v2];[v1][v2]concat=n=2:v=1,fps=24,{mono},format=yuv420p[v];"
 f"[v][1:v]overlay=shortest=1,fade=in:0:12,fade=out:st={end-.5:.3f}:d=0.45,format=yuv420p[vo];"
 f"[0:a]asplit[x][y];[x]atrim=0:{hit},{tempo(1/A)}[a1];[y]atrim={hit},asetpts=PTS-STARTPTS,{tempo(1/B)}[a2];[a1][a2]concat=n=2:v=0:a=1,aformat=sample_rates=48000:channel_layouts=stereo,volume=0.55[bg];"
 f"[2:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(start*1000)}:all=1,volume=1.9,apad=whole_dur={end},asplit[w][key];[bg][key]sidechaincompress=threshold=0.03:ratio=7:attack=60:release=450[d];"
 f"[d][w]amix=inputs=2:duration=shortest:normalize=0,afade=out:st={end-.6:.3f}:d=0.55,loudnorm=I=-16:TP=-1.5[ao]")
subprocess.run(['ffmpeg','-v','error','-y','-i',clip,'-loop','1','-i',str(H/'gate.png'),'-i',voice,'-filter_complex',f,'-map','[vo]','-map','[ao]','-t',str(end),'-ar','48000','-c:v','libx264','-crf','18','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
print(f'{out}: {end:.1f} s, voice starts at {start:.2f}, end slowed {B:.2f} times')
