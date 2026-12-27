# after voice.py: python long.py script.json <out folder>  -> the clips beside this file, and long.json (how long each is, and the words it was read from)
import sys,json,os,shutil,soundfile as sf
H=os.path.dirname(os.path.abspath(__file__))+'/';S=json.load(open(sys.argv[1]));L={}
for f in os.listdir(H):
    if f.endswith('.mp3') and f[:-4] not in {'%s-%d'%(i,j) for i in S for j in range(len(S[i]))}:print('no longer read:',f)
for i in S:
    for j,s in enumerate(S[i]):k='%s-%d'%(i,j);shutil.copy(sys.argv[2]+'/'+k+'.mp3',H);L[k]={'s':round(sf.info(sys.argv[2]+'/'+k+'.wav').duration,2),'text':' '.join(s)}
json.dump(L,open(H+'long.json','w'),indent=0,ensure_ascii=False);print(len(L),'clips',round(sum(v['s'] for v in L.values())/60,1),'minutes')
