import sys,numpy as np,subprocess as sp
from faster_whisper import WhisperModel
a=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',sys.argv[1],'-ar','16000','-ac','1','-f','f32le','-']),'float32')
m=WhisperModel(sys.argv[2],compute_type='int8',cpu_threads=2)
for s in m.transcribe(a,language='en',beam_size=1,condition_on_previous_text=False)[0]: print(f'{s.start:6.1f}',s.text)
