// node build.mjs  ->  revelation-3d.html (one file, nothing loaded from the network)
// Needs: npm i esbuild three world-atlas topojson-client @fontsource/crimson-pro @fontsource/im-fell-english
// in the folder named by DEPS, and the KJVBible repo beside this one.
import fs from 'fs'; import path from 'path'; import {createRequire} from 'module'; import {fileURLToPath, pathToFileURL} from 'url';
const here = path.dirname(fileURLToPath(import.meta.url)), repo = path.join(here,'../..');
const deps = process.env.DEPS || here, req = createRequire(path.join(deps,'x.js'));
const {BEATS,SPANS,PIECES} = await import(pathToFileURL(path.join(here,'src/beats.js')));
const {VOICE} = await import(pathToFileURL(path.join(here,'src/voice.js')));
const books = {};
function verses(ref){
  const m = ref.match(/^(.+) (\d+):(\d+)(?:-(\d+))?$/); if(!m) throw Error('Bad reference '+ref);
  const [,b,c,f,l] = m; books[b] ??= JSON.parse(fs.readFileSync(path.join(repo,'../KJVBible/bible',b.replace(/ /g,'')+'.json')));
  const ch = books[b].chapters.find(x=>x.chapter==c), out=[];
  for(let v=+f; v<=+(l||f); v++){ const x=ch?.verses.find(y=>y.verse==v); if(!x) throw Error('No such verse '+ref); out.push([v,x.text]); }
  return out;
}
const norm = s=>s.replace(/[‘’]/g,"'").replace(/[“”]/g,'"').replace(/[*]/g,'').replace(/\s+/g,' ');
const rev = JSON.parse(fs.readFileSync(path.join(repo,'studies/data/books/Revelation.json')));
let own=''; (function w(o){ if(typeof o==='string') own+=o+'\n'; else if(o&&typeof o==='object') Object.values(o).forEach(w); })(rev);
own = norm(own).toLowerCase();
const KJV = {}, bad=[];
for(const b of BEATS){
  [...b.r, ...b.spots.map(s=>s[2])].forEach(r=>KJV[r]=verses(r));
  b.say.forEach(t=>{ if(!own.includes(norm(t).toLowerCase())) bad.push(b.id+': '+t); });
}
for(const m of fs.readFileSync(path.join(here,'src/world.js'),'utf8').match(/export const LAYERS=[^;]+;/)[0].matchAll(/\['[^']+','([^']+)',V\(/g)) KJV[m[1]]=verses(m[1]);
SPANS.flat().forEach(s=>KJV[s[4]]=verses(s[4]));
{ const at = BEATS.map(b=>b.id); let was;
  for(const [n,l] of PIECES){ was=-1; for(const [id,t,,r] of l){ const i=at.indexOf(id); if(i<=was) throw Error(n+': '+id+' is not a scene, or is out of order'); was=i; if(t) KJV[r]=verses(r); } } }
// the names that come up at a tap
{ const w=fs.readFileSync(path.join(here,'src/world.js'),'utf8'); for(const m of w.matchAll(/'((?:[12] )?[A-Z][a-z]+ \d+:\d+(?:-\d+)?)'/g)) KJV[m[1]]=verses(m[1]); }
if(bad.length) throw Error('Not in the studies word for word:\n'+bad.join('\n'));
console.log(BEATS.length,'scenes,',Object.keys(KJV).length,'passages from the KJV, every quotation found in the studies');
// what George reads, from the same verses; "--script" writes it out for voice/voice.py
const script = {};
for(const b of BEATS){ if(!VOICE[b.id]) throw Error('George has nothing to read in '+b.id);
  script[b.id] = VOICE[b.id].map(l=>l.map(x=>{ if(x[0]!=='#') return verses(x).map(v=>v[1]).join(' '); const t=b.say[+x.slice(1)]; if(!t) throw Error(b.id+' has no words '+x); return t[0].toUpperCase()+t.slice(1)+(/[.?!]$/.test(t)?'':'.'); })); }
script.close = VOICE.close.map(l=>l.map(x=>(KJV[x]=verses(x)).map(v=>v[1]).join(' ')));
if(process.argv[2]==='--check') process.exit();
if(process.argv[2]==='--script'){ fs.writeFileSync(process.argv[3],JSON.stringify(script,null,1)); process.exit(); }
const quiet = process.argv[2]==='--quiet'; // to look at the pictures before George has read
const LONG = quiet ? {} : JSON.parse(fs.readFileSync(path.join(here,'voice/long.json')));
const voice = Object.fromEntries([...BEATS.map(b=>b.id),'close'].map(id=>[id,script[id].map((_,j)=>{ const k=id+'-'+j; if(quiet) return [20,'']; if(LONG[k]?.text!==script[id][j].join(' ')) throw Error('George has not read '+k+' as it now stands: run voice.py'); return [LONG[k].s,fs.readFileSync(path.join(here,'voice',k+'.mp3')).toString('base64')]; })]));
const topo = JSON.parse(fs.readFileSync(req.resolve('world-atlas/land-110m.json')));
const font = (p,f)=>fs.readFileSync(path.join(deps,'node_modules/@fontsource',p,'files',f)).toString('base64');
const r = await req('esbuild').build({entryPoints:[path.join(here,'src/main.js')],bundle:true,minify:true,write:false,format:'iife',loader:{'.jpg':'dataurl','.png':'dataurl','.webp':'dataurl'},target:'es2020',
  nodePaths:[path.join(deps,'node_modules')],define:{__KJV__:JSON.stringify(KJV),__TOPO__:JSON.stringify(topo)}});
const js = r.outputFiles[0].text.replace(/<\/script/g,'<\\/script');
let html = fs.readFileSync(path.join(here,'src/page.html'),'utf8');
const put=(k,v)=>{ html = html.split(k).join(v); };
put('%%CP4%%',font('crimson-pro','crimson-pro-latin-400-normal.woff2')); put('%%CP7%%',font('crimson-pro','crimson-pro-latin-700-normal.woff2'));
put('%%FELL%%',font('im-fell-english','im-fell-english-latin-400-normal.woff2')); put('%%VOICE%%',JSON.stringify(voice)); put('%%JS%%',js);
fs.writeFileSync(path.join(here,'revelation-3d.html'),html); console.log('revelation-3d.html',(html.length/1e6).toFixed(2),'MB');
