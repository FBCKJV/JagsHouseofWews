// Shared pieces: maths, materials, figures, particles.
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {frames} from './models.js';
export const V=(x,y,z)=>new THREE.Vector3(x,y,z);
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const ss=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
export const lerp=(a,b,t)=>a+(b-a)*t;
let seed=7; export const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
export const C=c=>new THREE.Color(c);
// geometry with one flat vertex colour, moved into place
export function G(geo,color,{p=[0,0,0],r=[0,0,0],s=[1,1,1]}={}){
  let g=geo.index?geo.toNonIndexed():geo.clone(); g.deleteAttribute('uv');
  const m=new THREE.Matrix4().compose(V(...p),new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)),V(...s)); g.applyMatrix4(m);
  const c=C(color),n=g.attributes.position.count,a=new Float32Array(n*3); for(let i=0;i<n;i++){a[i*3]=c.r;a[i*3+1]=c.g;a[i*3+2]=c.b}
  g.setAttribute('color',new THREE.BufferAttribute(a,3)); return g; }
export const merge=a=>mergeGeometries(a);
export const cone=(r,h,n=7)=>new THREE.ConeGeometry(r,h,n), cyl=(a,b,h,n=8)=>new THREE.CylinderGeometry(a,b,h,n),
  sph=(r,a=8,b=6)=>new THREE.SphereGeometry(r,a,b), box=(x,y,z)=>new THREE.BoxGeometry(x,y,z);
export const lit=(o={})=>new THREE.MeshStandardMaterial({vertexColors:true,roughness:.82,...o});
export const glowMat=(o={})=>new THREE.MeshBasicMaterial({vertexColors:true,...o});
export const ANIM=[]; // things whose shape runs through frames: horses, eagles, the dragon's wings
const run=(m,g)=>{if(g.userData.frames)ANIM.push({m,f:g.userData.frames,s:g.userData.rate||15,o:rnd()*8});return m};
export const mesh=(g,m)=>run(new THREE.Mesh(g,m||lit()),g);
// a model, coloured (tint multiplies its own shading) and moved into place like G
export function M(name,tint,{p=[0,0,0],r=[0,0,0],s=[1,1,1]}={},f=0,flip){const g=frames(name,flip)[f].toNonIndexed();g.deleteAttribute('uv');if(tint){const c=C(tint),a=g.attributes.color;for(let i=0;i<a.count;i++)a.setXYZ(i,a.getX(i)*c.r,a.getY(i)*c.g,a.getZ(i)*c.b)}
  return g.applyMatrix4(new THREE.Matrix4().compose(V(...p),new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)),V(...s)))}
const lathe=(pts,n)=>new THREE.LatheGeometry(pts.map(p=>new THREE.Vector2(...p)),n);
const limb=(a,b,r0,r1,c,n=6)=>{const A=V(...a),B=V(...b),d=B.clone().sub(A),e=new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0,1,0),d.clone().normalize()));return G(new THREE.CylinderGeometry(r1,r0,d.length(),n),c,{p:A.add(B).multiplyScalar(.5).toArray(),r:[e.x,e.y,e.z]})};
const shade=(c,k)=>'#'+C(c).multiplyScalar(k).getHexString();
let glowTex; function gtex(){ if(glowTex) return glowTex; const c=document.createElement('canvas'); c.width=c.height=128; const x=c.getContext('2d'),g=x.createRadialGradient(64,64,0,64,64,64);
  g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.18,'rgba(255,255,255,.62)');g.addColorStop(.45,'rgba(255,255,255,.17)');g.addColorStop(1,'rgba(255,255,255,0)'); x.fillStyle=g;x.fillRect(0,0,128,128); return glowTex=new THREE.CanvasTexture(c)}
export function glow(color,size,op=1){const s=new THREE.Sprite(new THREE.SpriteMaterial({map:gtex(),color,transparent:true,opacity:op,blending:THREE.AdditiveBlending,depthWrite:false,fog:false}));s.scale.setScalar(size);s.userData.o=op;return s}
export function tube(pts,r,color,n=14){return G(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p=>V(...p))),n,r,6),color)}

// a robed figure .8 high: gown, sleeves, girdle, head and head covering. lo = for great crowds
const GOWN=[[0,0],[.205,0],[.185,.12],[.145,.3],[.112,.42],[.128,.52],[.118,.585],[.05,.63],[0,.64]];
export const personG=(robe='#d9cdb4',skin='#a97f5c',lo)=>{const veil=shade(robe,.8),a=[G(lathe(lo?[GOWN[1],GOWN[3],GOWN[5],GOWN[7]]:GOWN,lo?6:10),robe),G(sph(.078,lo?6:9,lo?4:7),skin,{p:[0,.7,.012]}),G(new THREE.SphereGeometry(.096,lo?6:9,lo?4:6,0,6.2832,0,1.9),veil,{p:[0,.705,-.018],r:[-.45,0,0],s:[1,1.05,1.05]})];
  if(!lo)a.push(G(cyl(.119,.117,.03,10),shade(robe,.55),{p:[0,.43,0]}),limb([-.115,.56,0],[-.13,.36,.08],.034,.052,robe),limb([.115,.56,0],[.13,.36,.08],.034,.052,robe));return merge(a)};
const tall=(robe,skin,hair)=>[G(lathe([[0,0],[.36,0],[.31,.3],[.235,.75],[.19,1.02],[.215,1.22],[.2,1.36],[.075,1.44],[0,1.46]],14),robe),G(cyl(.197,.2,.05,14),'#d9c27c',{p:[0,1.03,0]}),G(sph(.125,11,9),skin,{p:[0,1.6,.015],s:[.92,1.12,1]}),G(new THREE.SphereGeometry(.145,11,8,0,6.2832,0,1.95),hair,{p:[0,1.615,-.02],r:[-.5,0,0]}),...[-.24,-.1,.08,.22].map(x=>limb([x*.6,.98,.17],[x,.02,.3],.02,.014,shade(robe,.86),4))];
// horses gallop: eight frames. one mesh or a whole crowd shares them
export function horseG(h,rider,extra,lo){const n=lo?'horselo':'horse',f=Array.from({length:8},(_,k)=>{const a=[M(n,h,{},k)];const y=1.0+Math.sin(k/8*6.283)*.035;
  if(rider)a.push(G(personG(rider,'#a97f5c',lo),rider,{p:[0,y,-.05],s:[1.15,1.15,1.15]}),G(sph(.088,7,5),'#a97f5c',{p:[0,y+.81,-.03]}),limb([-.13,y+.2,0],[-.31,y-.35,.14],.045,.07,shade(rider,.8),5),limb([.13,y+.2,0],[.31,y-.35,.14],.045,.07,shade(rider,.8),5));
  if(extra)a.push(...extra.map(e=>e.clone()));return merge(a)});f[0].userData.frames=f;return f[0]}
const wingShape=(l,w)=>{const s=new THREE.Shape();s.moveTo(0,0);s.quadraticCurveTo(l*.5,w*1.1,l,w*.75);s.quadraticCurveTo(l*.8,w*.1,l*.62,-w*.35);s.quadraticCurveTo(l*.3,-w*.5,0,-w*.35);return new THREE.ShapeGeometry(s,3)};
export const thinWings=(l,w,color,y,z=0,tilt=.35)=>[G(wingShape(l,w),color,{p:[.05,y,z],r:[0,tilt,.2]}),G(wingShape(l,w),color,{p:[-.05,y,z],r:[0,Math.PI-tilt,-.2]})];
// feathered wings, one each side
export const wings=(l,w,color,y,z=0,tilt=.35,up=.25)=>[M('wing',color,{p:[.05,y,z],r:[0,tilt,up],s:[l,w*1.5,l]},0,true),(()=>{const g=M('wing',color,{p:[.05,y,z],r:[0,tilt,up],s:[l,w*1.5,l]},0,true);['position','normal'].forEach(k=>{const a=g.attributes[k];for(let i=0;i<a.count;i++)a.setX(i,-a.getX(i));for(let i=0;i<a.count;i+=3){const t=[a.getX(i),a.getY(i),a.getZ(i)];a.setXYZ(i,a.getX(i+1),a.getY(i+1),a.getZ(i+1));a.setXYZ(i+1,...t)}});return g})()];
export const angelG=(robe='#f4f0e2',tool)=>{const sk='#e0bd98',hold=tool==='trumpet'?[[.1,1.52,.42],[-.08,1.5,.3]]:tool==='vial'?[[.17,1.16,.42],[-.17,1.16,.42]]:tool==='sword'?[[.4,1.22,.26],[-.26,.92,.14]]:tool==='chain'?[[.3,1,.38],[-.26,.92,.14]]:[[.27,1.02,.24],[-.27,1.02,.24]];
  const a=[...tall(robe,sk,'#c9a066'),...wings(1.3,.95,'#ffffff',1.22,-.17)];hold.forEach((q,i)=>{const s=i?-1:1,e=[s*.29,1.12,.1];a.push(limb([s*.185,1.33,0],e,.06,.075,robe),limb(e,q,.075,.06,robe),G(sph(.05,6,5),sk,{p:q}))});
  if(tool==='trumpet')a.push(G(cyl(.022,.035,1.15,8),'#e8dcb8',{p:[0,1.62,.68],r:[Math.PI/2-.15,0,0]}),G(new THREE.CylinderGeometry(.2,.035,.32,14,1,true),'#e8dcb8',{p:[0,1.73,1.38],r:[Math.PI/2-.15,0,0]}));
  if(tool==='vial')a.push(G(lathe([[.02,0],[.1,.02],[.05,.08],[.2,.2],[.24,.34],[.2,.34],[.15,.2],[0,.14]],12),'#e8dcb8',{p:[0,1.12,.5],r:[.8,0,0]}));
  if(tool==='sword')a.push(G(box(.05,1.15,.1),'#dfe6f2',{p:[.46,1.84,.42],r:[.25,0,-.1]}),G(box(.08,.06,.34),'#c9a94e',{p:[.41,1.26,.28],r:[.25,0,-.1]}));
  if(tool==='chain')for(let i=0;i<9;i++)a.push(G(new THREE.TorusGeometry(.085,.026,5,9),'#777f8c',{p:[.3,.93-i*.115,.4],r:[0,i%2*1.57,0],s:[.8,1.15,.8]}));
  return merge(a)};
export const angelMat=()=>lit({side:THREE.DoubleSide,emissive:'#9a937d',emissiveIntensity:.5});
// many copies of one figure
export function crowd(geo,mat,places){const m=new THREE.InstancedMesh(geo,mat,places.length),d=new THREE.Object3D();
  places.forEach((p,i)=>{d.position.set(p[0],p[1],p[2]);d.rotation.set(0,p[3]||0,0);d.scale.setScalar(p[4]||1);d.updateMatrix();m.setMatrixAt(i,d.matrix)}); m.computeBoundingSphere();m.boundingSphere.radius+=2; m.userData.places=places; return run(m,geo)}
// billows of cloud that share one material
let puffT;const puffG=[];export function billow(list,color,op,src){if(!puffT){const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');for(let i=0;i<46;i++){const a=rnd()*6.283,d=Math.sqrt(rnd())*66,r=26+rnd()*34,px=128+Math.cos(a)*d*1.1,py=134+Math.sin(a)*d*.62,g=x.createRadialGradient(px,py-r*.25,0,px,py,r),v=255-Math.max(0,py-120)*.75|0;g.addColorStop(0,`rgba(${v},${v},${Math.min(255,v+6)},.34)`);g.addColorStop(1,`rgba(${v},${v},${Math.min(255,v+6)},0)`);x.fillStyle=g;x.fillRect(0,0,256,256)}puffT=new THREE.CanvasTexture(c);puffT.colorSpace=THREE.SRGBColorSpace}
  let mp=puffT;if(src){mp=new THREE.TextureLoader().load(src);mp.colorSpace=THREE.SRGBColorSpace;if(!puffG.length)for(let k=0;k<4;k++){const g=new THREE.Sprite().geometry.clone(),a=g.attributes.uv.data.array;for(let i=0;i<4;i++){a[i*5+3]=(a[i*5+3]+k%2)/2;a[i*5+4]=(a[i*5+4]+(k>>1))/2}puffG.push(g)}}
  const m=new THREE.SpriteMaterial({map:mp,color,transparent:true,opacity:op,depthWrite:false}),g=new THREE.Group();list.forEach(([x,y,z,s],i)=>{const q=new THREE.Sprite(m);if(src)q.geometry=puffG[i*7%4];q.position.set(x,y,z);q.scale.set(s*1.5,s,1);g.add(q)});g.material=m;return g}
// particles, a pure function of time, so scrubbing never breaks them
export function dust({n=300,at=[0,0,0],spread=[1,1,1],vel=[0,1,0],swirl=0,life=2,size=.4,color='#fff',color2,op=1,add=true,grow=0}){
  const g=new THREE.BufferGeometry(),p=new Float32Array(n*3),s=new Float32Array(n*4); for(let i=0;i<n*4;i++)s[i]=rnd();
  g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('s',new THREE.BufferAttribute(s,4));
  const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:add?THREE.AdditiveBlending:THREE.NormalBlending,
    uniforms:{t:{value:0},o:{value:op},spread:{value:V(...spread)},vel:{value:V(...vel)},life:{value:life},size:{value:size},sw:{value:swirl},gr:{value:grow},px:{value:600},c1:{value:C(color)},c2:{value:C(color2||color)}},
    vertexShader:`attribute vec4 s;uniform float t,life,size,sw,gr,px;uniform vec3 spread,vel;varying float a;varying float k;
      void main(){float f=fract(t/life*(.75+s.w*.5)+s.w*7.);k=f;vec3 p=spread*(s.xyz-.5)+vel*f*(.7+.6*s.x);float w=t*1.3+s.y*40.;p+=sw*vec3(sin(w),sin(w*.7)*.4,cos(w*.9));
      vec4 m=modelViewMatrix*vec4(p,1.);a=smoothstep(0.,.12,f)*(1.-smoothstep(.65,1.,f));gl_PointSize=min(56.,size*(.6+.8*s.z)*(1.+gr*f)*px/-m.z);gl_Position=projectionMatrix*m;}`,
    fragmentShader:`uniform vec3 c1,c2;uniform float o;varying float a,k;void main(){float d=length(gl_PointCoord-.5)*2.;float e=1.-smoothstep(.15,1.,d);gl_FragColor=vec4(mix(c1,c2,k),e*a*o*${add?'.42':'1.'});
      #include <colorspace_fragment>
      }`});
  const q=new THREE.Points(g,m);q.position.set(...at);q.frustumCulled=false;q.userData.o=op;q.userData.dust=true;return q}
export {THREE};
// The golden altar, measured on the author's sheet (2000 across, the front view's middle at 375.5, its foot at 945); one unit is 158 of its marks
export function altarG(){
  const K=158,X=170,Y=470,W=412,H=480,uv=(x,y)=>[(x-X)/W,1-(y-Y)/H],P=[],T=[],h=y=>(945-y)/K;
  const quad=(a,b,c,d,ta,tb,tc,td)=>{P.push(...a,...b,...c,...a,...c,...d);T.push(...ta,...tb,...tc,...ta,...tc,...td)};
  const turn=(x,z,i)=>i===0?[x,z]:i===1?[z,-x]:i===2?[-x,-z]:[-z,x];
  const band=(y0,w0,y1,w1,x=0,e=2)=>{for(let i=0;i<4;i++){const at=(s,w,y)=>{const [a,c]=turn(s*w/K,w/K,i);return [a,h(y),c]},t=(s,w,y)=>uv(375.5+s*(Math.min(w,197)-e),y);
    quad(at(-1,w1,y1),at(1,w1,y1),at(1,w0,y0),at(-1,w0,y0),t(-1,w1,y1-x),t(1,w1,y1-x),t(1,w0,y0+x),t(-1,w0,y0+x))}};
  [[479,197],[525,197],[530,190],[545,184],[558,174],[566,170],[573,170],[574,165],[866,165],[870,171],[884,180],[896,189],[901,200],[926,200]].reduce((a,b)=>(band(...a,...b),b));
  const flat=(y,w0,w1)=>{for(let i=0;i<4;i++){const at=(s,w)=>{const [a,c]=turn(s*w/K,w/K,i);return [a,h(y),c]};quad(at(-1,w1),at(1,w1),at(1,w0),at(-1,w0),uv(220,860),uv(236,860),uv(236,600),uv(220,600))}};
  flat(479,180,197); flat(492,0,182); // the crown stands round about the top
  for(let i=0;i<4;i++){const at=(s,y)=>{const [a,c]=turn(s*181/K,181/K,i);return [a,h(y),c]};quad(at(1,492),at(-1,492),at(-1,479),at(1,479),uv(236,620),uv(220,620),uv(220,600),uv(236,600))}
  const body=new THREE.BufferGeometry();body.setAttribute('position',new THREE.Float32BufferAttribute(P,3));body.setAttribute('uv',new THREE.Float32BufferAttribute(T,2));body.computeVertexNormals();
  const gold=(g,p=[0,0,0],r=[0,0,0])=>{g=g.index?g.toNonIndexed():g;g.applyMatrix4(new THREE.Matrix4().compose(V(...p),new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)),V(1,1,1)));const t=g.attributes.uv;for(let i=0;i<t.count;i++)t.setXY(i,...uv(218+22*Math.abs((t.getX(i)*4)%2-1),610+240*Math.abs((t.getY(i)*1.5)%2-1)));return g};
  const parts=[body];
  for(const x of[-1,1])for(const z of[-1,1]){
    const c=new THREE.CatmullRomCurve3([[118,486],[150,470],[176,444],[190,410],[194,378],[191,354]].map(([a,y])=>V(x*a/K,h(y),z*a/K))),n=16,m=10,g=new THREE.TubeGeometry(c,n,1,m),q=g.attributes.position;
    for(let i=0;i<=n;i++){const o=c.getPointAt(i/n),r=(25*Math.pow(1-i/n,.8)+1)/K;for(let j=0;j<=m;j++){const k=i*(m+1)+j;q.setXYZ(k,o.x+(q.getX(k)-o.x)*r,o.y+(q.getY(k)-o.y)*r,o.z+(q.getZ(k)-o.z)*r)}}
    g.computeVertexNormals();parts.push(gold(g),gold(new THREE.BoxGeometry(62/K,20/K,62/K),[x*169/K,h(935),z*169/K]));
    parts.push(gold(new THREE.TorusGeometry(21/K,6/K,8,18),[x*186/K,h(642),z*132/K]),gold(new THREE.SphereGeometry(16/K,14,10),[x*186/K,h(642),z*306/K]));
  }
  for(const x of[-1,1])parts.push(gold(new THREE.CylinderGeometry(11/K,11/K,600/K,12),[x*186/K,h(642),0],[Math.PI/2,0,0]));
  return mergeGeometries(parts);
}

// a palace of the holy city: rings measured on the author's sheet (models/city.py), with the sheet's own views on its four sides, and its porch and steps
export function palaceG(q){
  const P=[],T=[],uv=(j,x,y)=>[(j+.5+x/(2*q.half))/4,1-((1-y)/q.over+q.row)/3];
  const quad=(a,b,c,d,j,e)=>{const t=p=>uv(j,j===1?p[2]:j===2?-p[0]:p[0],p[1]);for(const p of[a,b,c,a,c,d]){P.push(...p);T.push(...t(p))}};
  const ring=([y,w,d])=>{const r=Math.min(w,d),c=y>=q.octo?r*.586:Math.min(.012,r*.5);return [[-w+c,d],[w-c,d],[w,d-c],[w,-d+c],[w-c,-d],[-w+c,-d],[-w,-d+c],[-w,d-c]].map(([x,z])=>[x,y,z])};
  const R=[[0,q.rings[0][1],q.rings[0][2]],...q.rings];
  for(let i=0;i<R.length-1;i++){const a=ring(R[i]),b=ring(R[i+1]);for(let k=0;k<8;k++){const m=(k+1)%8;quad(a[k],a[m],b[m],b[k],[0,0,1,2,2,2,1,0][k])}}
  // the porch: its front, its two sides, its roof, and the steps down from it
  const [px,pr,ps,pz,sz]=q.porch,bk=.02,z0=q.rings[0][2]*.8,ry=Math.min(pr*1.16,pr+.05);
  quad([-px,ps,pz],[px,ps,pz],[px,pr*.94,pz],[-px,pr*.94,pz],0);quad([-px,pr*.94,pz],[px,pr*.94,pz],[0,ry,pz],[0,ry,pz],0);
  quad([px,ps,pz],[px,ps,z0],[px,pr*.94,z0],[px,pr*.94,pz],1);quad([-px,ps,z0],[-px,ps,pz],[-px,pr*.94,pz],[-px,pr*.94,z0],1);
  quad([px,pr*.94,pz],[px,pr*.94,z0],[0,ry,z0],[0,ry,pz],1);quad([-px,pr*.94,z0],[-px,pr*.94,pz],[0,ry,pz],[0,ry,z0],1);
  const n=6;for(let i=0;i<n;i++){const y1=ps*(1-i/n),y0=ps*(1-(i+1)/n),a=lerp(pz,sz,i/n),b=lerp(pz,sz,(i+1)/n);quad([-px,y0,b],[px,y0,b],[px,y1,b],[-px,y1,b],0);quad([-px,y1,b],[px,y1,b],[px,y1,a],[-px,y1,a],0);quad([px,0,b],[px,0,a],[px,y1,a],[px,y1,b],1);quad([-px,0,a],[-px,0,b],[-px,y1,b],[-px,y1,a],1)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(T,2));g.computeVertexNormals();return g}
// a gate of one pearl, one unit high: its moulding swept about the arch, measured on the author's sheet
export function gateG(){
  const K=774,Pr=[[125,50],[133,54],[151,54],[155,62],[163,74],[178,81],[194,83],[210,81],[225,74],[233,62],[236,54],[250,54],[254,50]],L=[...Pr,...Pr.slice().reverse().map(([r,d])=>[r,-d])],st=[];
  for(let i=0;i<=4;i++)st.push([-1,0,lerp(0,520,i/4)]);for(let i=1;i<36;i++){const a=Math.PI*(1-i/36);st.push([Math.cos(a),Math.sin(a),520])}for(let i=0;i<=4;i++)st.push([1,0,lerp(520,0,i/4)]);
  const uv=(x,y)=>[(3+clamp((280+x)/560,.02,.98))/4,1-clamp((778-y)/780,0,1)/3],P=[],T=[],I=[],m=L.length;
  for(const[c,s,y]of st)for(const[r,d]of L){P.push(c*r/K,(y+s*r)/K,d/K);T.push(...uv(c*lerp(r,190,Math.abs(d)<56?.25:0),y+s*r))}
  for(let i=0;i<st.length-1;i++)for(let j=0;j<m;j++){const a=i*m+j,b=i*m+(j+1)%m;I.push(a,a+m,b,b,a+m,b+m)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(T,2));g.setIndex(I);g.computeVertexNormals();const parts=[g.toNonIndexed()];
  for(const s of[-1,1])for(const[w,h,d,y]of[[153,66,210,33],[142,34,190,82]]){const b=new THREE.BoxGeometry(w/K,h/K,d/K).toNonIndexed();b.translate(s*201/K,y/K,0);const p=b.attributes.position,t=b.attributes.uv;for(let i=0;i<p.count;i++)t.setXY(i,...uv(p.getX(i)*K*.97,p.getY(i)*K));parts.push(b)}
  return mergeGeometries(parts)}
// the tree of life, one unit high: the author's front and side views, cut out and crossed
export function crownG(){ // the tree of life seen from above and from beneath: two level rounds, each to be seen from its own side
  const P=[],T=[],N=[];for(const[y,r,o,u]of[[.74,.4,0,1],[.8,.27,0,1],[.47,.5,.5,-1]]){const v=(x,z)=>{P.push(x*r,y,z*r);T.push(o+(x*.98+1)/4,(1-z*.98*u)/2);N.push(x*.3,u,z*.3)};for(const[x,z]of u>0?[[-1,1],[1,1],[1,-1],[-1,1],[1,-1],[-1,-1]]:[[-1,1],[1,-1],[1,1],[-1,1],[-1,-1],[1,-1]])v(x,z)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(T,2));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));return g}
export function lifeG(){
  const P=[],T=[],N=[];[[0,0,650],[Math.PI/2,1,600],[Math.PI/4,0,-650],[-Math.PI/4,1,-600]].forEach(([a,j,w])=>{const h=w/532/2,c=Math.cos(a),s=Math.sin(a),v=(x,y)=>{P.push(x*h*c,y-.012,x*h*s);T.push((j+.5+x*.499)/2,y);N.push(x*h*c*.5,.85,x*h*s*.5)};for(const[x,y]of[[-1,0],[1,0],[1,1],[-1,0],[1,1],[-1,1]])v(x,y)});
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(T,2));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));return g}

// the mouth of the pit, one unit in radius: the author's top view laid over its own stones, and the throat going down (top = how high the stones stand, throat = [radius, height] at the bottom)
export function pitMouthG(q,top,throat){
  const N=q.rim.length,P=[],T=[],I=[],K=[1,1,.98,.93,.62,.5,.42,.3,-.5],C=(1/1.02)/2,rows=[];
  const down=[[.3,throat[0],throat[1]],[.4,.42,throat[1]*.55],[.5,.5,throat[1]*.2],[.585,.585,top*.55]];
  for(let j=0;j<N;j++){const a=j/N*6.2832,c=Math.cos(a),s=Math.sin(a);for(const[u,r,y]of down){P.push(r*c,y,r*s);T.push(.5+u*c*C,.5-u*s*C)}for(let i=0;i<9;i++){const r=lerp(.6,1,i/8)*q.rim[j];P.push(r*c,top*K[i]*(K[i]<0?1:.5+.62*q.h[j][i]),r*s);T.push(.5+r*c*C,.5-r*s*C)}}
  const M=13;for(let j=0;j<N;j++)for(let i=0;i<M-1;i++){const a=j*M+i,b=((j+1)%N)*M+i;I.push(a,b,a+1,b,b+1,a+1)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(T,2));g.setIndex(I);const f=g.toNonIndexed();f.computeVertexNormals();return f}
// the stone house, one unit high, measured on the author's sheet: its walls, roof and parapet, the stair on its side and the room built against it
export function houseG(){
  const P=[],T=[],K=512,uv=(x,y)=>[(x-60)/1880,1-(y-385)/530],W=.376,D=.484,e=.035;
  const quad=(p,x0,y0,x1,y1)=>{const t=[uv(x0,y1),uv(x1,y1),uv(x1,y0),uv(x0,y0)];for(const i of[0,1,2,0,2,3]){P.push(...p[i]);T.push(...t[i])}};
  const poly=(p,t)=>{for(let i=1;i<p.length-1;i++)for(const j of[0,i,i+1]){P.push(...p[j]);T.push(...uv(...t[j]))}};
  quad([[-W,0,D],[W,0,D],[W,1,D],[-W,1,D]],176,394,560,905);quad([[W,0,-D],[-W,0,-D],[-W,1,-D],[W,1,-D]],1441,394,1825,905);
  quad([[-W,0,-D],[-W,0,D],[-W,1,D],[-W,1,-D]],753,394,1247,905);quad([[W,0,D],[W,0,-D],[W,1,-D],[W,1,D]],1441,394,1825,905);
  const r=.925,w=W-e,d=D-e;quad([[-w,r,d],[w,r,d],[w,r,-d],[-w,r,-d]],1346,700,1430,890);
  quad([[-W,1,D],[W,1,D],[w,1,d],[-w,1,d]],176,434,560,444);quad([[W,1,-D],[-W,1,-D],[-w,1,-d],[w,1,-d]],176,434,560,444);quad([[W,1,D],[W,1,-D],[w,1,-d],[w,1,d]],176,434,560,444);quad([[-W,1,-D],[-W,1,D],[-w,1,d],[-w,1,-d]],176,434,560,444);
  quad([[w,r,d],[-w,r,d],[-w,1,d],[w,1,d]],1441,394,1825,430);quad([[-w,r,-d],[w,r,-d],[w,1,-d],[-w,1,-d]],176,394,560,430);quad([[-w,r,d],[-w,r,-d],[-w,1,-d],[-w,1,d]],176,394,560,430);quad([[w,r,-d],[w,r,d],[w,1,d],[w,1,-d]],176,394,560,430);
  const X=-W-.18,z=x=>(x-1000)/K,h=y=>(905-y)/K,o=[[753,905],[1195,905],[1195,828],[885,612],[753,612]];poly(o.map(([x,y])=>[X,h(y),z(x)]),o);poly(o.slice().reverse().map(([x,y])=>[-W,h(y),z(x)]),o.slice().reverse());
  quad([[X,h(828),z(1195)],[-W,h(828),z(1195)],[-W,h(612),z(885)],[X,h(612),z(885)]],106,614,168,892);quad([[X,h(612),z(885)],[-W,h(612),z(885)],[-W,h(612),z(753)],[X,h(612),z(753)]],1346,700,1430,890);quad([[X,0,z(1195)],[-W,0,z(1195)],[-W,h(828),z(1195)],[X,h(828),z(1195)]],180,830,270,905);quad([[-W,0,z(753)],[X,0,z(753)],[X,h(612),z(753)],[-W,h(612),z(753)]],1346,612,1430,905);
  const A=W+.18,y=.573,f=D*.7;quad([[W,0,f],[A,0,f],[A,y,f],[W,y,f]],568,612,654,905);quad([[A,0,-D],[W,0,-D],[W,y,-D],[A,y,-D]],1346,612,1430,905);quad([[A,0,f],[A,0,-D],[A,y,-D],[A,y,f]],1441,612,1825,905);quad([[W,y,f],[A,y,f],[A,y,-D],[W,y,-D]],1346,700,1430,890);
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(T,2));g.computeVertexNormals();return g}
