"""Joins finished scenes into one film, and makes the app copy and a small copy for texting.
python3 join.py <out-name> <folder> <first.mp4> <second.mp4> ...    -> folder/out-name.mp4, -app.mp4 (under 100 MB), -small.mp4"""
import sys,subprocess,pathlib,json,shlex
name,d,*c=sys.argv[1:]; d=pathlib.Path(d); ff=['ffmpeg','-v','error','-y']
L=lambda f:float(json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','json',str(f)]))['format']['duration'])
want=sum(L(f) for f in c); film=d/f'{name}.mp4'
fc=''.join(f'[{i}:v]scale=1280:720,fps=24,format=yuv420p,setsar=1[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];' for i in range(len(c)))+''.join(f'[v{i}][a{i}]' for i in range(len(c)))+f'concat=n={len(c)}:v=1:a=1[v][a]'
subprocess.check_call([*ff,*[z for f in c for z in ('-i',f)],'-filter_complex',fc,'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','20','-c:a','aac','-b:a','192k','-movflags','+faststart',str(film)])
cap=lambda mb,a: min(2500,int(mb*8000/want-a))                      # kilobits a second that keep the copy under so many megabytes
import tempfile
def copy(k,vf,mb,a):                                               # two passes, so a long film keeps its detail where it needs it
    t=tempfile.mktemp(); v=['-vf',vf,'-c:v','libx264','-preset','medium','-b:v',f'{cap(mb,a)}k','-pix_fmt','yuv420p','-passlogfile',t]
    return subprocess.Popen(' '.join(map(shlex.quote,[*ff,'-i',str(film),*v,'-pass','1','-an','-f','null','/dev/null']))+' && '+' '.join(map(shlex.quote,[*ff,'-i',str(film),*v,'-pass','2','-c:a','aac','-b:a',f'{a}k','-movflags','+faststart',str(d/f'{name}-{k}.mp4')])),shell=True)
J=[copy('app','hqdn3d=2.5:2:5:5',94,128),copy('small','hqdn3d=3:2:6:6,scale=854:-2',45,80)]
assert not any(p.wait() for p in J)
for k in ('','-app','-small'):
    f=d/f'{name}{k}.mp4'; print(f,round(L(f),1),'s of',round(want,1),'|',round(f.stat().st_size/1e6),'MB'); assert abs(L(f)-want)<1,'wrong length'
