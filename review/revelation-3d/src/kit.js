// Shared pieces: maths, materials, figures, particles.
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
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
  g.setAttribute('color',new THREE.BufferAttribute(a,3)); g.computeVertexNormals(); return g; }
export const merge=a=>mergeGeometries(a);
export const cone=(r,h,n=7)=>new THREE.ConeGeometry(r,h,n), cyl=(a,b,h,n=8)=>new THREE.CylinderGeometry(a,b,h,n),
  sph=(r,a=8,b=6)=>new THREE.SphereGeometry(r,a,b), box=(x,y,z)=>new THREE.BoxGeometry(x,y,z);
export const lit=(o={})=>new THREE.MeshStandardMaterial({vertexColors:true,roughness:.85,flatShading:true,...o});
export const glowMat=(o={})=>new THREE.MeshBasicMaterial({vertexColors:true,...o});
export const mesh=(g,m)=>new THREE.Mesh(g,m||lit());
let glowTex; function gtex(){ if(glowTex) return glowTex; const c=document.createElement('canvas'); c.width=c.height=128; const x=c.getContext('2d'),g=x.createRadialGradient(64,64,0,64,64,64);
  g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.18,'rgba(255,255,255,.62)');g.addColorStop(.45,'rgba(255,255,255,.17)');g.addColorStop(1,'rgba(255,255,255,0)'); x.fillStyle=g;x.fillRect(0,0,128,128); return glowTex=new THREE.CanvasTexture(c)}
export function glow(color,size,op=1){const s=new THREE.Sprite(new THREE.SpriteMaterial({map:gtex(),color,transparent:true,opacity:op,blending:THREE.AdditiveBlending,depthWrite:false,fog:false}));s.scale.setScalar(size);s.userData.o=op;return s}
export function tube(pts,r,color,n=14){return G(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p=>V(...p))),n,r,6),color)}

export const personG=(robe='#d9cdb4',skin='#a97f5c')=>merge([G(cone(.2,.62,7),robe,{p:[0,.31,0]}),G(cyl(.1,.15,.2,6),robe,{p:[0,.5,0]}),G(sph(.1,7,5),skin,{p:[0,.7,0]})]);
export function horseG(h,rider,extra){ const a=[G(new THREE.CapsuleGeometry(.24,.62,3,8),h,{p:[0,.86,0],r:[Math.PI/2,0,0]}),
  G(cyl(.1,.17,.56,6),h,{p:[0,1.2,.5],r:[.55,0,0]}),G(box(.15,.17,.42),h,{p:[0,1.42,.76],r:[.35,0,0]}),G(cone(.05,.4,5),h,{p:[0,.8,-.66],r:[-2.6,0,0]})];
  [[-.13,.4,.15],[.13,.42,-.35],[-.13,-.36,.3],[.13,-.4,-.2]].forEach(([x,z,r])=>a.push(G(cyl(.065,.045,.72,5),h,{p:[x,.4,z],r:[r,0,0]})));
  if(rider) a.push(G(cone(.22,.7,7),rider,{p:[0,1.4,-.02]}),G(sph(.11,7,5),rider,{p:[0,1.82,-.02]})); if(extra)a.push(...extra); return merge(a)}
const wingShape=(l,w)=>{const s=new THREE.Shape();s.moveTo(0,0);s.quadraticCurveTo(l*.5,w*1.1,l,w*.75);s.quadraticCurveTo(l*.8,w*.1,l*.62,-w*.35);s.quadraticCurveTo(l*.3,-w*.5,0,-w*.35);return new THREE.ShapeGeometry(s,5)};
export function wings(l,w,color,y,z=0,tilt=.35){return [G(wingShape(l,w),color,{p:[.05,y,z],r:[0,tilt,.2]}),G(wingShape(l,w),color,{p:[-.05,y,z],r:[0,Math.PI-tilt,-.2]}),
  G(wingShape(l,w),color,{p:[-.05,y,z-.02],r:[Math.PI,Math.PI+tilt,.2+Math.PI*0]})].slice(0,2)}
export const angelG=(robe='#f4f0e2',tool)=>{const a=[G(cone(.34,1.5,9),robe,{p:[0,.75,0]}),G(cyl(.13,.24,.4,7),robe,{p:[0,1.25,0]}),G(sph(.16,8,6),'#e6cfae',{p:[0,1.6,0]}),...wings(1.25,.75,'#ffffff',1.2,-.16)];
  if(tool==='trumpet')a.push(G(cyl(.03,.05,1,6),'#e8dcb8',{p:[0,1.6,.6],r:[Math.PI/2-.15,0,0]}),G(cone(.17,.3,9),'#e8dcb8',{p:[0,1.7,1.15],r:[-Math.PI/2-.15,0,0]}));
  if(tool==='vial')a.push(G(cyl(.22,.1,.24,9),'#e8dcb8',{p:[0,1.2,.52],r:[.9,0,0]}));
  if(tool==='sword')a.push(G(box(.05,1.2,.1),'#dfe6f2',{p:[.42,1.7,.2],r:[.4,0,-.2]}));
  if(tool==='chain')a.push(G(new THREE.TorusGeometry(.2,.05,5,9),'#777f8c',{p:[.3,.9,.4]}),G(new THREE.TorusGeometry(.2,.05,5,9),'#777f8c',{p:[.35,.6,.4],r:[0,1.2,0]}));
  return merge(a)};
export const angelMat=()=>lit({side:THREE.DoubleSide,emissive:'#9a937d',emissiveIntensity:.75});
// many copies of one figure
export function crowd(geo,mat,places){const m=new THREE.InstancedMesh(geo,mat,places.length),d=new THREE.Object3D();
  places.forEach((p,i)=>{d.position.set(p[0],p[1],p[2]);d.rotation.set(0,p[3]||0,0);d.scale.setScalar(p[4]||1);d.updateMatrix();m.setMatrixAt(i,d.matrix)}); m.frustumCulled=false; m.userData.places=places; return m}
// a creature with many heads. heads fan out; horns[i] = horns on head i
export function manyHeads({n=7,color,belly,horn,crownOn,horns,spread=2.2,h=2.6,z=1.2,base=[0,1.4,.9],hs=.3,wound=-1}){const a=[],tips=[];
  for(let i=0;i<n;i++){const k=n>1?i/(n-1)*2-1:0,x=k*spread,y=h+(1-k*k)*1.05,zz=z+(1-Math.abs(k))*.7;
    a.push(tube([base,[x*.35+base[0],base[1]+(y-base[1])*.45,base[2]-.15],[x*.85,y-.45,zz-.35],[x,y,zz]],hs*.52,color,9));
    a.push(G(box(hs*1.3,hs*1.05,hs*1.7),i===wound?'#6d1512':color,{p:[x,y+.05,zz+.18]}),G(box(hs*.9,hs*.5,hs*1.2),belly,{p:[x,y-.1,zz+.72*hs+.28]}));
    for(const s of [-1,1])a.push(G(sph(hs*.17,5,4),'#ffd23a',{p:[x+s*hs*.45,y+.2,zz+.42]}));
    const c=horns[i]; for(let j=0;j<c;j++){const hx=x+(j-(c-1)/2)*hs*.75; a.push(G(cone(hs*.2,hs*1.7,5),horn,{p:[hx,y+hs*1.3,zz]})); if(crownOn==='horn')a.push(G(cyl(hs*.36,hs*.27,hs*.3,7),'#c9ccd4',{p:[hx,y+hs*1.55,zz]}))}
    if(crownOn==='head')a.push(G(cyl(hs*.72,hs*.55,hs*.42,8),'#c9ccd4',{p:[x,y+hs*.95,zz+.1]}));
    tips.push(V(x,y+.2,zz))} return {geos:a,tips}}
// particles, a pure function of time, so scrubbing never breaks them
export function dust({n=300,at=[0,0,0],spread=[1,1,1],vel=[0,1,0],swirl=0,life=2,size=.4,color='#fff',color2,op=1,add=true,grow=0}){
  const g=new THREE.BufferGeometry(),p=new Float32Array(n*3),s=new Float32Array(n*4); for(let i=0;i<n*4;i++)s[i]=rnd();
  g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('s',new THREE.BufferAttribute(s,4));
  const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:add?THREE.AdditiveBlending:THREE.NormalBlending,
    uniforms:{t:{value:0},o:{value:op},spread:{value:V(...spread)},vel:{value:V(...vel)},life:{value:life},size:{value:size},sw:{value:swirl},gr:{value:grow},px:{value:600},c1:{value:C(color)},c2:{value:C(color2||color)}},
    vertexShader:`attribute vec4 s;uniform float t,life,size,sw,gr,px;uniform vec3 spread,vel;varying float a;varying float k;
      void main(){float f=fract(t/life*(.75+s.w*.5)+s.w*7.);k=f;vec3 p=spread*(s.xyz-.5)+vel*f*(.7+.6*s.x);float w=t*1.3+s.y*40.;p+=sw*vec3(sin(w),sin(w*.7)*.4,cos(w*.9));
      vec4 m=modelViewMatrix*vec4(p,1.);a=smoothstep(0.,.12,f)*(1.-smoothstep(.65,1.,f));gl_PointSize=min(90.,size*(.6+.8*s.z)*(1.+gr*f)*px/-m.z);gl_Position=projectionMatrix*m;}`,
    fragmentShader:`uniform vec3 c1,c2;uniform float o;varying float a,k;void main(){float d=length(gl_PointCoord-.5)*2.;float e=1.-smoothstep(.15,1.,d);gl_FragColor=vec4(mix(c1,c2,k),e*a*o*${add?'.42':'1.'});
      #include <colorspace_fragment>
      }`});
  const q=new THREE.Points(g,m);q.position.set(...at);q.frustumCulled=false;q.userData.o=op;q.userData.dust=true;return q}
export {THREE};
