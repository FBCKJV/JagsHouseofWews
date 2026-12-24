"""Builds gemini-prompts.md. Every prompt follows one pattern: look, place, who and how many, timed beats, color, leave out."""
LOOK="Black-and-white 1930s rubber-hose cartoon, hand-inked. Bold wavering ink outlines, pie-cut eyes, white gloves, soft grey wash shading, detailed painted background, light film grain. Original character designs. One continuous 10-second shot, wide 16:9. The picture fills the whole frame to every edge."
OUT="writing, letters, numbers, signs, labels, music, speech, paper borders, picture frames around the shot, cuts, camera moves"
OLD="crosses, churches, minarets, large domes, pointed arches"
BW="COLOR: black, white and grey only, from the first frame to the last."
GOLD="COLOR: black, white and grey, except the light. The light is soft and shapeless, with no edge or outline. It is warm gold and is the only color anywhere in the picture. The people, clothes, animals and objects stay grey."
HAT="a rounded turban of wrapped white linen with one small plain square metal plate across the forehead"
HEROD="King Herod exactly as in the attached picture: stout, black beard, scowling, one crown, fur-trimmed robe"
def p(attach,place,who,beats,color=BW,no=""):
    r=[LOOK]
    if attach: r.append("ATTACHED: "+attach)
    r+=["PLACE: "+place,"WHO AND HOW MANY: "+who,"WHAT HAPPENS:\n"+"\n".join(f"- {t} seconds: {b}" for t,b in beats),color,"The camera stays perfectly still.","LEAVE OUT: "+", ".join(x for x in (OUT,OLD,no) if x)+"."]
    return "\n\n".join(r)
LAST="the last frame of clip A. Start from exactly this picture."
TREE="An open hillside at night, plain dark sky. One very large old tree stands in the middle and fills the frame, its trunk at the bottom center."
S=[
("04A. The legal claim, first half",p("",TREE+" One thick branch rises on the left side from the trunk to the top center. The right side of the tree is bare.","Four men, each inside his own round wooden portrait hanging on the left branch, in this order from the bottom up: 1, an old bearded king with one crown and a small harp; 2, a rich king in his prime with one crown; 3, a sad young king with a bare head; 4, a humble carpenter with a short beard, bare head and plain robe. Exactly four portraits.",[("0 to 2","the tree stands with four empty portraits"),("2 to 4","the old king appears in the lowest portrait"),("4 to 6","the rich king appears in the second"),("6 to 8","the sad young king appears in the third and hangs his head"),("8 to 10","the carpenter appears in the fourth, at the top")],BW,"any fifth portrait")),
("04B. The legal claim, second half",p(LAST,"The same tree and the same four portraits, unchanged.","The same four men. Exactly one loose crown, which floats free of the portraits.",[("0 to 5","one small plain crown floats slowly up the branch, past each portrait in turn from the bottom to the top"),("5 to 7","as it passes the sad young king, his portrait goes dark and stays dark"),("7 to 10","the crown rises past the carpenter to the top center of the tree, where a soft round light opens and receives it")],GOLD,"any person or face in the light")),
("05. The blood claim",p("the last frame of clip 04B. Keep the same tree and the same left branch.","The same tree. A second thick branch now rises on the right side from the trunk to the same light at the top center.","Three people, each inside a round wooden portrait on the right branch, from the bottom up: 1, a young bearded prince in a headcloth, no crown; 2, an old man with a long white beard; 3, a gentle young woman in a plain veil. Exactly three portraits on the right.",[("0 to 3","the right branch grows from the trunk up to the light"),("3 to 5","the prince appears in the lowest portrait"),("5 to 7","the old man appears in the second"),("7 to 9","the young woman appears in the highest and looks up"),("9 to 10","the light at the top grows a little brighter")],GOLD,"any person or face in the light, crowns on the right side")),
("06A. The archives in flames, first half",p("","A stone records room at night: tall wooden shelves packed with rolled scrolls, one stone doorway, flat stone ceiling.","No people.",[("0 to 3","a small fire starts at the bottom of the left shelf"),("3 to 7","the flames climb and spread from shelf to shelf, and scrolls curl and blacken"),("7 to 10","the shelves collapse and ash fills the room")])),
("06B. The archives in flames, second half",p("","The Jerusalem temple of Bible times at night, seen from a hillside: one tall white stone building with a flat roof and four plain columns across the front, inside a wide walled court. A flat stone stands in the near foreground.","No people. Exactly one open book lying on the flat stone.",[("0 to 4","the temple burns in the distance, with heavy smoke rising"),("4 to 7","burning scraps of scroll blow across the picture from left to right and turn to ash"),("7 to 10","the smoke clears around the book on the stone. It is whole and unburnt, and a soft white light rests on it. Its pages show only plain wavy lines")])),
("07. Endless genealogies",p("","A small stone room with a table, one oil lamp and one little window.","One comic, worried old scribe with a long white beard, round spectacles and a plain robe. One single endless scroll.",[("0 to 3","he unrolls the scroll, reading, and it spills off the table to the floor"),("3 to 7","the scroll keeps coming, looping and coiling around the whole room"),("7 to 10","he is buried to the chest in it, and he looks at us and blinks. The scroll shows only plain wavy lines")])),
("08. Not found in the register",p("","A stone court with a square altar of plain stones in the background. At the left, one wooden desk with one long open scroll.","Exactly two men. At the desk, a stern old scribe with a long white beard and a plain cap. Standing before him, a priest with a short dark beard in a long white linen robe, wearing "+HAT+".",[("0 to 4","the scribe runs his finger slowly down the scroll while the priest waits with folded hands"),("4 to 6","the scribe reaches the end, looks up and shakes his head"),("6 to 8","he holds up one flat hand to stop the priest"),("8 to 10","the priest lowers his head, turns and walks away from the altar. The scroll shows only plain wavy lines")],BW,"a bishop's hat")),
("09. After the order of Melchisedec",p("","A low bare hill under a dark night sky.","One figure standing on the hilltop, seen only as a plain dark soft-edged silhouette in a long robe, lit from behind. His face is never seen and He has no features at all. Below him, about ten small robed people, seen from behind.",[("0 to 3","the hill is dark, and a light begins to rise behind it"),("3 to 6","the light grows into great soft beams, and the silhouette is standing in it with His arms at His sides"),("6 to 8","He slowly opens His arms"),("8 to 10","the people below kneel and lift their hands")],GOLD,"a face, eyes, a beard")),
("10. The cold altar",p("","An empty stone court open to the sky, long abandoned, with a low stone wall behind. In the middle, one square altar of plain stones with a small raised horn at each of its four corners. No fire.","No people. On the ground in front of the altar lie two things only: one blank unrolled scroll on the left, and on the right one priest's headdress, "+HAT+".",[("0 to 4","dust drifts through the still court, and a cobweb moves between two horns of the altar"),("4 to 7","wind rolls the blank scroll a little way across the ground"),("7 to 10","one pale beam of light comes down from above and rests on the altar")],BW,"a bishop's hat, fire")),
("11. Judah is a lion's whelp",p("","A bare rocky hilltop at dawn, with plain hills far off.","Exactly one large noble lion with a full mane, and exactly one small lion cub.",[("0 to 3","the lion walks up onto the hilltop and stands"),("3 to 6","he stoops, then lies down with his head high"),("6 to 8","the cub tumbles in and bats at his mane"),("8 to 10","the cub settles between his paws, and the lion looks straight at us, calm and strong")],BW,"clothes or crowns on the lions")),
("12. Until Shiloh come",p("","Wide plain stone steps on a hill at night, under one bright white star.","Exactly one tall plain royal sceptre, standing upright by itself at the top of the steps. Crowds of robed men, women and children, old and young, on both sides.",[("0 to 3","the sceptre stands alone under the star"),("3 to 8","people come in from the left and the right and walk toward it"),("8 to 10","they stop at the foot of the steps and look up together at the star")],BW,"anyone holding the sceptre")),
("13A. An Edomite on the throne",p("a clear frame of Herod from scene 1.","A stone throne room at night. One throne on the left. One square window behind it.","Exactly one man: "+HEROD+".",[("0 to 4","he slouches on the throne, drumming his fingers on the arm"),("4 to 7","a bright white star rises in the window behind him"),("7 to 10","he notices the light, turns to look at it, and grips the arms of the throne in alarm")])),
("13B. The sceptre taken",p("","A plain stone council room with one long bench.","Exactly three men. On the right, two old Jewish elders with long white beards and plain robes and headcloths, drawn with dignity. On the left, one Roman soldier with a crested helmet and breastplate. Exactly one sceptre.",[("0 to 3","the two elders stand together, one holding the sceptre upright"),("3 to 6","the soldier steps in and takes hold of it"),("6 to 8","he pulls it out of the elder's hands"),("8 to 10","he carries it out to the left, and the elders are left with empty hands")],BW,"mocking or exaggerated faces")),
("14A. The shadow of Rome, first half",p("a clear frame of Herod from scene 1.","A rocky hill above the open country of Judea at dusk.","Exactly two men standing side by side: "+HEROD+"; and his older father, taller and thinner, grey beard, headcloth, no crown.",[("0 to 3","the two men stand looking out over the land"),("3 to 7","behind them, three Roman poles, each topped with a metal eagle, rise one after another"),("7 to 10","the father puts his hand on Herod's shoulder, and both smile slyly")])),
("14B. The shadow of Rome, second half",p("","The open country of Judea at night, seen from the hill. Far off, one very small town of flat-roofed stone houses.","No people.",[("0 to 5","the shadow of one huge eagle with spread wings slides across the land from left to right, and the land goes dark beneath it"),("5 to 8","one bright white star comes out above the little town"),("8 to 10","the star's light comes down on the town, and the shadow stops short of it")])),
("15A. The road to Bethlehem, first half",p("","A long road winding over dark hills at night. One bright white star low in the sky at the far right.","Exactly two men walking from left to right: first a very old man with a long white beard, leaning on a staff; behind him a strong bearded man in his prime, carrying one sceptre.",[("0 to 4","the old man walks in from the left with his staff"),("4 to 8","the strong man follows him with the sceptre"),("8 to 10","the old man stops and points his staff at the star")])),
("15B. The road to Bethlehem, second half",p("","A long road winding over dark hills at night. Far right, a very small town of flat-roofed stone houses under the same bright white star.","Exactly four men walking in single file from left to right: first a king with one crown and a small harp, then three bearded prophets in rough robes, each holding one rolled scroll.",[("0 to 4","the king walks in from the left with his harp"),("4 to 8","the three prophets follow him, each with his scroll"),("8 to 10","all four stop and look toward the star over the little town")])),
("16. Yet it was",p("","Inside a rough wooden and stone stable at night. One wooden manger full of straw in the middle. One small square window with one star in it.","Mary in a plain veil kneeling on the left, Joseph with a short beard kneeling on the right, and two shepherds with staffs standing behind. One sheep. Nobody lies in the manger that we can see: there is only a warm light in the straw.",[("0 to 3","the stable is dim, and a small glow begins in the straw of the manger"),("3 to 7","the glow grows and lights every face around it"),("7 to 10","all are still, looking at the light")],GOLD,"a baby, a face or any shape in the light")),
]
START={"04B":"the last frame of 4A","05":"the last frame of 4B"}
HER={"13A","14A"}
SKIP={"04A","04B","05","09","16"}   # 9 and 16 are done; 4 and 5 are animated here from the tree and still portraits
LEFT=len(S)-len(SKIP)
D=f"""# Yet It Was: clip prompts for Google Flow

Built by `mkprompts.py`; edit that file, not this one. Scenes 1, 2, 3, 9 and 16 are done. **One still picture and {LEFT} clips are left**, about {LEFT*30} credits for the clips.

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
PORTRAITS="""One still picture, wide 16:9. Use the attached style sheet only for the drawing style. Do not show the sheet, its panels or its words, and do not use its kings.

Black-and-white 1930s rubber-hose cartoon, hand-inked. Bold wavering ink outlines, pie-cut eyes, white gloves, soft grey wash shading.

Exactly three round wooden portraits of the same size, side by side in one row on a plain flat dark grey background, with clear space between them. Each shows one man from the chest up, fully inside his round frame, from Bible times, in a robe:

1. LEFT: King Solomon. A handsome king in his thirties, calm and kind, with a short neat dark beard and long wavy dark hair, one plain crown and a rich patterned robe. He is slim and smiling gently.
2. MIDDLE: Prince Nathan. A young man with a short light beard, a plain striped headcloth and no crown.
3. RIGHT: Heli. An old man with a long white beard, bushy white eyebrows, a plain headcloth and no crown.

Black, white and grey only. No writing, letters, numbers or labels."""
D+=f"## Portraits for the family tree (one still picture)\n\n**Image, not video.** Ingredients: `style-sheet.png`.\n\n```\n{PORTRAITS}\n```\n\n"
for t,b in S:
    n=t.split('.')[0]
    if n in SKIP: continue
    if n in START: how=f"**Frames:** start frame is {START[n]}."; lead="Continue smoothly from the start frame, keeping everything in it exactly as it is."
    elif n in HER: how="**Ingredients:** `herod.png` and `style-sheet.png`."; lead="King Herod is the crowned man in the attached picture: keep his face, beard, crown and robe exactly, but put him in the new place described below. Use the style sheet only for the drawing style. Do not show the sheet, its panels or its words."
    else: how="**Ingredients:** `style-sheet.png`."; lead="Use the attached style sheet only for the drawing style. Do not show the sheet, its panels or its words, and do not add its kings, crown, headdress or gold light unless they are described below."
    b="\n\n".join(x for x in b.split("\n\n") if not x.startswith("ATTACHED:"))
    D+=f"## {t}\n\n{how}\n\n```\n{lead}\n\n{b}\n```\n\n"
open(__import__('pathlib').Path(__file__).parent/'gemini-prompts.md','w').write(D); print(LEFT)
# The same prompts as a phone page with a Copy button for each: sheets/copy-prompts.html
import re,html,pathlib
P=re.findall(r"## (.+?)\n\n\*\*(.+?)\n\n```\n(.+?)\n```",D,re.S); 
C="".join(f'<section id="s{i}"><h2>{html.escape(t)}</h2><p>{html.escape(h).replace("**","").replace("`","")}</p><button type=button>Copy this prompt</button><details><summary>Read it</summary><textarea readonly rows=14>{html.escape(b)}</textarea></details><label><input type=checkbox> Made</label></section>' for i,(t,h,b) in enumerate(P))
(pathlib.Path(__file__).parent/'sheets'/'copy-prompts.html').write_text('''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Yet It Was: copy a prompt</title><style>
*{box-sizing:border-box}body{margin:0;background:#12100e;color:#ece5d0;font:18px/1.45 Georgia,serif;padding:20px 16px 60px}main{max-width:640px;margin:auto}h1{font-size:30px;margin:0 0 8px}h2{font-size:21px;margin:0 0 4px}p{margin:0 0 12px}
section{border:2px solid #ece5d0;border-radius:8px;padding:16px;margin:18px 0}button{width:100%;min-height:52px;border:0;border-radius:6px;background:#ece5d0;color:#12100e;font:700 19px Georgia,serif;cursor:pointer}button.ok{background:#f0b542}button:focus-visible,summary:focus-visible,input:focus-visible{outline:3px solid #f0b542;outline-offset:3px}
summary{padding:12px 0;cursor:pointer}textarea{width:100%;background:#1f1c18;color:#ece5d0;border:1px solid #77736a;border-radius:6px;padding:10px;font:16px/1.4 Georgia,serif}label{display:flex;gap:10px;align-items:center;min-height:44px}input{width:24px;height:24px;accent-color:#f0b542}.done h2{text-decoration:line-through}.done{border-color:#77736a}
</style><main><h1>Yet It Was</h1><p>Start with the portraits picture. After that, one prompt makes one clip. In Flow: Video, Omni Flash 1.2, 16:9, 720p, 10 seconds, one video. Add the picture named, then copy and paste.</p>'''+C+'''</main><script>
const S=k=>{try{return localStorage.getItem(k)}catch(e){}},W=(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}};
document.querySelectorAll('section').forEach(s=>{const b=s.querySelector('button'),t=s.querySelector('textarea'),d=s.querySelector('details'),c=s.querySelector('input'),k='yiw-'+s.querySelector('h2').textContent.split('.')[0];
b.onclick=async()=>{let ok=false;try{await navigator.clipboard.writeText(t.value);ok=true}catch(e){d.open=true;t.focus();t.select();t.setSelectionRange(0,t.value.length);try{ok=document.execCommand('copy')}catch(e){}}
b.textContent=ok?'Copied. Paste it into Flow':'Selected below. Tap Copy on your phone';b.className=ok?'ok':'';setTimeout(()=>{b.textContent='Copy this prompt';b.className=''},4000)};
const m=()=>s.classList.toggle('done',c.checked);c.checked=S(k)=='1';m();c.onchange=()=>{W(k,c.checked?'1':'0');m()}})
</script></html>'''); print('copy page',len(P),'longest',max(len(b) for _,_,b in P))
