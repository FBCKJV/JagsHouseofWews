import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {THREE,V,clamp,ss,lerp} from './kit.js';
import {BEATS,PHASES,SPANS} from './beats.js';
import {scene,update,sceneOf,shadows,A,PLACES} from './world.js';
const KJV=__KJV__,$=s=>document.querySelector(s),N=BEATS.length,LASTA=BEATS.findLastIndex(b=>b.a);
const mk=(t,c,h)=>{const e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e};
const gl=new THREE.WebGLRenderer({canvas:$('#gl'),antialias:true,powerPreference:'high-performance'});gl.setScissorTest(true);gl.toneMapping=THREE.ACESFilmicToneMapping;gl.toneMappingExposure=1.12;gl.shadowMap.enabled=true;gl.shadowMap.type=THREE.PCFSoftShadowMap;
{const g=new THREE.PMREMGenerator(gl);scene.environment=g.fromScene(new RoomEnvironment(),.04).texture;g.dispose()}
const PLAYS=/^w[1-7]$/; // a trumpet first, then its vial
// where the accounts meet: one scene holding both
BEATS.forEach(b=>{const j=b.j;if(!j)return;j.r??=null;j.spots=[...b.a.spots.map(s=>[...s,'a']),...b.b.spots.filter(s=>!b.a.spots.some(q=>q[1]===s[1]&&(q[2]===s[2]||!PLAYS.test(b.id)))).map(s=>[...s,'b'])]});

let T=.0,target=.96,playing=false,running=true,mode='ab',names=false,dpr=Math.min(devicePixelRatio||1,2),W=1,Hh=1;
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
const verse=r=>`<div class="ref">${r}</div>`+KJV[r].map(([n,t])=>`<p><sup>${n}</sup>${t}</p>`).join('');
const nice=s=>s.replace(/'/g,'’').replace(/(^|[\s(])"/g,'$1“').replace(/"/g,'”');

/* ── panes ── */
const HEAD={a:'<b>Revelation 4–11</b><span>The first account</span>',b:'<b>Revelation 12–22</b><span>The second account</span>',ab:'<b>Revelation 4–11 <i>and</i> 12–22</b><span>Here the two accounts meet</span>'};
const panes=['a','b','ab'].map(k=>{const el=$('.p'+k),cam=new THREE.PerspectiveCamera(42,1,.1,900),ctl=new OrbitControls(cam,el);ctl.enableDamping=true;ctl.dampingFactor=.08;ctl.minDistance=2.5;ctl.maxDistance=190;ctl.maxPolarAngle=Math.PI*.62;
  const head=mk('div','head',HEAD[k]),card=mk('div','card'),labs=mk('div');el.append(labs,head,card);
  const P={k,el,cam,ctl,card,labs,items:[],follow:true,on:true,shut:null,beat:-1,to:null,sc:''};card.addEventListener('pointerdown',e=>e.stopPropagation());card.addEventListener('wheel',e=>e.stopPropagation());ctl.addEventListener('start',()=>{P.follow=false;P.to=null});return P});
function fill(P,i){const b=BEATS[i],d=(P.k==='ab'?b.j:b[P.k])||b.b;P.beat=i;P.d=d;P.labs.textContent='';P.items=[];
  d.spots.forEach(([t,a,r,side])=>{const e=mk('button','lab',t);e.addEventListener('pointerdown',x=>x.stopPropagation());e.onclick=()=>focus(P,a,t,r);P.labs.append(e);if(side)e.classList.add('of-'+side);P.items.push({e,a,side:side&&PLAYS.test(b.id)&&b.a.spots.length?side:null})});
  PLACES.forEach(([t,v])=>{const e=mk('div','lab place',t);P.labs.append(e);P.items.push({e,v})});P.follow=true;P.whole=false;P.over=null;drawCard(P);aim(P)}
const said=t=>`<div class="say"><small>From the study</small>${nice(t)}</div>`;
// one passage list when both accounts tell the same thing, otherwise a column for each
function both(b){const j=b.j;if(j.r&&b.a.r.every(r=>j.r.includes(r))&&b.b.r.every(r=>j.r.includes(r)))return `<div class="one">${j.r.map(verse).join('')}${[...new Set([b.a.say,b.b.say])].map(said).join('')}</div>`;
  return ['a','b'].map(k=>`<div class="col ${k}"><h3>${k==='a'?'Revelation 4–11':'Revelation 12–22'}</h3>${b[k].r.map(verse).join('')}${said(b[k].say)}</div>`).join('')}
function drawCard(P,spot){const d=P.d,c=P.card,jb=BEATS.find(b=>b.j===d);c.className='card'+(P.shut?' shut':'');c.innerHTML='';const bar=mk('div','bar'),h=mk('h2','',spot?spot[0]:d.t),x=mk('button','',spot?'Back to scene':P.shut?'Read':'Hide');bar.append(h,x);
  x.onclick=()=>{if(spot){P.over=null;P.follow=true;drawCard(P);aim(P)}else{P.shut=!P.shut;drawCard(P);aim(P)}};
  c.append(bar,mk('div','body'+(!spot&&jb?' both':''),spot?verse(spot[1]):jb?both(jb):d.r.map(verse).join('')+said(d.say)));if(spot)c.classList.remove('shut');c.scrollTop=0}
const fit=P=>Math.pow(Math.max(1,1.3/P.asp),.78);
function aim(P,snap){const [p,t]=P.d.cam,t3=V(...t),q=V(...p).sub(t3).multiplyScalar(fit(P)*(P.k==='ab'&&PLAYS.test(BEATS[P.beat]?.id)?1.2:1)).add(t3);if(P.k==='ab'&&PLAYS.test(BEATS[P.beat]?.id)){t3.y+=8;q.y+=3}if(P.whole){t3.set(0,20,-2);q.set(6,40,112).sub(t3).multiplyScalar(fit(P)).add(t3)}go(P,q,t3,snap)}
function go(P,p,t,snap){if(snap||still){P.cam.position.copy(p);P.ctl.target.copy(t);P.to=null}else P.to={p0:P.cam.position.clone(),t0:P.ctl.target.clone(),p,t,s:performance.now()}}
function focus(P,a,t,r){const at=A.pos[a];if(!at)return;P.over=a;drawCard(P,[t,r]);const far=at.length()>100;if(!far){const d=P.cam.position.clone().sub(at),D=clamp(d.length()*.5,7,26)*Math.min(fit(P),1.5);d.normalize();d.y=Math.max(d.y,.22);go(P,at.clone().add(d.normalize().multiplyScalar(D)),at.clone().add(V(0,-1.6,0)))}else go(P,V(at.x*-.12,9,48),at.clone().multiplyScalar(.7));P.follow=true}

/* ── layout ── */
let shown='',meet=-9e9;
function layout(){const s=$('#stage');W=s.clientWidth;Hh=s.clientHeight;gl.setPixelRatio(dpr);gl.setSize(W,Hh,false);const i=Math.floor(T),one=mode==='ab'&&!!BEATS[i].j,two=mode==='ab'&&i<=LASTA&&!one,tall=W/Hh<1.05,was=shown;shown=one?'j':two?'ab':(mode==='a'&&i<=LASTA?'a':'b');if(one&&was==='ab'&&!still)meet=performance.now();s.classList.toggle('duo',two);
  panes.forEach((P,j)=>{P.on=P.k==='ab'?one:shown.includes(P.k);P.el.style.display=P.on?'':'none';if(!P.on)return;let x=0,y=0,w=W,h=Hh;if(two)tall?(h=Hh/2,y=j*h):(w=W/2,x=j*w);P.r=[x,y,w,h];Object.assign(P.el.style,{left:x+'px',top:y+'px',width:w+'px',height:h+'px'});P.asp=w/h;P.cam.aspect=P.asp;
    if(P.shut===null&&(two||one)&&(tall||w<520))P.shut=true;P.narrow=w<700;if(P.d)aim(P,true);if(P.d)drawCard(P)});
  document.querySelectorAll('[data-m]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.m===mode))}
addEventListener('resize',layout);

/* ── the clock and the bar ── */
const dayAt=t=>{const i=Math.min(Math.floor(t),N-1),b=BEATS[i],pv=i?BEATS[i-1]:null;if(b.day==null)return null;if(!pv||pv.day==null)return b.day;return Math.round(lerp(pv.day,b.day,ss(0,.3,t-i)))};
const tr=$('#track'),head=mk('div');head.id='head';const X=i=>(i+.5)/N*100;
const Y=(k,i)=>BEATS[i].j?(k==='a'?22:30):k==='a'?12:40;
{const line=(k,l)=>`<polyline class="${k}" points="${BEATS.slice(0,l+1).map((b,i)=>X(i)*10+','+Y(k,i)).join(' ')}"/>`,e=mk('div','lines',`<svg viewBox="0 0 1000 52" preserveAspectRatio="none">${line('a',LASTA)+line('b',N-1)}</svg>`);tr.append(e)}
['a','b'].forEach(k=>BEATS.forEach((b,i)=>{if(b[k]){const d=mk('i',k);d.style.cssText=`left:${X(i)}%;top:${Y(k,i)}px`;d.dataset.i=i;tr.append(d)}}));
{let s=0;for(let i=1;i<=N;i++)if(i===N||BEATS[i].phase!==BEATS[s].phase){const [n,c]=PHASES[BEATS[s].phase],e=mk('div','ph',(i-s)/N>.07?n:'');e.title=n;e.style.cssText=`left:${s/N*100}%;width:calc(${(i-s)/N*100}% - 1px);background:${c}`;tr.append(e);s=i}}tr.append(head);
const days=$('#days');{const w=mk('div','wrap');SPANS.forEach(([n,f,l,t,r])=>{const d=mk('div'),b=mk('button','bar',n);b.title=t;b.style.left=f/2550*100+'%';b.style.width=(l-f)/2550*100+'%';b.dataset.f=f;b.dataset.l=l;b.onclick=()=>{const P=panes.find(p=>p.on);P.shut=false;drawCard(P,[n+': '+t,r])};d.append(b);w.append(d)});
  const d=mk('div');[[0,1260,'#e8612c'],[1260,1335,'#d0202c'],[1335,2550,'#77707f']].forEach(([f,l,c])=>{const e=mk('span','ph');e.style.cssText=`left:${f/25.5}%;width:${(l-f)/25.5}%;background:${c}`;d.append(e)});w.append(d);const n=mk('div','now');n.id='now';w.append(n);days.append(w)}
const step=(i,at=0)=>{i=clamp(i,0,N-1);const was=Math.floor(T);T=i+at;target=i+.985;running=true;if(was!==i||at===0)changed(true)};
let lastI=-1;
function changed(force){const i=Math.min(Math.floor(T),N-1);if(i===lastI&&!force)return;const prev=lastI;lastI=i;const want=mode==='ab'&&BEATS[i].j?'j':mode==='ab'&&i<=LASTA?'ab':(mode==='a'&&i<=LASTA?'a':'b');const sw=prev<0||sceneOf(prev)!==sceneOf(i);panes.forEach(P=>{P.d=(P.k==='ab'?BEATS[i].j:BEATS[i][P.k])||BEATS[i].b});if(want!==shown)layout();
  panes.forEach(P=>{if(P.asp==null)P.asp=1.5;const o=P.on;fill(P,i);if(sw||!o)aim(P,true)});const b=BEATS[i];tr.querySelectorAll('i').forEach(d=>d.classList.toggle('on',+d.dataset.i<=i));tr.setAttribute('aria-valuetext',b.b.t);tr.setAttribute('aria-valuemin',0);tr.setAttribute('aria-valuemax',N-1);tr.setAttribute('aria-valuenow',i)}
let wtxt='';function clock(){const i=Math.min(Math.floor(T),N-1),b=BEATS[i],d=dayAt(T),s=(d==null?`<b>${b.when}</b>`:`<b>Day ${d.toLocaleString('en-US')}</b>`)+`<span>${d==null?PHASES[b.phase][0]:b.when+' · '+PHASES[b.phase][0]}</span>`;if(s!==wtxt)$('#when').innerHTML=wtxt=s;head.style.left=(T/N*100)+'%';
  const n=$('#now');n.style.display=d==null?'none':'';if(d!=null){n.style.left=d/25.5+'%';days.querySelectorAll('.bar').forEach(e=>e.classList.toggle('on',d>=+e.dataset.f&&d<=+e.dataset.l))}}
let drag=false;const scrub=e=>{const r=tr.getBoundingClientRect(),t=clamp((e.clientX-r.left)/r.width,0,.9999)*N;T=t;target=Math.floor(t)+.985;running=false;changed()};
tr.addEventListener('pointerdown',e=>{drag=true;tr.setPointerCapture(e.pointerId);scrub(e)});tr.addEventListener('pointermove',e=>drag&&scrub(e));tr.addEventListener('pointerup',()=>{drag=false;running=true});tr.addEventListener('pointercancel',()=>{drag=false;running=true});
const setPlay=v=>{playing=v;$('#play').textContent=v?'Pause':'Play';if(v&&T>=N-.05)step(0)};
$('#next').onclick=()=>{setPlay(false);step(Math.floor(T)+1)};$('#prev').onclick=()=>{setPlay(false);step(Math.floor(T)-1)};$('#play').onclick=()=>{setPlay(!playing);running=true};
$('#view').onclick=()=>panes.forEach(P=>{P.whole=!P.whole;P.over=null;drawCard(P);aim(P)});
$('#names').onclick=e=>{names=!names;e.currentTarget.setAttribute('aria-pressed',names)};$('#dbtn').onclick=e=>{const o=days.classList.toggle('on');e.currentTarget.setAttribute('aria-pressed',o);layout()};
document.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{mode=b.dataset.m;if(mode==='a'&&T>=LASTA+1)step(LASTA);panes.forEach(P=>P.shut=null);layout();changed(true)});
$('#help').onclick=()=>$('#about').showModal();$('#shut').onclick=()=>$('#about').close();
addEventListener('keydown',e=>{if($('#about').open||e.ctrlKey||e.metaKey)return;const k=e.key;if(k==='ArrowRight'||k==='PageDown')$('#next').click();else if(k==='ArrowLeft'||k==='PageUp')$('#prev').click();else if(k===' '&&e.target.tagName!=='BUTTON')$('#play').click();else return;e.preventDefault()});

/* ── draw ── */
const tmp=V(0,0,0);let last=performance.now(),slow=0,lowest=0;
function labels(P){const [, ,w,h]=P.r,world=sceneOf(T)==='world',used=[];const cr=P.card.getBoundingClientRect(),pr=P.el.getBoundingClientRect(),c=[cr.left-pr.left-4,cr.top-pr.top-4,cr.right-pr.left+4,cr.bottom-pr.top+4];
  P.items.forEach(o=>{const v=o.v||A.pos[o.a];let ok=!!v&&(!o.v||(names&&world&&T<BEATS.length-5))&&(!o.side||(o.side==='a')===(T%1<.485));if(ok){tmp.copy(v).project(P.cam);ok=tmp.z<1&&Math.abs(tmp.x)<1.05&&Math.abs(tmp.y)<1.05}
    if(ok){if(!o.w){o.w=o.e.offsetWidth;o.h=o.e.offsetHeight}let x=clamp((tmp.x+1)/2*w-o.w/2,6,w-o.w-6),y=clamp((1-tmp.y)/2*h-o.h-6,58,h-o.h-6);
      for(let n=0;n<6;n++){const q=used.find(u=>x<u[0]+u[2]+4&&x+o.w+4>u[0]&&y<u[1]+u[3]+3&&y+o.h+3>u[1]);if(!q)break;y=q[1]+q[3]+4}
      if(x<c[2]&&x+o.w>c[0]&&y<c[3]&&y+o.h>c[1])ok=false;else{used.push([x,y,o.w,o.h]);o.e.style.transform=`translate(${x|0}px,${y|0}px)`}}
    o.e.style.opacity=ok?1:0;o.e.style.pointerEvents=ok&&!o.v?'auto':'none';o.e.tabIndex=ok&&!o.v?0:-1})}
function frame(now){requestAnimationFrame(frame);const dt=Math.min(Math.max(now-last,0)/1000,.1);slow=slow*.95+(now-last)*.05;last=now;if(slow>48&&now>6000){if(dpr>1){dpr=1;slow=20;layout()}else if(lowest<1){lowest=1;slow=20;shadows(false)}}
  if(running&&!drag){const pl=shown==='j'&&PLAYS.test(BEATS[Math.floor(T)].id),sp=1/((playing?15:9)+(pl?5:0));if(T<target)T=Math.min(target,T+dt*sp);else if(playing){if(Math.floor(T)<N-1)step(Math.floor(T)+1);else setPlay(false)}}
  changed();clock();const time=window.__t??now/1000;
  const near=Math.round(T);$('#fade').style.opacity=near>0&&near<N&&sceneOf(near-.5)!==sceneOf(near+.01)?1-ss(0,.07,Math.abs(T-near)):0;
  // the two pictures run together: the joined one opens from the line between them
  const mt=clamp((now-meet)/1100),op=mt*mt*(3-2*mt),joining=shown==='j'&&mt<1;
  panes.forEach(P=>{if(!P.on&&!(joining&&P.k!=='ab'&&P.r))return;const [x,y,w,h]=P.r;if(P.to){const t=clamp((now-P.to.s)/1700),e=t*t*t*(t*(6*t-15)+10);P.cam.position.lerpVectors(P.to.p0,P.to.p,e);P.ctl.target.lerpVectors(P.to.t0,P.to.t,e);if(t>=1)P.to=null}
    P.ctl.autoRotate=P.follow&&!still&&!P.over;P.ctl.autoRotateSpeed=.22;P.ctl.update();
    const sh=!P.d||!P.on||P.card.classList.contains('shut');let ox=0,oy=0;if(!sh){if(P.narrow||P.k==='ab')oy=Math.min(P.card.offsetHeight,h*.6)*.45;else ox=-Math.min(P.card.offsetWidth,w*.5)*.42}P.ox=lerp(P.ox??ox,ox,.12);P.oy=lerp(P.oy??oy,oy,.12);P.cam.setViewOffset(w,h,P.ox,P.oy,w,h);
    update(T,P.k,time,h*dpr/(2*Math.tan(21*Math.PI/180)));gl.setViewport(x,Hh-y-h,w,h);
    if(P.k==='ab'&&joining){if(W/Hh<1.05)gl.setScissor(0,Hh/2*(1-op),W,Math.max(1,Hh*op));else gl.setScissor(W/2*(1-op),0,Math.max(1,W*op),Hh)}else gl.setScissor(x,Hh-y-h,w,h);
    gl.render(scene,P.cam);if(P.on)labels(P)})}
window.__rev={A,go:(i,p=.7)=>{setPlay(false);step(i,p);running=false},mode:m=>document.querySelector(`[data-m=${m}]`).click(),N,ids:BEATS.map(b=>b.id),get T(){return T},panes,get shown(){return shown},snap:()=>panes.forEach(P=>aim(P,true))};
layout();changed(true);panes.forEach(P=>aim(P,true));requestAnimationFrame(frame);
