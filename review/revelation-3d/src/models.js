// The CC0 models in models/ (see models/CREDITS.md), unpacked into geometries.
import * as THREE from 'three';
import horse from '../models/horse.json'; import horselo from '../models/horselo.json';
import wing from '../models/wing.json';
import dragon from '../models/dragon.json'; import dragonw from '../models/dragonw.json'; import skin from '../models/dragon.jpg'; import cut from '../models/dragonw.png';
import figs from '../models/figures.json'; import fskin from '../models/figures.jpg';
import figs2 from '../models/figures2.json'; import fskin2 from '../models/figures2.jpg';
import figs3 from '../models/figures3.json'; import fskin3 from '../models/figures3.jpg';
import figs4 from '../models/figures4.json'; import figureSkin4 from '../models/figures4.jpg'; import build from '../models/buildings.json'; import buildSkin from '../models/buildings.jpg';
import dryT from '../models/dry.jpg'; import grassT from '../models/grass.jpg'; import cragT from '../models/rock.jpg'; import seaT from '../models/sea.jpg'; import limeT from '../models/lime.jpg'; import stormT from '../models/storm.jpg'; import gloryT from '../models/glory.webp'; import crownT from '../models/crown.webp';
import womanJ from '../models/woman.json'; import womanSkin from '../models/woman.jpg'; import birdsJ from '../models/birds.json'; import birdSkin from '../models/birds.jpg'; import horsesJ from '../models/horses.json'; import horseSkin from '../models/horses.jpg'; import things from '../models/things.json'; import thingSkin from '../models/things.jpg'; import palmT from '../models/palm.webp';
import babs from '../models/babylon.json'; import babSkin from '../models/babylon.jpg'; import landTrees from '../models/trees.webp'; import TREES from '../models/trees.json';
import altarSkin from '../models/altar.jpg';
import citySkin from '../models/city.jpg'; import jasper from '../models/jasper.jpg'; import treeCut from '../models/tree.webp'; import CITY from '../models/city.json'; import HOLY from '../models/holycity.json'; import citySideT from '../models/cityside.jpg'; import cityTopT from '../models/citytop.jpg';
import goldT from '../models/gold.jpg'; import foundT from '../models/found.jpg'; import lavaT from '../models/lava.jpg'; import rockT from '../models/scorch.jpg'; import pitT from '../models/pit.jpg'; import houseT from '../models/house.jpg'; import PITM from '../models/pit.json';
import riders from '../models/riders.json'; import rskin from '../models/riders.jpg';
const RAW={...figs4,...build,...babs,...horsesJ,...birdsJ,...things,...figs,...figs2,...figs3,...womanJ,...Object.fromEntries(riders.flatMap((r,i)=>['body','frontU','frontL','hindU','hindL'].map(k=>[k+i,r[k]]))),horse,horselo,wing,dragon,dragonw};
const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer, done={};
export {womanSkin,birdSkin,horseSkin,thingSkin,palmT,babSkin,landTrees,TREES,figureSkin4,buildSkin,dryT,grassT,cragT,seaT,limeT,stormT,gloryT,crownT,altarSkin,goldT,foundT,lavaT,rockT,pitT,houseT,PITM,jasper,citySkin,treeCut,CITY,HOLY,citySideT,cityTopT,fskin3 as figureSkin3};
export const figureSkin=fskin, figureSkin2=fskin2, onSkin2=n=>n in figs2, dragonSkin=skin, wingCut=cut, riderSkin=rskin, riderAt=(i,k)=>riders[i][k+'At'], tips=n=>RAW[n].tips.map(t=>new THREE.Vector3(...t));
// every frame of a model, indexed, smooth; flip = turn x round (the wing is modelled from its tip)
export function frames(n,flip){const key=n+(flip?1:0); if(done[key])return done[key]; const m=RAW[n],id=new Uint16Array(bytes(m.i)),src=new Uint8Array(m.c?bytes(m.c):0),col=new Float32Array(src.length),c=new THREE.Color();
  for(let i=0;i<src.length;i+=3){c.setRGB(src[i]/255,src[i+1]/255,src[i+2]/255,THREE.SRGBColorSpace);col[i]=c.r;col[i+1]=c.g;col[i+2]=c.b}
  if(flip)for(let i=0;i<id.length;i+=3){const t=id[i];id[i]=id[i+1];id[i+1]=t}
  return done[key]=m.p.map(b=>{const q=new Int16Array(bytes(b)),p=new Float32Array(q.length);for(let i=0;i<q.length;i++)p[i]=q[i]*m.s;if(flip)for(let i=0;i<p.length;i+=3)p[i]=1-p[i];
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));if(m.c)g.setAttribute('color',new THREE.BufferAttribute(col,3));if(m.uq)g.setAttribute('uv',new THREE.BufferAttribute(new Uint16Array(bytes(m.uq)),2,true));if(m.uv)g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(bytes(m.uv)),2));g.setIndex(new THREE.BufferAttribute(id,1));if(m.n)g.setAttribute('normal',new THREE.BufferAttribute(new Int8Array(bytes(m.n)),3,true));else g.computeVertexNormals();return g})}
