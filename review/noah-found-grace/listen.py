"""George's lines to check by ear: python listen.py -> sheets/george.html. Tap the word that should carry a line; Copy my notes sends it back."""
import html,base64,subprocess,pathlib,numpy as np,soundfile as sf
from direction import lines
from script import SHOTS
H=pathlib.Path(__file__).parent; names={x[0]:x[2] for x in SHOTS}
FEEL=dict(plain='plain',tender='tender',grave='grave',bright='bright',wonder='wonder',firm='firm',ask='asking',close='slow, closing')
def pack(d):
    out=[];at={};t=0
    for id,i,*_ in lines():
        a,sr=sf.read(H/d/f'{id}_{i}.wav',dtype='float32'); at[id,i]=(round(t,3),round(t+len(a)/sr,3)); out+=[a,np.zeros(int(.4*sr),'float32')]; t+=len(a)/sr+int(.4*sr)/sr
    sf.write('/tmp/pack.wav',np.concatenate(out),24000)
    return at,base64.b64encode(subprocess.check_output(['ffmpeg','-v','error','-y','-i','/tmp/pack.wav','-ac','1','-b:a','48k','-f','mp3','-'])).decode()
new,mn=pack('audio'); old,mo=pack('audio-before') if (H/'audio-before').exists() else ({},'')
body='';last=''
for id,i,s,m,t in lines():
    if id!=last: body+=f'<h2>{int(id)}. {html.escape(names[id])}</h2>'; last=id
    w=''.join('<i>/</i> ' if x=='|' else f'<button class="w{" on" if "*" in x else ""}" aria-pressed="{"true" if "*" in x else "false"}">{html.escape(x.replace("*",""))}</button> ' for x in t.split())
    a,b=new[id,i]; o=old.get((id,i)); ref=f' <cite>{s["ref"]}</cite>' if s['k']=='v' else ''
    body+=f'<section data-id="{int(id)}, line {i+1}"><p class="t">{w}{ref}</p><div class="r"><button class="p" data-s="n" data-a="{a}" data-b="{b}">▶ George</button>'+(f'<button class="p o" data-s="o" data-a="{o[0]}" data-b="{o[1]}">▶ Before</button>' if o else '')+f'<span>{FEEL[m]}</span></div></section>'
(H/'sheets'/'george.html').write_text('''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Noah: George's lines</title><style>
*{box-sizing:border-box}body{margin:0;background:#12100e;color:#ece5d0;font:19px/1.5 Georgia,serif;padding:20px 16px 110px}main{max-width:720px;margin:auto}h1{font-size:30px;line-height:1.15;margin:0 0 8px}h2{font-size:22px;margin:34px 0 8px}p{margin:0 0 10px}section{border-top:1px solid #6d675c;padding:12px 0}section.ch{border-left:5px solid #8fb7d6;padding-left:12px}
.w{font:inherit;color:inherit;background:none;border:0;border-bottom:2px solid transparent;padding:5px 1px;cursor:pointer}.w.on{font-weight:700;color:#fff;border-color:#ece5d0}i{color:#8f8877}cite{font-style:normal;font-size:16px;color:#c3bba6;white-space:nowrap}
.r{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.p,#c{font:700 16px Georgia,serif;background:#ece5d0;color:#12100e;border:0;border-radius:6px;min-height:44px;padding:0 16px;cursor:pointer}.o{background:none;color:#ece5d0;border:1px solid #6d675c}.r span{font-size:16px;color:#c3bba6}button:focus-visible{outline:3px solid #8fb7d6;outline-offset:2px}
#bar{position:fixed;left:0;right:0;bottom:0;background:#000;border-top:1px solid #6d675c;padding:10px 16px}#c{width:100%;max-width:720px;display:block;margin:auto;min-height:50px}textarea{width:100%;height:180px;background:#000;color:#ece5d0;font:16px monospace;margin-top:16px}</style><main><h1>But Noah Found Grace: George’s lines</h1>
<p>Bold words are the ones he was told to lean on. A slash is a breath. If he leans on the wrong word, tap the word that should carry it, and tap off any that shouldn’t. Then use the button at the bottom and paste the notes to Claude.</p>'''+body+'''<textarea id="n" hidden readonly aria-label="Your notes"></textarea></main><div id="bar"><button id="c">Copy my notes (no changes yet)</button></div>
<audio id="n_" src="data:audio/mpeg;base64,'''+mn+'''"></audio><audio id="o_" src="data:audio/mpeg;base64,'''+mo+'''"></audio><script>
const A={n:document.getElementById('n_'),o:document.getElementById('o_')},c=document.getElementById('c'),K='noah-george';let tm=0;
function play(a,s,e){A.n.pause();A.o.pause();clearInterval(tm);a.currentTime=s;a.play();tm=setInterval(()=>{if(a.currentTime>=e||a.paused&&a.currentTime>s+.1){a.pause();clearInterval(tm)}},40)}
document.querySelectorAll('.p').forEach(b=>b.onclick=()=>play(A[b.dataset.s],+b.dataset.a,+b.dataset.b));
const S=[...document.querySelectorAll('section')],W=s=>[...s.querySelectorAll('.w')],st=s=>W(s).map(w=>w.classList.contains('on')?1:0).join('');S.forEach(s=>s.dataset.was=st(s));
const set=(w,v)=>{w.classList.toggle('on',v);w.setAttribute('aria-pressed',v)};
try{const v=JSON.parse(localStorage.getItem(K)||'{}');S.forEach(s=>{const q=v[s.dataset.id];if(q&&q.length==W(s).length)W(s).forEach((w,i)=>set(w,q[i]=='1'))})}catch(e){}
function show(){let n=0,v={};S.forEach(s=>{const d=st(s)!=s.dataset.was;s.classList.toggle('ch',d);if(d){n++;v[s.dataset.id]=st(s)}});c.textContent='Copy my notes ('+(n?n+(n>1?' lines':' line')+' changed':'no changes yet')+')';try{localStorage.setItem(K,JSON.stringify(v))}catch(e){}return n}
document.querySelectorAll('.w').forEach(w=>w.onclick=()=>{set(w,!w.classList.contains('on'));show()});show();
c.onclick=async()=>{const t="George's lines to change:\\n"+S.filter(s=>st(s)!=s.dataset.was).map(s=>'Scene '+s.dataset.id+': '+W(s).map(w=>w.classList.contains('on')?'*'+w.textContent+'*':w.textContent).join(' ')).join('\\n');let ok=0;try{await navigator.clipboard.writeText(t);ok=1}catch(e){const n=document.getElementById('n');n.hidden=false;n.value=t;n.scrollIntoView();n.select();try{ok=document.execCommand('copy')}catch(e){}}c.textContent=ok?'Copied. Paste it to Claude':'Press and hold the notes above to copy';setTimeout(show,3000)}</script></html>''')
