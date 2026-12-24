"""Builds gemini-prompts.md. Every prompt follows one pattern: look, place, who and how many, timed beats, color, leave out."""
LOOK="Black-and-white 1930s rubber-hose cartoon, hand-inked. Bold wavering ink outlines, pie-cut eyes, white gloves, soft grey wash shading, detailed painted background, light film grain. Original character designs. One continuous 10-second shot, wide 16:9. The picture fills the whole frame to every edge."
OUT="writing, letters, numbers, signs, labels, music, speech, paper borders, picture frames around the shot, cuts, camera moves"
OLD="crosses, churches, minarets, large domes, pointed arches"
BW="COLOR: black, white and grey only, from the first frame to the last."
GOLD="COLOR: black, white and grey, except the light. The light is soft and shapeless, with no edge or outline. It is warm gold and is the only color anywhere in the picture. The people, clothes, animals and objects stay grey."
HAT="a rounded turban of wrapped white linen with one small plain square metal plate across the forehead"
# A person who comes back in several scenes gets one fixed description here, the same words every time, and a portrait picture to attach.
ABRAHAM="Abraham exactly as in the attached picture: an old man with a long white beard, striped headcloth, plain long robe, wooden staff"
def p(attach,place,who,beats,color=BW,no=""):
    r=[LOOK]
    if attach: r.append("ATTACHED: "+attach)
    r+=["PLACE: "+place,"WHO AND HOW MANY: "+who,"WHAT HAPPENS:\n"+"\n".join(f"- {t} seconds: {b}" for t,b in beats),color,"The camera stays perfectly still.","LEAVE OUT: "+", ".join(x for x in (OUT,OLD,no) if x)+"."]
    return "\n\n".join(r)
from script import NAME
LAST="the last frame of clip A. Start from exactly this picture."
# Number first, the same number as the scene in script.py; A and B when a scene needs more than 10 seconds.
S=[
("01. Example picture",p("","A bare rocky hilltop at dawn, plain sky, low hills behind.",ABRAHAM+". Exactly one man.",[("0 to 5","he walks up the path from the left, leaning on his staff"),("5 to 10","he stops at the top and looks up")],BW,"any second person")),
]
FACE={"01":"abraham.png"}   # scenes that also attach a portrait -> its file name(s)
START={}                    # second halves: scene -> "the last frame of 04A"
SKIP=set()                  # scenes already made
LEFT=len(S)-len(SKIP)
D=f"""# {NAME}: clip prompts for Google Flow

Built by `mkprompts.py`; edit that file, not this one. {LEFT} clips are left, about {LEFT*30} credits.

## Settings, the same every time

**Video, Omni Flash 1.2, 16:9, 720p, 10 seconds, one video.** It should show about 30 credits.

Each scene says what to attach:

- **Ingredients:** add the picture named there. It sets the look.

If a clip is close but not right, send it before paying to change it.

Send the clips in any order. Name them if you can (04A, 04B).

## Before you send a clip, look for

- **Doubles:** a second crown, throne or star.
- **The wrong century:** crosses, minarets, large domes.
- **A face on the Lord.** Make that one again.
- Gold in the wrong place, a halo ring or a small stray mark is fine. Send it; those can usually be fixed here.

"""
for t,b in S:
    n=t.split('.')[0]
    if n in SKIP: continue
    if n in START: how=f"**Frames:** start frame is {START[n]}."; lead="Continue smoothly from the start frame, keeping everything in it exactly as it is."
    elif n in FACE: how=f"**Ingredients:** `{FACE[n]}` and `style-sheet.png`."; lead="The people in the attached portraits are described below: keep their faces, beards, clothes and hats exactly, but put them in the place described below. Use the style sheet only for the drawing style. Do not show the sheets, their panels or their words."
    else: how="**Ingredients:** `style-sheet.png`."; lead="Use the attached style sheet only for the drawing style. Do not show the sheet, its panels or its words, and do not add its kings, crown, headdress or gold light unless they are described below."
    b="\n\n".join(x for x in b.split("\n\n") if not x.startswith("ATTACHED:"))
    D+=f"## {t}\n\n{how}\n\n```\n{lead}\n\n{b}\n```\n\n"
open(__import__('pathlib').Path(__file__).parent/'gemini-prompts.md','w').write(D); print(LEFT)
__import__('os').makedirs(__import__('pathlib').Path(__file__).parent/'sheets',exist_ok=True)
# The same prompts as a phone page with a Copy button for each: sheets/copy-prompts.html
import re,html,pathlib
P=re.findall(r"## (.+?)\n\n\*\*(.+?)\n\n```\n(.+?)\n```",D,re.S); 
C="".join(f'<section id="s{i}"><h2>{html.escape(t)}</h2><p>{html.escape(h).replace("**","").replace("`","")}</p><button type=button>Copy this prompt</button><details><summary>Read it</summary><textarea readonly rows=14>{html.escape(b)}</textarea></details><label><input type=checkbox> Made</label></section>' for i,(t,h,b) in enumerate(P))
(pathlib.Path(__file__).parent/'sheets'/'copy-prompts.html').write_text('''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Film: copy a prompt</title><style>
*{box-sizing:border-box}body{margin:0;background:#12100e;color:#ece5d0;font:18px/1.45 Georgia,serif;padding:20px 16px 60px}main{max-width:640px;margin:auto}h1{font-size:30px;margin:0 0 8px}h2{font-size:21px;margin:0 0 4px}p{margin:0 0 12px}
section{border:2px solid #ece5d0;border-radius:8px;padding:16px;margin:18px 0}button{width:100%;min-height:52px;border:0;border-radius:6px;background:#ece5d0;color:#12100e;font:700 19px Georgia,serif;cursor:pointer}button.ok{background:#f0b542}button:focus-visible,summary:focus-visible,input:focus-visible{outline:3px solid #f0b542;outline-offset:3px}
summary{padding:12px 0;cursor:pointer}textarea{width:100%;background:#1f1c18;color:#ece5d0;border:1px solid #77736a;border-radius:6px;padding:10px;font:16px/1.4 Georgia,serif}label{display:flex;gap:10px;align-items:center;min-height:44px}input{width:24px;height:24px;accent-color:#f0b542}.done h2{text-decoration:line-through}.done{border-color:#77736a}
</style><main><h1>Yet It Was</h1><p>One prompt makes one clip. In Flow: Video, Omni Flash 1.2, 16:9, 720p, 10 seconds, one video. Add the picture named, then copy and paste.</p>'''+C+'''</main><script>
const S=k=>{try{return localStorage.getItem(k)}catch(e){}},W=(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}};
document.querySelectorAll('section').forEach(s=>{const b=s.querySelector('button'),t=s.querySelector('textarea'),d=s.querySelector('details'),c=s.querySelector('input'),k='yiw-'+s.querySelector('h2').textContent.split('.')[0];
b.onclick=async()=>{let ok=false;try{await navigator.clipboard.writeText(t.value);ok=true}catch(e){d.open=true;t.focus();t.select();t.setSelectionRange(0,t.value.length);try{ok=document.execCommand('copy')}catch(e){}}
b.textContent=ok?'Copied. Paste it into Flow':'Selected below. Tap Copy on your phone';b.className=ok?'ok':'';setTimeout(()=>{b.textContent='Copy this prompt';b.className=''},4000)};
const m=()=>s.classList.toggle('done',c.checked);c.checked=S(k)=='1';m();c.onchange=()=>{W(k,c.checked?'1':'0');m()}})
</script></html>'''); print('copy page',len(P),'longest',max(len(b) for _,_,b in P))
