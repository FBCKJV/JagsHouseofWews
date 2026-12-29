"""Joins finished scenes into one film, and makes the app copy (under GitHub's 100 MB) and a small copy for texting.
python3 join.py <out-name> <folder> <first.mp4> <second.mp4> ...    -> folder/out-name.mp4, -app.mp4, -small.mp4
The picture is joined as it is, not squeezed again. The sound is laid down sample by sample, each scene exactly as long as its own pictures:
ffmpeg's own joining lost a few hundredths of a second a scene, which put George almost two seconds early by the end of Noah."""
import sys,subprocess,pathlib,shlex,tempfile,numpy as np
ONLY='--film-only' in sys.argv; name,d,*c=[x for x in sys.argv[1:] if x!='--film-only']; d=pathlib.Path(d); ff=['ffmpeg','-v','error','-y']; R=48000; film=d/f'{name}.mp4'; tmp=pathlib.Path(tempfile.mkdtemp())
ask=lambda f,e,s='v': subprocess.check_output(['ffprobe','-v','error','-select_streams',s,'-count_packets','-show_entries',f'stream={e}','-of','csv=p=0',str(f)]).decode().strip().strip(',')
kind={ask(f,'codec_name,width,height,pix_fmt,r_frame_rate') for f in c}; assert len(kind)==1 and '24/1' in kind.copy().pop(),kind
n=[int(ask(f,'nb_read_packets')) for f in c]; want=sum(n)/24
with open(tmp/'a.raw','wb') as w:
    for f,k in zip(c,n):
        a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f,'-vn','-ac','2','-ar',str(R),'-f','s16le','-']),'int16').reshape(-1,2); m=k*R//24; assert abs(len(a)-m)<R*.12,(f,len(a)/R,m/R)
        a=a[:m].copy(); e=min(240,len(a)); a[-e:]=(a[-e:]*np.linspace(1,0,e)[:,None]).astype('int16'); w.write(a.tobytes()); w.write(bytes(4*(m-len(a))))
for i,f in enumerate(c): subprocess.check_call([*ff,'-i',f,'-an','-c:v','copy','-video_track_timescale','12288',str(tmp/f'{i}.mp4')])   # pictures only, so nothing but their own length counts
(tmp/'v.txt').write_text(''.join(f"file '{tmp/f'{i}.mp4'}'\nduration {k/24:.6f}\n" for i,k in enumerate(n)))
subprocess.check_call([*ff,'-f','concat','-safe','0','-i',str(tmp/'v.txt'),'-f','s16le','-ar',str(R),'-ac','2','-i',str(tmp/'a.raw'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(film)])
bad=subprocess.run([*ff,'-i',str(film),'-map','0:v','-f','null','-'],capture_output=True,text=True).stderr; assert not bad,bad[:400]          # every picture opens, each in its turn
assert int(ask(film,'nb_read_packets'))==sum(n),'pictures lost'
cap=lambda mb,a: min(2500,int(mb*8000/want-a))                      # kilobits a second that keep the copy under so many megabytes
def copy(k,vf,mb,a):                                               # two passes, so a long film keeps its detail where it needs it
    v=['-vf',vf+',setpts=N/24/TB','-r','24','-c:v','libx264','-preset','medium','-b:v',f'{cap(mb,a)}k','-pix_fmt','yuv420p','-passlogfile',str(tmp/k)]
    return subprocess.Popen(' '.join(map(shlex.quote,[*ff,'-i',str(film),*v,'-pass','1','-an','-f','null','/dev/null']))+' && '+' '.join(map(shlex.quote,[*ff,'-i',str(film),*v,'-pass','2','-c:a','aac','-b:a',f'{a}k','-movflags','+faststart',str(d/f'{name}-{k}.mp4')])),shell=True)
if not ONLY: J=[copy('app','hqdn3d=2.5:2:5:5',94,128),copy('small','hqdn3d=3:2:6:6,scale=854:-2',45,80)]; assert not any(p.wait() for p in J)
import shutil; shutil.rmtree(tmp)
for k in ('',) if ONLY else ('','-app','-small'):
    f=d/f'{name}{k}.mp4'; v,a=int(ask(f,'nb_read_packets'))/24,float(ask(f,'duration','a')); print(f,'picture',round(v,2),'sound',round(a,2),'of',round(want,2),'|',round(f.stat().st_size/1e6),'MB'); assert abs(v-want)<.05 and abs(a-want)<.1,'wrong length'
