"""One finished scene: python scene.py 17 out/scene-17.mp4 .  Pictures from out/, George from voice.wav, a verse card wherever he reads, the old film look.
SHOTS: (clip, from, to, seconds on the screen). Cards are put in by themselves from timing.json; the shots fill the time between them in order."""
import sys,json,subprocess,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from card import card,W,HH as H
F=24
SHOTS={'09':[('09a-who-was-noah',0,4.3,4.3),('09b-three-sons',0,3.5,None),('09c-walking',0,3.4,3.4),('09d-not-sinless',0,3.1,3.1),('09e-his-own-time',0,2.4,2.7),('09f-a-believer',0,4.6,None)],
       '14':[('14a-he-preached',0,3.6,None),('14b-pleading',0,3.7,3.7),('14c-the-crowd',0,2.6,2.6),('14d-still-open',0,4.7,None)],
       '19':[('19a-the-first-drop',0,5.5,None),('19b-the-deep-broken-up',0,5,4.9),('19c-windows-of-heaven',0,3.6,3.6),('19d-like-a-fountain',0,5.4,None)],
       '26':[('26a-waiting-inside',0,6.9,None),('26b-the-door-comes-down',0,3.1,3.1),('26c-go-forth',0,5,None)],
       '32b':[('32b-a-his-bible',0,5.8,5.8),('32b-b-scoffers',0,6.7,None),('32b-c-left',0,2.1,2.0),('15b-the-mocker',0,2.4,None),('20c-only-water',0,3.8,None),('32b-d-the-day-of-judgment',0,7.6,None),('32b-e-good-cheer',0,7.2,None)],
       '20':[('20a-one-by-one',0,5.2,None),('20-people-outside',0,3,4.9),('20c-only-water',0,6.6,None)],
       '25':[('25a-the-window',0,2.3,2.3),('25e-the-raven',0,2.55,2.55),('25f-the-dove',0,2.75,2.75),('25b-over-the-water',.6,3.0,None),('25c-again',0,4.8,4.8),('25d-waiting',0,5.9,None),('25-olive-leaf',0,7,None)],
       '15':[('15a-the-feast',0,3.7,3.7),('15b-the-mocker',0,3.7,None),('15c-the-wedding',0,6.55,6.55),('15d-waiting',0,4.2,None),('15e-the-open-door',0,7.2,None)],
       '17':[('17a-two-and-two',0,3.05,3.05),
             ('17a-two-and-two',3.75,7.2,3.2),('17a2-second-line',0,3.4,3.2),('17a2-second-line',3.75,6.6,2.6),('17c-into-the-ark',.3,4.6,4.0),
             ('17d-by-sevens',0,9.3,9.3),('17b-tortoises',0,4.7,None)],
       '18':[('18a-along-the-line',0,4.7,4.7),('18b-eight',0,3.5,3.5),('18c-noah-looks-back',0,4.8,4.8),('18d-empty-ramp',0,3.2,None),
             ('18e-the-door',0,6.1,6.0),('18g-outside-shut',0,2.4,3.6),('18f-those-inside',0,4,3.1),('18g-outside-shut',2.4,6.5,3.9),('18h-open-then-shut',0,6.9,None)]}
def full(*q): return [(n,0,t,d) for n,t,d in q]          # the whole of a shot from rest.py
SHOTS.update({'01':full(('01a-only-water',10.4,10.),('01b-one-ark',17.6,None)),
 '02':full(('02a-heaven-and-earth',4.6,4.6),('02b-every-living-thing',7.6,None),('02c-very-good',5.9,None)),
 '03':full(('03a-the-garden',5.6,5.4),('03b-one-commandment',5.4,5.3),('03c-out',4.4,4.3),('03d-the-sword',7.8,None),('03e-far-away',2.3,None)),
 '04':full(('04a-two-brothers',9.6,9.5),('04b-murder',9.1,None),('04c-the-ground',4.,None)),
 '05':full(('05a-ten-men',10.4,10.2),('05b-adam-and-lamech',7.2,7.),('05c-one-by-one',7.2,None)),
 '06':[('06a-the-street',.5,3.8,None),('06b-shadows',0,4.6,4.2),('06c-fire',0,6.2,None)],
 '07':full(('07a-the-dark-earth',6.4,None),('07b-from-above',11.8,11.5),('07c-whose-fault',6.6,6.5),('07d-his-own-wickedness',6.4,6.3),('07e-our-own',6.6,None)),
 '08':full(('08a-a-small-light',3.4,None),('08b-grace',9.8,None)),
 '10':full(('10a-alone',6.3,6.1),('10b-the-question',5.,4.7),('10c-by-grace',4.6,None),('10d-he-believed',11.,None)),
 '11':full(('11a-god-spoke',3.6,None),('11b-holding-still',8.6,8.3),('11c-never-seen',7.,None),('11d-covenant',5.2,5.),('11e-same-breath',6.4,5.7),('11f-by-grace',7.2,None)),
 '12':full(('12a-the-drawing',19.,18.9),('12b-one-door',9.8,None)),
 '13':full(('13a-first-beam',6.5,None),('13b-summer',3.6,3.4),('13c-winter',3.7,3.5),('13d-year-after-year',9.4,9.2),('13e-faith-obeys',5.4,None)),
 '16':full(('16a-finished',7.6,None),('16b-seven-days',6.8,None)),
 '21':full(('21a-lifted-up',6.,None),('21b-the-whole-earth',7.9,None)),
 '22':full(('22a-nothing-but-water',11.2,10.8),('22b-they-that-were-with-him',10.,None)),
 '23':full(('23a-inside',8.8,8.5),('23b-bore-up',6.6,6.3),('23c-lifted',9.8,9.3),('23d-god-saves',7.2,None)),
 '24':full(('24a-the-rain-stops',11.2,None),('24b-the-waters-went-down',7.6,7.2),('24c-still',4.6,None)),
 '27':full(('27a-he-gave-thanks',5.2,None),('27b-the-altar',9.,8.7),('27c-a-picture-of-christ',11.6,None)),
 '28':full(('28a-still-evil',7.6,7.4),('28b-because-he-promised',8.,None),('28c-the-clouds',2.8,None),('28d-the-bow',8.,7.6),('28e-his-reminder',13.2,None)),
 '29':full(('29a-today',4.2,4.1),('29b-the-same',9.,None),('29c-you',3.2,None),('29d-the-gift',4.4,None)),
 '30':full(('30a-one-ark',5.4,5.2),('30b-one-door',3.2,2.5),('30c-i-am-the-door',4.4,None),('30d-he-shall-be-saved',4.2,3.9),('30e-the-storm',6.4,6.),('30f-the-cross',7.2,None),('30g-that-he-might-bring-us',2.6,None)),
 '31':full(('31a-he-is-coming-back',8.,None),('31b-the-feast-today',6.6,6.2),('31c-the-open-door',9.8,9.4),('31d-not-always',6.2,None)),
 '32':full(('32a-you',7.4,7.2),('32b-believe',8.4,None),('32c-in',6.2,None)),
 '33':full(('33a-the-water-again',3.8,None),('33b-you-can-too',13.7,None))})
COLOR={'18e-the-door','15e-the-open-door','08a-a-small-light','08b-grace','10c-by-grace','10d-he-believed','11d-covenant','11f-by-grace','27b-the-altar','27c-a-picture-of-christ','28d-the-bow','28e-his-reminder','30b-one-door','30c-i-am-the-door','30d-he-shall-be-saved','30f-the-cross','30g-that-he-might-bring-us','31a-he-is-coming-back','31c-the-open-door','31d-not-always','32a-you','32b-believe','32c-in','33a-the-water-again','33b-you-can-too'}                              # the only clips with gold in them
TAIL={'17':3.9}                                     # quiet seconds added after George's last word
def load(f): c=f in COLOR; return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'out/{f}.mp4','-f','rawvideo','-pix_fmt','rgb24' if c else 'gray','-']),'uint8').reshape(-1,H,W,3 if c else 1)
if __name__=='__main__':
    sid,out=sys.argv[1:3]; s=next(s for s in json.load(open('timing.json'))['shots'] if s['id']==sid); VO=s['dur']; END=VO+TAIL.get(sid,0); shots=list(SHOTS[sid]); clips={f:load(f) for f in {q[0] for q in shots}}
    T=[]; t=0.; first=next(g for g in s['segs'])
    cards=[(0. if g is first else g['a']-.3,g['b']+.3,card(g['q'],g['ref'],'crimson-pro-600.ttf','crimson-pro-700.ttf')) for g in s['segs'] if g.get('ref')]+[(END,END,None)]
    for a,b,c in cards:                                              # pictures up to the card, then the card
        while t<a-.01 and shots:
            f,x,y,d=shots.pop(0); e=a if d is None or abs(a-t-d)<.12 else min(a,t+d); T.append((t,e,None,f,x,y)); t=e
            if d is None: break
        if c is not None: T.append((a,b,c,'',0,0)); t=b
    assert all(b-a>1.5 for a,b,*_ in T),'a picture flashes by'
    print([(round(a,2),round(b,2),f or 'card') for a,b,_,f,_,_ in T]); assert abs(t-END)<.05 and not shots,(t,END,shots)
    gate=Image.new('L',(W,H),255); ImageDraw.Draw(gate).rounded_rectangle((16,10,W-16,H-10),105,fill=0); gate=np.asarray(gate.filter(ImageFilter.GaussianBlur(13))).astype('float32')[...,None]/255
    rng=np.random.default_rng(4); grain=[cv2.GaussianBlur(rng.normal(0,9,(H,W)).astype('float32'),(0,0),.8)[...,None] for _ in range(7)]; tone=np.array([1.02,.997,.90],'float32')
    snd=f'out/sounds-{sid}.wav'; has=os.path.exists(snd)                # footsteps, birds: sounds.py. They sink under George and come back when he stops
    fc=(f"[1:a]atrim={s['start']}:{s['start']+VO},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume=1.9,apad=whole_dur={END},asplit[v][k];"
        f"anoisesrc=r=48000:c=brown:a=.5:d={END},highpass=f=140,lowpass=f=520,tremolo=f=.13:d=.6,volume=.05,aformat=channel_layouts=stereo,afade=in:d=1,afade=out:st={END-1}:d=1[w];"
        +(f"[2:a]aformat=channel_layouts=stereo,volume=0.36[f];[f][k]sidechaincompress=threshold=0.02:ratio=5:attack=80:release=500[d];[v][w][d]amix=inputs=3" if has else "[k]anullsink;[v][w]amix=inputs=2")+":normalize=0,loudnorm=I=-16:TP=-1.5[a]")
    w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i','voice.wav',*(['-i',snd] if has else []),'-filter_complex',fc,'-map','0:v','-map','[a]','-t',str(END),'-pix_fmt','yuv420p','-c:v','libx264','-crf','24','-preset','medium','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i in range(int(END*F)):
        t=i/F; z=next(k for k,q in enumerate(T) if q[1]>t or k==len(T)-1); a,b,c,f,x,y=T[z]
        if c is not None: im=np.roll(c+rng.normal(0,3,(H,W,1))+4*np.sin(i*1.7),int(rng.integers(0,2)),0)
        else:
            n=int((x+(t-a)/(b-a)*(y-x))*F); im=clips[f][min(len(clips[f])-1,n)].astype('float32')*tone+np.roll(grain[i%7],int(rng.integers(0,W)),1); im=im*(1+.012*np.sin(i*2.1)); im=im*(1-gate)+np.array([14,11,7],'float32')*gate
        edge=lambda k: k<0 or k>=len(T) or T[k][2] is not None
        if z==0 or c is not None or edge(z-1): im=im*min(1,(t-a)/(.5 if z==0 else .25)+.02)
        if z==len(T)-1 or c is not None or edge(z+1): im=im*min(1,(b-t)/(.45 if z==len(T)-1 else .25))
        w.stdin.write(np.clip(im,0,255).astype('uint8').tobytes())
    w.stdin.close(); w.wait(); print(out,round(END,2))
