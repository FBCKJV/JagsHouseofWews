"""Storyboard page with rough staging sketches and George's voice: python3 storyboard.py  (after timing.py; needs voice.wav) -> sheets/storyboard.html"""
import json,html,base64,subprocess,pathlib
from script import SHOTS,NAME
H=pathlib.Path(__file__).parent; T={s['id']:s for s in json.load(open(H/'timing.json'))['shots']}
D,M,L,X='#26231f','#6d675c','#b9b19d','#ece5d0'; G='url(#g)'
def man(x,y,s=1,c=D,staff=0,beard=0,arms='',head='cloth'):
    o=f'<g transform="translate({x} {y}) scale({s})"><path d="M-13 0L-8 -42Q0 -50 8 -42L13 0Z" fill="{c}" stroke="#111" stroke-width="1.5"/><circle cy="-54" r="8.5" fill="{c if head=="shadow" else L}" stroke="#111" stroke-width="1.5"/>'
    if head=='cloth': o+=f'<path d="M-10 -40Q-13 -66 0 -65Q13 -66 10 -40L7 -52Q0 -62 -7 -52Z" fill="{M}" stroke="#111"/>'
    if head=='veil': o+=f'<path d="M-12 -34Q-14 -67 0 -66Q14 -67 12 -34L7 -52Q0 -62 -7 -52Z" fill="{X}" stroke="#111"/>'
    if beard: o+=f'<path d="M-6 -51Q0 -28 6 -51Z" fill="{X}"/>'
    if staff: o+='<path d="M17 0L15 -62" stroke="#111" stroke-width="3"/><path d="M6 -36L16 -32" stroke="#111" stroke-width="5"/>'
    if arms=='up': o+=f'<path d="M7 -38L18 -62M-7 -38L-18 -62" stroke="{c}" stroke-width="5"/>'
    if arms=='out': o+=f'<path d="M7 -37L25 -34" stroke="{c}" stroke-width="5"/>'
    if arms=='raise': o+=f'<path d="M7 -38L20 -66" stroke="{c}" stroke-width="5"/>'
    if arms=='in': o+=f'<path d="M-7 -37L-25 -34" stroke="{c}" stroke-width="5"/>'
    return o+'</g>'
hill=lambda c='#59544b',top=62:f'<path d="M0 180V150Q90 140 160 {top}Q230 140 320 150V180Z" fill="{c}"/>'
flat=lambda y=140,c='#59544b':f'<rect y="{y}" width="320" height="{180-y}" fill="{c}"/>'
glow=lambda x,y,r=70:f'<circle cx="{x}" cy="{y}" r="{r}" fill="{G}"/>'
stars=lambda:''.join(f'<circle cx="{(i*i*37+i*91)%311+4}" cy="{(i*i*23+i*17)%89+5}" r="{1+i%3*.6}" fill="{X}"/>' for i in range(46))
tent=lambda x,s=1:f'<g transform="translate({x} 142) scale({s})"><path d="M-55 0L0 -62L55 0Z" fill="{M}" stroke="#111" stroke-width="2"/><path d="M-13 0L0 -48L13 0Z" fill="#15120f"/></g>'
wood=lambda x,y,s=1:f'<g transform="translate({x} {y}) rotate(-18) scale({s})">'+''.join(f'<rect x="-20" y="{k*5-8}" width="40" height="4.5" rx="2" fill="{L}" stroke="#111"/>' for k in range(4))+'</g>'
altar=lambda x,y,w=60:f'<g transform="translate({x} {y})"><rect x="{-w/2}" y="-24" width="{w}" height="24" fill="{L}" stroke="#111" stroke-width="2"/><path d="M{-w/2} -12H{w/2}M{-w/6} -24V-12M{w/6} -12V0" stroke="#111"/></g>'
cross=lambda x,y,s=1,c='#0d0b09':f'<path d="M{x} {y}V{y-50*s}M{x-15*s} {y-36*s}H{x+15*s}" stroke="{c}" stroke-width="{5*s}"/>'
ram=lambda x,y,s=1:f'<g transform="translate({x} {y}) scale({s})"><ellipse cy="-15" rx="21" ry="12" fill="{X}" stroke="#111" stroke-width="1.5"/><path d="M-12 -5V4M12 -5V4M-5 -5V4M6 -5V4" stroke="#111" stroke-width="3"/><circle cx="23" cy="-25" r="7.5" fill="{L}" stroke="#111"/><path d="M22 -32q-13 -7 -11 5q3 6 8 1" fill="none" stroke="#111" stroke-width="3"/></g>'
thorn=lambda x,y:f'<g transform="translate({x} {y})" stroke="#111" stroke-width="2" fill="none"><path d="M-30 4Q-10 -48 20 -30T46 4M-20 4Q10 -30 40 -38M0 4Q20 -20 6 -52M30 4Q14 -26 -16 -36"/><path d="M-8 -28l-7 -4M8 -38l6 -6M22 -30l5 -7M30 -20l8 0M-18 -16l-7 0"/></g>'
V={ # scene: (sketch, what we see, who comes back, clips)
'01':(stars()+hill(top=58)+glow(160,50,34),'One bare mountain at night, and nothing on it. A small gold light rests on the top. We come back to this same hill all through the film.',1),
'02':(flat()+f'<path d="M0 140V96h18v-16h20v18h22v-26h22v68Z" fill="{M}"/>'+man(190,150,.95,D,1,1)+man(150,150,.8,M,0,0,'','veil')+'<circle cx="286" cy="34" r="13" fill="#ece5d0"/>','Abram, with his staff, and Sarai walk away from a walled city into open country.',1),
'03':(hill(top=100)+glow(208,82,62)+man(208,132,1.05,'#0d0b09',0,0,'in','shadow')+'<path d="M197 71l-3 -17l8 7l6 -11l6 11l8 -7l-3 17Z" fill="#0d0b09"/>'+man(110,140,.95,D,0,1,'out')+f'<rect x="150" y="112" width="26" height="6" fill="{X}"/><path d="M160 111l2 -10h7l2 10Z" fill="{L}"/>','Melchizedek, a dark figure with no face and a crown, the gold light behind him, holds out bread and a cup. Abram bows.',1),
'04':(stars()+flat(150)+man(130,158,1,D,1,1)+tent(255,.7),'Abram outside his tent, looking up. The stars come out, more and more, until they fill the sky.',1),
'05':(flat()+tent(80,1.05)+man(170,150,.85,M,0,0,'','veil')+man(212,150,.85,D,0,0,'','cloth')+man(240,150,.45,L,0,0,'','')+man(108,152,.9,D,0,1),'By the tent: Sarai turns away. Hagar stands apart with her little boy, Ishmael. Abram stands between them, looking down.',1),
'06':(flat()+tent(236,1.25)+man(236,142,.66,X,0,0,'','veil')+man(92,150,.95,D,0,1)+glow(48,96,46)+man(48,150,1,'#0d0b09',0,0,'','shadow'),'The Lord, in silhouette, speaks to Abraham under the tree. Behind the tent door old Sarah hides a laugh behind her hand.',1),
'07':(flat()+tent(66,.9)+man(180,152,1.05,M,0,0,'','veil')+f'<ellipse cx="186" cy="118" rx="13" ry="7" fill="{X}" stroke="#111"/>'+man(232,152,1,D,1,1)+man(292,144,.42,'#3d3932',0,0,'','cloth')+man(276,144,.3,'#3d3932',0,0,'',''),'Old Sarah laughs out loud, baby Isaac in her arms, Abraham beside her. Far off, small, Hagar and Ishmael walk away into the wilderness.',1),
'08':(stars()+flat(146)+man(130,156,1.05,D,1,1)+f'<path d="M200 0L330 0L150 100Z" fill="{X}" opacity=".16"/>'+tent(250,.8)+man(250,144,.55,M,0,0,'',''),'Years later, night. Abraham stands under a plain white beam and answers. Isaac, now a grown young man, sleeps in the tent behind him.',2),
'09':(f'<path d="M150 150L236 64L322 150Z" fill="{M}"/>'+flat(142)+man(70,152,1,D,1,1)+man(112,152,.95,M,0,0,'','cloth')+f'<ellipse cx="166" cy="134" rx="18" ry="9" fill="{L}" stroke="#111"/><path d="M154 140V152M177 140V152M183 130l9 -9" stroke="#111" stroke-width="3"/>','Morning of the third day. Abraham lifts up his eyes and sees the mountain far away. The ass stays behind with the young men.',1),
'10':(hill(top=54)+man(112,128,.8,M,0,0,'','cloth')+wood(110,86,.95)+man(74,144,.8,D,1,1),'Isaac climbs the hill, bent under the wood on his back, Abraham behind him. <b>Scene 16 will match this picture exactly.</b>',1),
'11':(hill(top=88)+man(130,140,1.1,D,0,1,'out')+man(196,140,1.05,M,0,0,'','cloth')+wood(200,84,.9)+f'<path d="M160 100l-3 -12q4 -9 4 -13q7 9 4 15l-2 10Z" fill="{X}"/>','Isaac stops and turns to his father. Abraham holds the fire. He looks at his son, and then up.',2),
'12':(flat(146)+altar(190,150,92)+wood(190,120,1.5)+f'<rect x="156" y="96" width="66" height="13" rx="6" fill="{M}" stroke="#111"/>'+man(120,152,1.1,D,0,1,'raise')+f'<path d="M70 0H190L150 84Z" fill="{X}" opacity=".3"/>','Isaac lies on the altar. Abraham’s hand is lifted. A bright white beam breaks through the cloud and his hand stops. No blade in the picture.',1),
'13':(flat(146)+thorn(220,146)+ram(206,146,1.05)+man(84,152,1,D,0,1,'out')+man(120,152,.95,M,0,0,'','cloth'),'Abraham turns. A white ram, caught by the horns in a thicket of thorns. Father and son hold each other.',2),
'14':(hill(top=84)+f'<rect x="112" y="54" width="96" height="42" fill="{L}" stroke="#111" stroke-width="2"/><rect x="147" y="34" width="26" height="62" fill="{X}" stroke="#111" stroke-width="2"/><rect x="155" y="66" width="10" height="30" fill="#15120f"/><path d="M134 96V58M186 96V58" stroke="#111" stroke-width="6"/>','The same mountain. The stones rise by themselves and become Solomon’s temple, with its two great pillars.',1),
'15':(flat(118,M)+f'<rect x="24" y="106" width="272" height="12" fill="{L}" stroke="#111"/>'+f'<rect x="48" y="92" width="52" height="13" fill="{X}" stroke="#111"/><path d="M130 105q6 -22 24 -13q22 -8 20 13Z" fill="#3a352e"/><path d="M204 105l24 -38M212 92l-8 -9M218 82l-9 -8M222 78l10 0M215 88l11 2" stroke="#ece5d0" stroke-width="3"/>'+f'<path d="M258 44q8 -14 17 -2q9 -12 17 2q-9 -4 -17 6q-8 -10 -17 -6Z" fill="{X}"/>','A stone table: cedar wood, a cloth, a sprig of hyssop, each with its label. A white bird flies up and out of the picture, set free.',2),
'16':(hill(top=54)+glow(196,58,58)+man(112,128,.8,'#0d0b09',0,0,'','shadow')+f'<path d="M84 128L138 70M106 82L128 104" stroke="#0d0b09" stroke-width="7"/>','The same hill, the same climb. Christ in silhouette, bent under the cross. Then three crosses on the top, against the gold.',2),
'17':(flat(140)+f'<path d="M60 140Q70 40 170 42Q262 46 270 140Z" fill="{M}" stroke="#111" stroke-width="2"/><path d="M132 140V98q26 -30 52 0V140Z" fill="#0d0b09"/>'+glow(158,112,50)+f'<circle cx="216" cy="118" r="24" fill="{L}" stroke="#111" stroke-width="2"/>','The stone is rolled away, and gold light pours out of the empty tomb.',1),
'18':(hill(top=84)+glow(160,48,92)+man(160,92,1,'#0d0b09',0,0,'out','shadow')+''.join(man(14+i*18,176,.42,'#0d0b09',0,0,'','shadow') for i in range(17)),'First, His feet on the mount of Olives, and the mountain divides. Then Christ on mount Sion, dark against the full gold light, a great company below Him.',2),
'19':(glow(160,30,95)+flat(140)+''.join(man(10+i*19,150+(i%2)*14,.62,(D,M,L)[i%3],0,0,'up','') for i in range(17)),'People of every nation, too many to count, like the stars in scene 4, lifting their hands to the light.',1),
'20':(stars()+hill(top=58)+glow(160,46,64),'The first picture again, the one mountain at night, but now the gold light fills the sky above it. The circle closes.',1)}
mm=lambda t:f'{int(t//60)}:{int(t%60):02d}'; out=[]; n=0
for id,act,name,segs in SHOTS:
    if id in ('13H','13I'): continue          # Hebrews 11:17-19, added after the storyboard was reviewed
    s=T[id]
    if not segs: out.append(f'<h2><small>{act}</small>{html.escape(name)}</h2>'); continue
    v=V[id]; n+=v[2]
    say=''.join(f'<p class="{"v" if g["k"]=="v" else "m" if g.get("mine") else "s"}">{html.escape(g["q"])}'+(f' <cite>{g["ref"]}</cite>' if g['k']=='v' else '')+'</p>' for g in s['segs'])
    out.append(f'<section><svg viewBox="0 0 320 180" role="img" aria-label="Sketch of scene {int(id)}"><rect width="320" height="180" fill="{"#1d1a17" if id in ("01","04","08","18","20","16","12","19") else "#8d8676"}"/>{v[0]}</svg><div><h3>{int(id)}. {html.escape(name)}</h3><button type="button" data-a="{s["start"]}" data-b="{s["start"]+s["dur"]}">▶ Hear it <span>{mm(s["dur"])}</span></button>{say}<p class="see"><b>See:</b> {v[1]}</p></div></section>')
mp3=base64.b64encode(subprocess.check_output(['ffmpeg','-v','error','-i',str(H/'voice.wav'),'-b:a','56k','-f','mp3','-'])).decode()
tot=sum(s['dur'] for s in T.values())
(H/'sheets'/'storyboard.html').write_text(f'''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>{NAME}: storyboard</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#12100e;color:#ece5d0;font:18px/1.5 Georgia,serif;padding:24px 16px 70px}}main{{max-width:920px;margin:auto}}h1{{font-size:clamp(30px,6vw,46px);line-height:1.1;margin:0 0 8px}}h2{{font-size:34px;margin:46px 0 14px;text-align:center;border-top:2px solid;border-bottom:2px solid;padding:12px}}h2 small{{display:block;font-size:17px}}
h3{{margin:0 0 8px;font-size:22px}}section{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:20px;margin:0 0 30px;align-items:start}}svg{{width:100%;border:2px solid #ece5d0;border-radius:14px;display:block}}p{{margin:0 0 9px}}.v{{background:#000;border:1px solid #ece5d0;padding:9px 12px}}cite{{font-weight:700;font-style:normal;white-space:nowrap}}.m{{border-left:4px solid #8fb7d6;padding-left:10px}}.see{{color:#c3bba6;font-size:16px}}.key{{margin:14px 0 6px}}
button{{font:700 16px Georgia,serif;background:#ece5d0;color:#12100e;border:0;border-radius:6px;min-height:44px;padding:0 16px;margin:0 0 12px;cursor:pointer}}button:focus-visible{{outline:3px solid #8fb7d6;outline-offset:3px}}button span{{font-weight:400}}audio{{width:100%;margin:12px 0}}
@media(max-width:640px){{section{{grid-template-columns:minmax(0,1fr);gap:12px}}}}</style><main><h1>{NAME}</h1><p>Script and storyboard. {len(V)} scenes, three acts, about {round(tot/60)} minutes. The sketches only show who stands where; the real art comes from Flow.</p>
<div class="key"><p>Plain text is from your own studies, shortened to read aloud.</p><p class="v">A black box is a KJV verse card. George reads the verse, not the reference.</p><p class="m">A blue bar marks a joining line I wrote.</p></div><audio id="a" controls src="data:audio/mpeg;base64,{mp3}"></audio>{"".join(out)}</main>
<svg width="0" height="0" style="position:absolute;border:0"><defs><radialGradient id="g"><stop offset="0" stop-color="#fff3c4"/><stop offset=".3" stop-color="#f0b542" stop-opacity=".85"/><stop offset="1" stop-color="#f0b542" stop-opacity="0"/></radialGradient></defs></svg>
<script>const a=document.getElementById('a');let end=0;document.querySelectorAll('button').forEach(b=>b.onclick=()=>{{a.currentTime=+b.dataset.a;end=+b.dataset.b;a.play()}});a.ontimeupdate=()=>{{if(end&&a.currentTime>=end){{a.pause();end=0}}}}</script></html>''')
print(mm(tot),'clips',n)
