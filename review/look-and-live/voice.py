import re,json,numpy as np,soundfile as sf,sys
sys.path.insert(0,'../../tools'); import find_corrections as fc
from kokoro_onnx import Kokoro
K=fc.load_kjv(); k=Kokoro('../models/kokoro-v1.0.onnx','../models/voices-v1.0.bin')
def v(b,c,n,frag=None):
    t=re.sub(r'[\[\]¶*]','',K[(b,c,n)]).strip(); assert frag is None or frag in t,(b,c,n); return frag or t
L=[('01',["The Lord brought Israel out of Egypt. He fed them with bread from heaven. And still, they looked down, and complained."]),
('02',["They said there was no bread, with the manna right in front of them. They had short memories of what God had done for them."]),
('c1',[v('Numbers',21,5,'our soul loatheth this light bread.')]),
('03',["And so His wrath was revealed against them."]),('c2',[v('Numbers',21,6)]),
('04',["Humbled and helpless, the people confessed their sin and begged Moses to pray. Moses prayed to the Lord, and the Lord gave a simple, gracious answer."]),
('05',["God did not tell them to fight the serpents, or buy a cure, or prove themselves worthy. He told Moses to lift a serpent of brass high upon a pole."]),
('c3',[v('Numbers',21,8,'every one that is bitten, when he looketh upon it, shall live.')]),
('06',["All a dying sinner had to do was look. One glance in faith at what God had lifted up, and they lived."]),
('c4',[v('Numbers',21,9,'if a serpent had bitten any man, when he beheld the serpent of brass, he lived.')]),
('07',["Long after, a Pharisee named Nicodemus came to Jesus by night. He came with flattery. But Jesus knew his heart."]),
('c5',[v('John',3,3,'Except a man be born again, he cannot see the kingdom of God.')]),
('08',["Nicodemus could not see it. So Jesus pointed him back to the serpent on the pole. It was a picture of Himself."]),
('c6',[v('John',3,14)]),('09',["He was lifted up on the cross, and became sin, that we may look to Him and live."]),('c7',[v('John',3,15)]),
('10',["In the wilderness, they only had to look and live. Today, we only have to believe on Christ lifted up."]),('c8',[v('John',3,16)]),
('11',["But what became of the brazen serpent? Long before Jesus came, the children of Israel had made it an idol. They burned incense to it."]),
('12',["So King Hezekiah, who did that which was right in the sight of the Lord, broke it in pieces."]),
('c9',[v('2 Kings',18,4,'and brake in pieces the brasen serpent that Moses had made: for unto those days the children of Israel did burn incense to it: and he called it Nehushtan.')]),
('12b',["Nehushtan. A thing of brass. It was never meant to be bowed before or served. It was a picture of Christ."]),
('13',["Don't look to the picture. Look to Christ, and live."]),('c10',[v('Isaiah',45,22)])]
FIX=json.load(open('fix.json')); D={}
for id,(t,) in L:
    p=k.tokenizer.phonemize(t.replace('LORD','Lord'),'en-gb')
    for a,b in FIX:
        if a in p: p=p.replace(a,b)
    a,sr=k.create(p,is_phonemes=True,voice='bm_george',speed=.92,lang='en-gb'); sf.write(f'a/{id}.wav',a,sr); D[id]=dict(t=t,d=len(a)/sr); print(id,round(len(a)/sr,2),p)
json.dump(D,open('voice.json','w'))
