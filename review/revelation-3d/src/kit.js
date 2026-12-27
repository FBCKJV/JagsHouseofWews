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
  places.forEach((p,i)=>{d.position.set(p[0],p[1],p[2]);d.rotation.set(0,p[3]||0,0);d.scale.setScalar(p[4]||1);d.updateMatrix();m.setMatrixAt(i,d.matrix)}); m.frustumCulled=false; m.userData.places=places; return run(m,geo)}
// billows of cloud that share one material
let puffT;export function billow(list,color,op){if(!puffT){const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');for(let i=0;i<46;i++){const a=rnd()*6.283,d=Math.sqrt(rnd())*66,r=26+rnd()*34,px=128+Math.cos(a)*d*1.1,py=134+Math.sin(a)*d*.62,g=x.createRadialGradient(px,py-r*.25,0,px,py,r),v=255-Math.max(0,py-120)*.75|0;g.addColorStop(0,`rgba(${v},${v},${Math.min(255,v+6)},.34)`);g.addColorStop(1,`rgba(${v},${v},${Math.min(255,v+6)},0)`);x.fillStyle=g;x.fillRect(0,0,256,256)}puffT=new THREE.CanvasTexture(c);puffT.colorSpace=THREE.SRGBColorSpace}
  const m=new THREE.SpriteMaterial({map:puffT,color,transparent:true,opacity:op,depthWrite:false}),g=new THREE.Group();list.forEach(([x,y,z,s])=>{const q=new THREE.Sprite(m);q.position.set(x,y,z);q.scale.set(s*1.5,s,1);g.add(q)});g.material=m;return g}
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
