"""Joins finished scenes into one film, and makes the app copy and a small copy for texting.
python3 join.py <out-name> <folder> <first.mp4> <second.mp4> ...    -> folder/out-name.mp4, -app.mp4 (under 100 MB), -small.mp4"""
import sys,subprocess,pathlib,json
name,d,*c=sys.argv[1:]; d=pathlib.Path(d); ff=['ffmpeg','-v','error','-y']
L=lambda f:float(json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','json',str(f)]))['format']['duration'])
want=sum(L(f) for f in c); film=d/f'{name}.mp4'
fc=''.join(f'[{i}:v]scale=1280:720,fps=24,format=yuv420p,setsar=1[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];' for i in range(len(c)))+''.join(f'[v{i}][a{i}]' for i in range(len(c)))+f'concat=n={len(c)}:v=1:a=1[v][a]'
subprocess.check_call([*ff,*[z for f in c for z in ('-i',f)],'-filter_complex',fc,'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','20','-c:a','aac','-b:a','192k','-movflags','+faststart',str(film)])
J=[subprocess.Popen([*ff,'-i',str(film),'-vf',v,'-c:v','libx264','-preset','fast','-crf',q,'-pix_fmt','yuv420p','-c:a','aac','-b:a',b,'-movflags','+faststart',str(d/f'{name}-{k}.mp4')]) for k,v,q,b in (('app','hqdn3d=1.5:1:3:3','23','160k'),('small','hqdn3d=3:2:5:5,scale=854:-2','27','96k'))]
assert not any(p.wait() for p in J)
for k in ('','-app','-small'):
    f=d/f'{name}{k}.mp4'; print(f,round(L(f),1),'s of',round(want,1),'|',round(f.stat().st_size/1e6),'MB'); assert abs(L(f)-want)<1,'wrong length'
