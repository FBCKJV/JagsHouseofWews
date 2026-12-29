// The light: the picture is drawn as it always was, but what is brighter than white (fire, the lamps, the glory of the Lord) is kept instead of cut off;
// then those bright things glow (bloom) and close corners darken (ambient occlusion).
// LIT.value 0 draws it plainly, as before: for a slow phone.
import * as THREE from 'three';
export const LIT={value:1},RIM={value:new THREE.Color('#ffd9a8')},RIMK={value:1};
const quad=new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,3,-1,0,-1,3,0],3))),flat=new THREE.OrthographicCamera(-1,1,1,-1,0,1);quad.frustumCulled=false;
const pass=(uniforms,body,o={})=>new THREE.ShaderMaterial({uniforms,vertexShader:'varying vec2 u;void main(){u=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 u;'+body,depthTest:false,depthWrite:false,toneMapped:false,...o});
const half=(w,h,o={})=>new THREE.WebGLRenderTarget(Math.max(1,w|0),Math.max(1,h|0),{type:THREE.HalfFloatType,depthBuffer:false,...o}),U=v=>({value:v}),v2=()=>U(new THREE.Vector2());
// how closed in each point is, from the depth alone
const aoM=pass({dep:U(null),P:U(null),I:U(null),px:v2(),R:U(1.1)},`uniform sampler2D dep;uniform mat4 P,I;uniform vec2 px;uniform float R;
 vec3 at(vec2 q){vec4 p=I*vec4(vec3(q,texture2D(dep,q).r)*2.-1.,1.);return p.xyz/p.w;}
 void main(){float d=texture2D(dep,u).r;if(d>.99999){gl_FragColor=vec4(1.,1.,0.,1.);return;}vec3 p=at(u),l=p-at(u-vec2(px.x,0.)),r=at(u+vec2(px.x,0.))-p,b=p-at(u-vec2(0.,px.y)),t=at(u+vec2(0.,px.y))-p;
 vec3 n=normalize(cross(abs(l.z)<abs(r.z)?l:r,abs(b.z)<abs(t.z)?b:t));float s=clamp(R*P[1][1]/-p.z*.5,px.y*3.,.12),a=0.,g=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832,rr=s/P[1][1]*2.*-p.z;
 for(int i=0;i<10;i++){float f=(float(i)+.6)/10.,w=g+float(i)*2.39996;vec2 q=u+vec2(cos(w)*px.x/px.y,sin(w))*s*f;vec3 v=at(q)-p;float k=dot(v,v);a+=max(0.,dot(v,n)/sqrt(k+1e-6)-.26-.0016*-p.z)*max(0.,1.-k/(rr*rr));}
 gl_FragColor=vec4(clamp(1.-a*.34,.0,1.),-p.z,0.,1.);}`);
const smoothM=pass({tx:U(null),px:v2()},`uniform sampler2D tx;uniform vec2 px;void main(){vec2 c=texture2D(tx,u).rg;float a=0.,w=0.;for(int i=-2;i<=1;i++)for(int j=-2;j<=1;j++){vec2 q=texture2D(tx,u+(vec2(i,j)+.5)*px).rg;float k=max(.001,1.-abs(q.g-c.g)/(.04*c.g+.05));a+=q.r*k;w+=k;}gl_FragColor=vec4(a/w,c.g,0.,1.);}`);
// only what is brighter than white glows
const brightM=pass({tx:U(null),px:v2()},`uniform sampler2D tx;uniform vec2 px;vec3 g(vec2 o){vec3 c=min(texture2D(tx,u+o*px).rgb,vec3(14.));float b=max(c.r,max(c.g,c.b));return c*smoothstep(1.,1.5,b)/(1.+b*.2);}void main(){gl_FragColor=vec4((g(vec2(-1.))+g(vec2(1.,-1.))+g(vec2(-1.,1.))+g(vec2(1.)))*.25,1.);}`);
const downM=pass({tx:U(null),px:v2()},`uniform sampler2D tx;uniform vec2 px;vec3 g(float x,float y){return texture2D(tx,u+vec2(x,y)*px).rgb;}void main(){gl_FragColor=vec4(g(0.,0.)*.25+(g(-1.,-1.)+g(1.,-1.)+g(-1.,1.)+g(1.,1.))*.125+(g(-2.,0.)+g(2.,0.)+g(0.,-2.)+g(0.,2.))*.0625,1.);}`);
const upM=pass({tx:U(null),px:v2()},`uniform sampler2D tx;uniform vec2 px;vec3 g(float x,float y){return texture2D(tx,u+vec2(x,y)*px).rgb;}void main(){gl_FragColor=vec4((g(0.,0.)*4.+(g(-1.,0.)+g(1.,0.)+g(0.,-1.)+g(0.,1.))*2.+g(-1.,-1.)+g(1.,-1.)+g(-1.,1.)+g(1.,1.))/16.,1.);}`,{blending:THREE.AdditiveBlending,transparent:true});
const lastM=pass({tx:U(null),ao:U(null),bl:U(null),kA:U(1),kB:U(.3)},`uniform sampler2D tx,ao,bl;uniform float kA,kB;void main(){vec4 z=texture2D(tx,u);vec3 c=z.rgb;float b=max(c.r,max(c.g,c.b)),a=mix(1.,texture2D(ao,u).r,kA*(1.-min(z.a,1.))*(1.-smoothstep(.86,1.05,b)));c*=mix(vec3(a),vec3(1.),(1.-a)*vec3(.22,.1,.04));vec3 g=texture2D(bl,u).rgb*kB;
 if(b>1.)c=mix(pow(c/b,mix(vec3(1.),vec3(1.,1.3,1.9),smoothstep(1.05,2.6,b))),vec3(1.,.95,.82),smoothstep(2.,8.,b)*.55);gl_FragColor=vec4(1.-(1.-min(c,1.))*(1.-min(g,1.)),1.);}`);
// after all that is solid, and before clouds, smoke and fire, the picture's alpha is set to nothing; what is then found in it is how much of them lies over each place, and no shading is laid on that
const veil=new THREE.Mesh(quad.geometry,new THREE.ShaderMaterial({vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'void main(){gl_FragColor=vec4(0.);}',transparent:true,depthTest:false,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.ZeroFactor,blendDst:THREE.OneFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.ZeroFactor}));veil.frustumCulled=false;veil.renderOrder=-1e9;
let main=null,ao1,ao2,chain=[],key='';
export const looks={ao:1,bloom:1};
export function light(gl,scene,cam,w,h,dpr){const W=Math.floor(w*dpr),H=Math.floor(h*dpr),k=W+'x'+H;
  if(k!==key){key=k;[main,ao1,ao2,...chain].forEach(t=>{if(t){t.depthTexture&&t.depthTexture.dispose();t.dispose()}});main=half(W,H,{samples:4,depthBuffer:true,colorSpace:THREE.SRGBColorSpace,depthTexture:new THREE.DepthTexture(W,H,THREE.UnsignedIntType)});main.isXRRenderTarget=true; // three then finishes the colours in it just as it does for the screen
   ao1=half(W/2,H/2);ao2=half(W/2,H/2);chain=[];for(let i=1,a=W/2,b=H/2;i<=6&&Math.min(a,b)>8;i++,a/=2,b/=2)chain.push(half(a,b))}
  const run=(m,to,src,div=1)=>{quad.material=m;if(m.uniforms.tx)m.uniforms.tx.value=src.texture;if(m.uniforms.px)m.uniforms.px.value.set(1/src.width*div,1/src.height*div);gl.setRenderTarget(to);gl.render(quad,flat)};
  const sc=gl.getScissorTest(),ac=gl.autoClear;gl.setScissorTest(false);gl.setRenderTarget(main);scene.add(veil);gl.render(scene,cam);scene.remove(veil);gl.autoClear=false;const sh=gl.shadowMap.autoUpdate;gl.shadowMap.autoUpdate=false;
  aoM.uniforms.dep.value=main.depthTexture;aoM.uniforms.P.value=cam.projectionMatrix;aoM.uniforms.I.value=cam.projectionMatrixInverse;if(looks.ao){run(aoM,ao1,main);run(smoothM,ao2,ao1)}
  run(brightM,chain[0],main);for(let i=1;i<chain.length;i++)run(downM,chain[i],chain[i-1]);for(let i=chain.length-1;i>0;i--)run(upM,chain[i-1],chain[i]);
  lastM.uniforms.ao.value=ao2.texture;lastM.uniforms.bl.value=chain[0].texture;lastM.uniforms.kA.value=looks.ao*.9;lastM.uniforms.kB.value=looks.bloom*.26;run(lastM,null,main);
  gl.shadowMap.autoUpdate=sh;gl.autoClear=ac;gl.setScissorTest(sc)}
