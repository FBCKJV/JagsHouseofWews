import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {THREE,V,clamp,ss,lerp} from './kit.js';
import {light,looks,LIT,RIMK} from './light.js';
import {BEATS,PHASES,SPANS,PIECES} from './beats.js';
import {scene,update,sceneOf,shadows,A,PLACES,LAYERS,named,calling,together,ring} from './world.js';
const KJV=__KJV__,$=s=>document.querySelector(s),N=BEATS.length;
const mk=(t,c,h)=>{const e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e};
const gl=new THREE.WebGLRenderer({canvas:$('#gl'),antialias:true,powerPreference:'high-performance'});gl.setScissorTest(true);gl.toneMapping=THREE.ACESFilmicToneMapping;gl.toneMappingExposure=1.12;gl.shadowMap.enabled=true;gl.shadowMap.type=THREE.PCFSoftShadowMap;
{const g=new THREE.PMREMGenerator(gl);scene.environment=g.fromScene(new RoomEnvironment(),.04).texture;g.dispose()}
const PLAYS=/^w[1-7]$/; // a trumpet first, then its vial
// a scene in two halves: a trumpet then its vial, or one that looks two ways (cam2)
const HALF=.485,halves=b=>!!b.cam2||PLAYS.test(b.id),second=()=>T%1>=HALF;

let T=.0,target=.96,playing=false,running=true,names=false,dpr=Math.min(devicePixelRatio||1,2),W=1,Hh=1;
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
const verse=r=>`<div class="ref">${r}</div>`+KJV[r].map(([n,t])=>`<p><sup>${n}</sup>${t}</p>`).join('');
const nice=s=>s.replace(/'/g,'’').replace(/(^|[\s(])"/g,'$1“').replace(/"/g,'”');

/* ── panes ── */
const pane=(()=>{const el=$('.pane'),cam=new THREE.PerspectiveCamera(42,1,.1,900),ctl=new OrbitControls(cam,el);ctl.enableDamping=true;ctl.dampingFactor=.08;ctl.minDistance=2.5;ctl.maxDistance=250;ctl.maxPolarAngle=Math.PI*.68;
  const head=mk('div','head'),card=mk('div','card'),labs=mk('div');el.append(labs,head,card);
  const P={el,cam,ctl,card,labs,head,items:[],follow:true,shut:null,beat:-1,to:null};card.addEventListener('pointerdown',e=>e.stopPropagation());card.addEventListener('wheel',e=>e.stopPropagation());ctl.addEventListener('start',()=>{P.follow=false;P.to=null});return P})(),panes=[pane];
// where in the book this scene is told: "Revelation 6 and 12"
const where=b=>{const c={};b.r.forEach(r=>{const [,k,n]=r.match(/^(.+) (\d+):/);(c[k]??=new Set()).add(+n)});const l=c.Revelation||c[Object.keys(c)[0]],n=[...l].sort((x,y)=>x-y);return (c.Revelation?'Revelation':Object.keys(c)[0])+' '+(n.length>2?n.slice(0,-1).join(', ')+' and '+n.at(-1):n.join(' and '))};
function fill(P,i){P.born=performance.now();const d=BEATS[i];P.beat=i;P.d=d;P.half=second();P.labs.textContent='';P.items=[];P.head.innerHTML=`<b>${where(d)}</b><span>${PHASES[d.phase][0]}</span>`;
  d.spots.forEach(([t,a,r,side])=>{const e=mk('button','lab',t);e.addEventListener('pointerdown',x=>x.stopPropagation());e.onclick=()=>focus(P,a,t,r);const s=mk('div','stem');P.labs.append(s,e);P.items.push({e,a,side,s})});
  LAYERS.forEach(([t,r,v,q])=>{const e=mk('button','lab layer',t);e.addEventListener('pointerdown',x=>x.stopPropagation());e.onclick=()=>{P.over=t;P.shut=false;if(P.narrow)openMean(false);drawCard(P,[t,r]);const c=V(...q[1]);go(P,V(...q[0]).sub(c).multiplyScalar(Math.min(fit(P),1.5)).add(c),c);P.follow=true};P.labs.append(e);P.items.push({e,l:v})});
  PLACES.forEach(([t,v])=>{const e=mk('div','lab place',t);P.labs.append(e);P.items.push({e,v})});P.follow=true;P.whole=false;P.over=null;drawCard(P);aim(P)}
const said=t=>`<div class="say"><small>From the study</small><p>${t}</p></div>`;
function drawCard(P,spot){const d=P.d,c=P.card;c.className='card'+(P.shut?' shut':'');c.innerHTML='';const bar=mk('div','bar'),h=mk('h2','',spot?spot[0]:d.t),x=mk('button','',spot?'Back to scene':P.shut?'Read':'Hide');bar.append(h,x);
  x.onclick=()=>{if(spot){P.over=null;P.follow=true;drawCard(P);aim(P)}else{P.shut=!P.shut;if(!P.shut&&P.narrow)openMean(false);drawCard(P);aim(P)}};
  c.append(bar,mk('div','body',spot?verse(spot[1]):d.r.map(verse).join('')+said(d.say.map(nice).join('</p><p>'))));if(spot)c.classList.remove('shut');c.scrollTop=0}
const fit=P=>Math.pow(Math.max(1,1.3/P.asp),.78);
function aim(P,snap){const pl=PLAYS.test(P.d.id),[p,t]=P.d.cam2&&P.half?P.d.cam2:P.d.cam,t3=V(...t),q=V(...p).sub(t3).multiplyScalar(fit(P)*(pl?1.2:1)).add(t3);if(pl){t3.y+=8;q.y+=3}if(P.whole){t3.set(-4,3,0);q.set(8,27,160).sub(t3).multiplyScalar(fit(P)).add(t3)}go(P,q,t3,snap)}
function go(P,p,t,snap){if(snap||still){P.cam.position.copy(p);P.ctl.target.copy(t);P.to=null}else P.to={p0:P.cam.position.clone(),t0:P.ctl.target.clone(),p,t,s:performance.now()}}
function focus(P,a,t,r){const at=A.pos[a];if(!at){if(r){P.over=t;drawCard(P,[t,r])}return}P.over=a;drawCard(P,[t,r]);const far=at.length()>100;if(!far){const d=P.cam.position.clone().sub(at),D=clamp(d.length()*.5,7,26)*Math.min(fit(P),1.5);d.normalize();d.y=Math.max(d.y,.22);go(P,at.clone().add(d.normalize().multiplyScalar(D)),at.clone().add(V(0,-1.6,0)))}else go(P,V(at.x*-.12,9,48),at.clone().multiplyScalar(.7));P.follow=true}

/* ── tap any figure, group or place: its name comes up for a moment ── */
const pop=mk('button','lab pop'),ray=new THREE.Raycaster(),pt=new THREE.Vector2(),pm=new THREE.Matrix4(),pv=V(0,0,0);let open=null;pop.addEventListener('pointerdown',e=>{e.stopPropagation();open?.()});pop.onclick=e=>{if(!e.detail)open?.()}; // at the press, for the name moves with its figure; a click with no press is the keyboard's
pane.el.append(pop);let popped=null,down=null,fingers=0;
// what stands at that point: what is touched, or else the figure nearest the finger; a place only if no figure stands in it
function whoAt(x,y,wide){const P=pane,l=named(T),w=W,h=Hh;P.cam.updateMatrixWorld();pt.set(x/w*2-1,1-y/h*2);ray.setFromCamera(pt,P.cam);
  let hit=null,wall=1e9;for(const q of ray.intersectObjects(l.filter(([o,n])=>n||!o.material.transparent&&o.material.side!==THREE.BackSide).map(q=>q[0]),false)){let n=q.object;while(n&&!n.userData.name)n=n.parent;wall=q.distance;if(n)hit={n:n.userData.name,at:q.point.clone()};break}
  if(hit&&!hit.n.place)return hit;
  let best=null,bs=1e9;const near=(o,b,M,n)=>{let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(let i=0;i<8;i++){pv.set(i&1?b.max.x:b.min.x,i&2?b.max.y:b.min.y,i&4?b.max.z:b.min.z).applyMatrix4(M).project(P.cam);if(pv.z>=1)return;const X=(pv.x+1)/2*w,Y=(1-pv.y)/2*h;x0=Math.min(x0,X);x1=Math.max(x1,X);y0=Math.min(y0,Y);y1=Math.max(y1,Y)}
    if(x1-x0>w*.6)return;const d=Math.hypot(Math.max(x0-x,x-x1,0),Math.max(y0-y,y-y1,0));if(d>wide)return;b.getCenter(pv).applyMatrix4(M);const far=pv.distanceTo(P.cam.position);if(far>wall+4)return;const s=d*40+Math.sqrt((x1-x0)*(y1-y0));if(s<bs){bs=s;best={n,at:pv.clone()}}};
  for(const[o,n]of l){if(!n||n.place)continue;const g=o.geometry;g.boundingBox||g.computeBoundingBox();if(!o.isInstancedMesh)near(o,g.boundingBox,o.matrixWorld,n);else for(let i=0;i<o.count;i++){o.getMatrixAt(i,pm);near(o,g.boundingBox,pm.premultiply(o.matrixWorld),n)}}
  return best||hit}
function tap(x,y){const q=whoAt(x,y,16);if(!q){popped=null;return null}const[t,r]=calling(q.n,T);pop.innerHTML='';pop.append(mk('span','',t),mk('small','',r));open=()=>{open=null;popped=null;pane.over=t;if(pane.narrow)openMean(false);drawCard(pane,[t,r])};popped={w:together(q.n,T),off:q.n.o.worldToLocal(q.at.clone()),o:q.n.o,i:Math.floor(T),t};pop.style.width='';return t}
function popping(now){if(popped){popped.left=(popped.left??3200)-Math.min(250,now-(popped.was??now));popped.was=now} // a slow frame uses up no more than a quarter second of it
 const k=!popped||popped.i!==Math.floor(T)?0:Math.min(1,popped.left/450);if(k<=0){popped=null;pop.style.opacity=0;pop.style.pointerEvents='none';pop.tabIndex=-1;ring(null,0);return}
  pv.copy(popped.off);popped.o.localToWorld(pv).project(pane.cam);if(pv.z>=1){popped=null;return}const a=pop.offsetWidth,b=pop.offsetHeight,x=clamp((pv.x+1)/2*W-a/2,6,W-a-6),y=clamp((1-pv.y)/2*Hh-b-26,6,Hh-b-6);pop.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;pop.style.opacity=k;pop.style.pointerEvents='auto';pop.tabIndex=0;ring(popped.w,k)}
pane.el.addEventListener('pointerdown',e=>{fingers=e.isPrimary?1:2;down=e.button?null:{x:e.clientX,y:e.clientY,s:e.timeStamp,f:pane.follow,to:pane.to}},true);
pane.el.addEventListener('pointerup',e=>{const d=down;down=null;if(!d||fingers>1||e.target.closest('.lab,.card,.mean')||e.timeStamp-d.s>500||Math.hypot(e.clientX-d.x,e.clientY-d.y)>(e.pointerType==='mouse'?6:12))return;pane.follow=d.f;pane.to=d.to;const r=pane.el.getBoundingClientRect();tap(e.clientX-r.left,e.clientY-r.top)},true);

/* ── layout ── */
function layout(){const s=$('#stage'),P=pane;W=s.clientWidth;Hh=s.clientHeight;gl.setPixelRatio(dpr);gl.setSize(W,Hh,false);P.asp=W/Hh;P.cam.aspect=P.asp;P.narrow=W<700;if(mopen===null)openMean(W>=1100&&Hh>=480);if(P.shut===null&&P.narrow)P.shut=true;if(P.d){aim(P,true);drawCard(P)}}
addEventListener('resize',layout);

/* ── at the same time: what each one is doing now ── */
const AT=BEATS.map(b=>b.id),mean=mk('div','mean'),mbtn=mk('button','mbtn','At the same time'),mlist=mk('div','mlist');mean.append(mbtn,mlist);pane.el.append(mean);['pointerdown','wheel'].forEach(k=>mean.addEventListener(k,e=>e.stopPropagation()));
const rows=PIECES.map(([n,l])=>{const e=mk('button','row');mlist.append(e);return {n,e,l:l.map(q=>[AT.indexOf(q[0]),...q.slice(1)])}});let mopen=null;
function openMean(v){mopen=v;mean.classList.toggle('open',v);mbtn.setAttribute('aria-expanded',v);if(v&&pane.narrow&&!pane.shut){pane.shut=true;drawCard(pane)}}
mbtn.onclick=()=>openMean(!mopen);
function meanwhile(i){let any=false;rows.forEach(o=>{const q=o.l.filter(x=>x[0]<=i).at(-1),on=!!q&&!!q[1];o.e.style.display=on?'':'none';if(!on)return;any=true;o.e.innerHTML=`<b>${o.n}</b><span>${q[1]}</span>`;o.e.classList.toggle('new',q[0]===i);o.e.onclick=()=>{if(pane.narrow)openMean(false);pane.shut=false;focus(pane,q[2],o.n+': '+q[1],q[3])}});mean.style.display=any?'':'none'}

/* ── the clock and the bar ── */
const dayAt=t=>{const i=Math.min(Math.floor(t),N-1),b=BEATS[i],pv=i?BEATS[i-1]:null;if(b.day==null)return null;if(!pv||pv.day==null)return b.day;return Math.round(lerp(pv.day,b.day,ss(0,.3,t-i)))};
const tr=$('#track'),head=mk('div');head.id='head';const X=i=>(i+.5)/N*100;
// a dot for each scene: told in 4-11, told in 12-22, or told in both
const kind=b=>{const c=b.r.filter(r=>r.startsWith('Revelation')).map(r=>+r.match(/ (\d+):/)[1]),x=c.some(n=>n<12),y=c.some(n=>n>11);return x&&y?'ab':x?'a':y?'b':'ab'};
BEATS.forEach((b,i)=>{const d=mk('i',kind(b));d.style.left=X(i)+'%';d.dataset.i=i;tr.append(d)});
{let s=0;for(let i=1;i<=N;i++)if(i===N||BEATS[i].phase!==BEATS[s].phase){const [n,c]=PHASES[BEATS[s].phase],e=mk('div','ph',(i-s)/N>.07?n:'');e.title=n;e.style.cssText=`left:${s/N*100}%;width:calc(${(i-s)/N*100}% - 1px);background:${c}`;tr.append(e);s=i}}tr.append(head);
const days=$('#days');{const w=mk('div','wrap');SPANS.forEach(row=>{const d=mk('div');row.forEach(([n,f,l,t,r,side])=>{const b=mk('button','bar',n);b.title=t;b.style.left=f/2550*100+'%';b.style.width=(l-f)/2550*100+'%';b.dataset.f=f;b.dataset.l=l;if(side){b.textContent='';b.append(mk('span','lft',n));b.setAttribute('aria-label',n)}b.onclick=()=>{const P=pane;P.shut=false;drawCard(P,[n+': '+t,r])};d.append(b)});w.append(d)});
  const d=mk('div');[[0,1260,'#e8612c'],[1260,1335,'#d0202c'],[1335,2550,'#77707f']].forEach(([f,l,c])=>{const e=mk('span','ph');e.style.cssText=`left:${f/25.5}%;width:${(l-f)/25.5}%;background:${c}`;d.append(e)});w.append(d);const n=mk('div','now');n.id='now';w.append(n);days.append(w)}
const step=(i,at=0)=>{i=clamp(i,0,N-1);talk=true;cur='';deaf=-1;snd.pause();const was=Math.floor(T);T=i+at;target=i+.985;running=true;if(was!==i||at===0)changed(true)};
let lastI=-1;
function changed(force){const i=Math.min(Math.floor(T),N-1);if(i===lastI&&!force){const P=pane,h=second();if(P.half!==h){P.half=h;if(BEATS[i].cam2&&P.follow&&!P.over&&!P.whole)aim(P)}return}const prev=lastI;lastI=i;if(i<N-1)shutUp=false;meanwhile(i);const sw=prev<0||sceneOf(prev)!==sceneOf(i);fill(pane,i);if(sw)aim(pane,true);const b=BEATS[i];tr.querySelectorAll('i').forEach(d=>d.classList.toggle('on',+d.dataset.i<=i));tr.setAttribute('aria-valuetext',b.t);tr.setAttribute('aria-valuemin',0);tr.setAttribute('aria-valuemax',N-1);tr.setAttribute('aria-valuenow',i)}
let wtxt='';function clock(){const i=Math.min(Math.floor(T),N-1),b=BEATS[i],d=dayAt(T),s=(d==null?`<b>${b.when}</b>`:`<b>Day ${d.toLocaleString('en-US')}</b>`)+`<span>${d==null?PHASES[b.phase][0]:b.when+' · '+PHASES[b.phase][0]}</span>`;if(s!==wtxt)$('#when').innerHTML=wtxt=s;head.style.left=(T/N*100)+'%';
  const n=$('#now');n.style.display=d==null?'none':'';if(d!=null){n.style.left=d/25.5+'%';days.querySelectorAll('.bar').forEach(e=>e.classList.toggle('on',d>=+e.dataset.f&&d<=+e.dataset.l))}}
/* ── George reads ── while he reads, the scene keeps his pace; muted, it runs on its own time */
const VO=window.__voice,snd=new Audio(),vbtn=$('#voice');snd.preload='auto';let von=true,talk=false,cur='',heard=-1,deaf=-1,url='',finding=false;try{von=localStorage.getItem('rev3d_voice')!=='off'}catch(e){}
const segs=i=>VO[BEATS[i].id],part=(i,f)=>segs(i).length>1&&f>=HALF?1:0,span=(i,j)=>segs(i).length>1?(j?[HALF+.004,.985]:[0,HALF-.004]):[0,.985];
const hush=()=>{talk=false;cur='';snd.pause()},ear=()=>{const v=von&&talk;vbtn.setAttribute('aria-label',von?'Mute George':'Unmute George');vbtn.title=von?'Mute George':'Unmute George';vbtn.classList.toggle('off',!von);$('#play').textContent=playing||v&&cur?'Pause':'Play'};
function read(i,j,f){cur=i+'-'+j;const b=atob(segs(i)[j][1]),u=new Uint8Array(b.length);for(let n=0;n<b.length;n++)u[n]=b.charCodeAt(n);if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(new Blob([u],{type:'audio/mpeg'}));const [x,y]=span(i,j),me=cur;snd.src=url;const at=clamp((f-x)/(y-x))*segs(i)[j][0];finding=at>.6;if(finding)snd.addEventListener('loadedmetadata',()=>{if(cur!==me)return;snd.addEventListener('seeked',()=>{finding=false},{once:true});snd.currentTime=at},{once:true}); // the clock waits until he has found his place
  snd.play().then(()=>{if(cur!==me)return;ear()},()=>{if(cur===me){deaf=i;cur='';ear()}})}
// the clock follows his voice; true while he has the scene
function follow(dt){const i=Math.min(Math.floor(T),N-1);if(!von||!talk||deaf===i)return false;const j=part(i,T-i);if(cur!==i+'-'+j){read(i,j,T-i);return true}const [x,y]=span(i,j),d=segs(i)[j][0];
  if(snd.ended){if(segs(i)[j+1]){T=i+span(i,j+1)[0];return true}heard=i;if(playing&&i<N-1)step(i+1);else{T=i+.985;hush();if(playing)setPlay(false);ear();if(i===N-1)closing()}return true}
  if(!finding&&snd.readyState>1&&!snd.seeking&&!snd.paused){const w=i+lerp(x,y,clamp(snd.currentTime/d)),q=T+dt*(y-x)/d;T=clamp(Math.abs(w-q)*d/(y-x)>.6?w:lerp(q,w,.08),i+x,i+y)}return true}
vbtn.onclick=()=>{von=!von;try{localStorage.setItem('rev3d_voice',von?'on':'off')}catch(e){}if(von){talk=playing||running;deaf=-1}else{const t=playing;hush();target=Math.floor(T)+.985;running=true;playing=t}ear()};
let drag=false;const scrub=e=>{const r=tr.getBoundingClientRect(),t=clamp((e.clientX-r.left)/r.width,0,.9999)*N;T=t;target=Math.floor(t)+.985;running=false;hush();changed()};
tr.addEventListener('pointerdown',e=>{drag=true;tr.setPointerCapture(e.pointerId);scrub(e)});tr.addEventListener('pointermove',e=>drag&&scrub(e));tr.addEventListener('pointerup',()=>{drag=false;running=true;talk=true;deaf=-1;ear()});tr.addEventListener('pointercancel',()=>{drag=false;running=true});
const setPlay=v=>{playing=v;if(v){talk=true;deaf=-1;const i=Math.floor(T);if(T>=N-.05&&heard===N-1)step(0);else if(von&&T-i>.9&&heard!==i)step(i)}else hush();ear()};
$('#next').onclick=()=>{setPlay(false);step(Math.floor(T)+1)};$('#prev').onclick=()=>{setPlay(false);step(Math.floor(T)-1)};$('#play').onclick=()=>{const on=playing||(von&&talk&&cur);setPlay(!on);running=!on||!von};
$('#view').onclick=()=>panes.forEach(P=>{P.whole=!P.whole;P.over=null;P.shut=P.whole;drawCard(P);aim(P)});
$('#names').onclick=e=>{names=!names;e.currentTarget.setAttribute('aria-pressed',names)};$('#dbtn').onclick=e=>{const o=days.classList.toggle('on');e.currentTarget.setAttribute('aria-pressed',o);layout()};
$('#help').onclick=()=>$('#about').showModal();$('#shut').onclick=()=>$('#about').close();
// the welcome: up while the file loads, and once on each device; Begin starts George
// the closing word, when the last scene is done: George reads it, unless he is muted
let shutUp=false;const bye=$('#close'),CL='Mark 13:35-37';{const c=mk('div','c');['left:14px;top:10px','right:14px;top:10px','left:14px;bottom:10px','right:14px;bottom:10px'].forEach(s=>{const i=mk('i','','✦');i.style.cssText=s;c.append(i)});const h=mk('h2','',CL.replace('-','–'));h.id='closet';
 const d=mk('div','do'),b=mk('button','','Begin again'),x=mk('button','','Close');b.id='again2';b.onclick=()=>{parted();step(0);setPlay(true)};x.onclick=()=>parted();d.append(b,x);c.append(h,mk('p','',KJV[CL].map(v=>v[1]).join(' ')),d);bye.append(c)}
function closing(){if(shutUp)return;shutUp=true;bye.hidden=false;if(von){cur='close';snd.src='data:audio/mpeg;base64,'+VO.close[0][1];snd.play().catch(()=>{})}}
function parted(){if(bye.hidden)return;bye.hidden=true;if(cur==='close'){snd.pause();cur=''}}
$('footer').addEventListener('click',parted,true);$('footer').addEventListener('pointerdown',parted,true);
// it opens on the whole world, and after a few seconds closes in on the first scene; whoever takes hold of it first keeps it
let opening=0,shutWas=null;const letBe=()=>{clearTimeout(opening);opening=0},opened=()=>{shutWas=pane.shut;pane.whole=pane.shut=true;drawCard(pane);aim(pane,true);opening=1;requestAnimationFrame(()=>requestAnimationFrame(()=>{if(hello.hidden)closeIn(4000)}))},
 closeIn=ms=>{if(!opening)return;clearTimeout(opening);opening=setTimeout(()=>{opening=0;if(!pane.whole)return;pane.whole=false;pane.shut=shutWas;pane.follow=true;drawCard(pane);aim(pane);if(pane.to)pane.to.d=3200},ms)};
for(const t of['pointerdown','wheel'])$('#stage').addEventListener(t,e=>{if(!e.target.closest('#hello'))letBe()},{capture:true,passive:true});$('#view').addEventListener('click',letBe,true);
const hello=$('#hello'),seen=()=>{if(hello.hidden)return;hello.hidden=true;try{localStorage.setItem('rev3d_seen','1')}catch(e){}};
$('#look').onclick=()=>{seen();closeIn(2500)};$('#begin').onclick=()=>{seen();closeIn(1200);if(!playing)$('#play').click()};$('#again').onclick=()=>{$('#about').close();hello.hidden=false;$('#begin').focus()};$('footer').addEventListener('click',()=>{seen();closeIn(1200)});
addEventListener('keydown',e=>{if($('#about').open||e.ctrlKey||e.metaKey)return;const k=e.key;if(!bye.hidden){if(k==='Escape')parted();return}if(!hello.hidden){if(k==='Escape'){seen();closeIn(2500)}return}if(k==='ArrowRight'||k==='PageDown')$('#next').click();else if(k==='ArrowLeft'||k==='PageUp')$('#prev').click();else if(k===' '&&e.target.tagName!=='BUTTON')$('#play').click();else if(k==='m'||k==='M')vbtn.click();else return;e.preventDefault()});

/* ── draw ── */
const tmp=V(0,0,0);let last=performance.now(),first=last,slow=0,lowest=0;
// where the figures and crowds stand on the screen, in squares of 12, so the names can keep off them
const SQ=12,ppl={g:new Uint8Array(1),c:1,r:1,n:0,at:''};let beings=null;const mx=new THREE.Matrix4(),q3=V(0,0,0);
function stand(P,w,h){const at=w+'x'+h+Math.floor(T*2+.001);if(ppl.at===at&&++ppl.n%10)return;ppl.at=at;ppl.c=Math.ceil(w/SQ);ppl.r=Math.ceil(h/SQ);if(ppl.g.length!==ppl.c*ppl.r)ppl.g=new Uint8Array(ppl.c*ppl.r);else ppl.g.fill(0);
  if(!beings){beings=[];scene.traverse(o=>{if(o.isMesh&&[].concat(o.material).some(m=>m.userData.who)){o.geometry.computeBoundingBox();beings.push(o)}})}
  const fill=(x0,y0,x1,y1)=>{if(x1<0||y1<0||x0>w||y0>h)return;const a=clamp(x0/SQ|0,0,ppl.c-1),b=clamp(x1/SQ|0,0,ppl.c-1),d=clamp(y1/SQ|0,0,ppl.r-1);for(let y=clamp(y0/SQ|0,0,ppl.r-1);y<=d;y++)ppl.g.fill(1,y*ppl.c+a,y*ppl.c+b+1)};
  const box=(b,M)=>{let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(let i=0;i<8;i++){q3.set(i&1?b.max.x:b.min.x,i&2?b.max.y:b.min.y,i&4?b.max.z:b.min.z).applyMatrix4(M).project(P.cam);if(q3.z>=1)return;const x=(q3.x+1)/2*w,y=(1-q3.y)/2*h;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}const k=(x1-x0)*.16;fill(x0+k,y0+(y1-y0)*.05,x1-k,y1)};
  beings.forEach(o=>{for(let p=o;p;p=p.parent)if(!p.visible)return;const b=o.geometry.boundingBox;if(!o.isInstancedMesh)return box(b,o.matrixWorld);const s=Math.max(1,Math.ceil(o.count/160));for(let i=0;i<o.count;i+=s){o.getMatrixAt(i,mx);if(Math.abs(mx.elements[5])<.02)continue;box(b,mx.premultiply(o.matrixWorld))}})}
const covers=(x,y,o)=>{const a=clamp((x+3)/SQ|0,0,ppl.c-1),b=clamp((x+o.w-3)/SQ|0,0,ppl.c-1),d=clamp((y+o.h-3)/SQ|0,0,ppl.r-1);let n=0,k=0;for(let j=clamp((y+3)/SQ|0,0,ppl.r-1);j<=d;j++)for(let i=a;i<=b;i++){k++;n+=ppl.g[j*ppl.c+i]}return n/k};
function labels(P){const w=W,h=Hh,world=sceneOf(T)==='world',used=[];const cr=P.card.getBoundingClientRect(),pr=P.el.getBoundingClientRect(),c=[cr.left-pr.left-4,cr.top-pr.top-4,cr.right-pr.left+4,cr.bottom-pr.top+4],mr=mean.getBoundingClientRect(),m=[mr.left-pr.left-4,mr.top-pr.top-4,mr.right-pr.left+4,mr.bottom-pr.top+4];
  // each name looks for an open spot near what it names, clear of the figures, the other names and the cards; a thin line joins them
  const hd=P.head.getBoundingClientRect(),keep=[c,m,[hd.left-pr.left-4,hd.top-pr.top-4,hd.right-pr.left+4,hd.bottom-pr.top+4]],live=[],bodies=[];
  P.items.forEach(o=>{const v=o.l||o.v||A.pos[o.a];let ok=!!v&&(o.l?P.whole&&!P.over&&world&&T<AT.indexOf('newearth'):!(P.whole&&!P.over&&world))&&(!o.v||(names&&world&&T<BEATS.length-5))&&(!o.side||(o.side==='b')===second());
    if(ok){tmp.copy(v).project(P.cam);ok=tmp.z<1&&Math.abs(tmp.x)<1.05&&Math.abs(tmp.y)<1.05}o.ok=ok;if(!ok)return;
    if(!o.w){o.w=o.e.offsetWidth;o.h=o.e.offsetHeight}o.ax=(tmp.x+1)/2*w;o.ay=(1-tmp.y)/2*h;o.b=0;
    if(o.a){tmp.copy(v);tmp.y-=4.6;tmp.project(P.cam);const b=o.b=clamp((1-tmp.y)/2*h-o.ay,16,h*.32);bodies.push([o.ax-b*.32,o.ay-2,o.ax+b*.32,o.ay+b])}live.push(o)});
  stand(P,w,h);
  const over=(x,y,o,q)=>Math.max(0,Math.min(x+o.w,q[2])-Math.max(x,q[0]))*Math.max(0,Math.min(y+o.h,q[3])-Math.max(y,q[1]));
  live.forEach(o=>{const s=o.w/2+16,k=o.v?[[0,0]]:[],L=o.w/2+o.b*.32+12;if(!o.v){for(const d of[12,40,70,102,136,172,215,260,320,-60,-110,-170])for(const e of[0,-s,s,-s*2,s*2,-s*3,s*3])k.push([e,d]);k.push([-L,-o.b*.5],[L,-o.b*.5],[0,-o.b-o.h-10],[-s,-o.b-o.h-10],[s,-o.b-o.h-10],[-L-60,0],[L+60,0])}
    let best=null,bc=1e9;k.forEach(([dx,dy],n)=>{const x=clamp(o.ax+dx-o.w/2,6,w-o.w-6),y=clamp(o.ay-dy-o.h,6,h-o.h-6);if(keep.some(q=>over(x,y,o,q))||used.some(q=>over(x-3,y-3,{w:o.w+6,h:o.h+6},q)))return;
      let q=Math.hypot(x+o.w/2-o.ax,(y+o.h-o.ay)*1.1)-(o.at===n?45:0);bodies.forEach(b=>q+=over(x,y,o,b)/(o.w*o.h)*300);q+=covers(x,y,o)*330;if(q<bc){bc=q;best=[x,y,n]}});
    if(!best){o.ok=false;return}const[x,y,n]=best;o.at=n;o.cov=covers(x,y,o);used.push([x,y,x+o.w,y+o.h]);if(o.x==null||still){o.x=x;o.y=y}else{o.x+=(x-o.x)*.16;o.y+=(y-o.y)*.16}
    o.e.style.transform=`translate(${o.x.toFixed(1)}px,${o.y.toFixed(1)}px)`;
    if(o.s){const X=clamp(o.ax,o.x+8,o.x+o.w-8),Y=clamp(o.ay,o.y,o.y+o.h),dx=o.ax-X,dy=o.ay-Y,l=Math.hypot(dx,dy);o.line=l>7;o.s.style.transform=`translate(${X.toFixed(1)}px,${Y.toFixed(1)}px) rotate(${Math.atan2(dy,dx).toFixed(3)}rad)`;o.s.style.width=l.toFixed(1)+'px'}});
  P.items.forEach(o=>{const ok=o.ok;if(!ok)o.x=null;o.e.style.opacity=ok?1:0;if(o.s)o.s.style.opacity=ok&&o.line?1:0;o.e.style.pointerEvents=ok&&!o.v?'auto':'none';o.e.tabIndex=ok&&!o.v?0:-1})}
// what shines of itself (Christ, the lamps, the mark) is made brighter than white, so that it glows
let bright=null,was=-1;const hold=/[?&#]light=1/.test(location.href);if(/[?&#]light=0/.test(location.href))LIT.value=0;
function glare(on){if(!bright){bright=new Set();scene.traverse(o=>{if(o.isMesh)[].concat(o.material).forEach(m=>{if(m.toneMapped===false&&m.isMeshBasicMaterial)bright.add(m)});})}if(on===was)return;const k=on?2.2:was===1?1/2.2:1;was=on;bright.forEach(m=>m.color.multiplyScalar(k));}
function frame(now){requestAnimationFrame(frame);const dt=Math.min(Math.max(now-last,0)/1000,.1);slow=slow*.95+Math.min(now-last,200)*.05;last=now;if(slow>48&&now-first>4000){if(dpr>1){dpr=1;slow=20;layout()}else if(LIT.value&&!hold){LIT.value=0;slow=20}else if(lowest<1){lowest=1;slow=20;shadows(false)}}
  if(running&&!drag&&!follow(dt)){const pl=halves(BEATS[Math.floor(T)]),sp=1/((playing?15:9)+(pl?5:0));if(T<target)T=Math.min(target,T+dt*sp);else if(playing){if(Math.floor(T)<N-1)step(Math.floor(T)+1);else{setPlay(false);closing()}}else if(!shutUp&&!von&&T>=N-.016)closing()}
  changed();clock();popping(now);const time=window.__t??now/1000;
  const near=Math.round(T);$('#fade').style.opacity=near>0&&near<N&&sceneOf(near-.5)!==sceneOf(near+.01)?1-ss(0,.07,Math.abs(T-near)):0;
  {const P=pane,w=W,h=Hh;if(P.to){const t=clamp((now-P.to.s)/(P.to.d||1700)),e=t*t*t*(t*(6*t-15)+10);P.cam.position.lerpVectors(P.to.p0,P.to.p,e);P.ctl.target.lerpVectors(P.to.t0,P.to.t,e);if(t>=1)P.to=null}
    P.ctl.autoRotate=P.follow&&!still&&!P.over;P.ctl.autoRotateSpeed=.3*Math.cos((now-(P.born||0))*.00012);P.ctl.update();
    const sh=!P.d||P.card.classList.contains('shut');let ox=0,oy=0;if(!sh){if(P.narrow)oy=Math.min(P.card.offsetHeight,h*.6)*.45;else ox=-Math.min(P.card.offsetWidth,w*.5)*.42}if(mopen&&!P.narrow)ox+=mean.offsetWidth*.42;P.ox=lerp(P.ox??ox,ox,.12);P.oy=lerp(P.oy??oy,oy,.12);P.cam.setViewOffset(w,h,P.ox,P.oy,w,h);
    update(T,time,h*dpr/(2*Math.tan(21*Math.PI/180)));gl.setViewport(0,0,w,h);gl.setScissor(0,0,w,h);glare(LIT.value);if(LIT.value)light(gl,scene,P.cam,w,h,dpr);else gl.render(scene,P.cam);labels(P)}}
window.__rev={tap,whoAt,named,pop,bump:on=>scene.traverse(o=>o.isMesh&&[].concat(o.material).forEach(m=>{if(m.bumpMap){m.userData.bs??=m.bumpScale;m.bumpScale=on?m.userData.bs:0}})),looks,LIT,RIMK,A,covers,go:(i,p=.7)=>{letBe();if(pane.whole){pane.whole=false;pane.shut=shutWas;pane.beat=-1;lastI=-1}setPlay(false);step(i,p);running=false;hush();ear()},snd,get cur(){return cur},N,ids:BEATS.map(b=>b.id),get T(){return T},panes,snap:()=>panes.forEach(P=>aim(P,true))};
$('#load').remove();$('#begin').disabled=false;$('#begin').textContent='Begin';talk=false;ear();layout();changed(true);opened();requestAnimationFrame(frame);
