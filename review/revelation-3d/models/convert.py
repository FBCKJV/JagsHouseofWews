# Blender (pip install bpy): python convert.py <name> <downloads folder>   ->  <name>.json, small enough to embed
# Turns the CC0 models listed in CREDITS.md into the creatures. Colours are ours; shapes are extended to match the text.
import bpy,bmesh,math,sys,os,json,base64,random
import numpy as np
from mathutils import Vector,Matrix,noise
name,D=sys.argv[-2],sys.argv[-1].rstrip('/')+'/';HERE=os.path.dirname(os.path.abspath(__file__))+'/'
bpy.context.preferences.filepaths.use_scripts_auto_execute=False
def load(f):
    if f.endswith('.blend'):bpy.ops.wm.open_mainfile(filepath=D+f,load_ui=False,use_scripts=False)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.wm.obj_import(filepath=D+f) if f.endswith('.obj') else bpy.ops.import_scene.fbx(filepath=D+f)
FARM='x-farm/Farm Animals by @Quaternius/FBX/';AN='x-an2/Animal Pack Vol.2 by @Quaternius/FBX/'
def grab(ob,sub=0,frame=None,action=None):
    """evaluated triangles: verts (three.js axes), faces, material index per face"""
    arm=next((o for o in bpy.data.objects if o.type=='ARMATURE'),None)
    if action and arm:
        a=next(a for a in bpy.data.actions if a.name.endswith(action));arm.animation_data_create();arm.animation_data.action=a
        try:arm.animation_data.action_slot=a.slots[0]
        except Exception:pass
    if frame is not None:bpy.context.scene.frame_set(int(frame))
    for m in list(ob.modifiers):
        if m.type=='SUBSURF':ob.modifiers.remove(m)
    if sub:m=ob.modifiers.new('s','SUBSURF');m.levels=m.render_levels=sub
    dg=bpy.context.evaluated_depsgraph_get();e=ob.evaluated_get(dg);me=e.to_mesh();me.calc_loop_triangles();M=ob.matrix_world
    v=np.array([M@x.co for x in me.vertices]);f=np.array([t.vertices[:] for t in me.loop_triangles]);mi=np.array([t.material_index for t in me.loop_triangles]);e.to_mesh_clear()
    return v,f,mi
three=lambda v:np.stack([v[:,0],v[:,2],-v[:,1]],1)
hexc=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def vcol(n,f,mi,cols):
    c=np.zeros((n,3));w=np.zeros(n)
    for t,m in zip(f,mi):
        for i in t:c[i]+=hexc(cols[m%len(cols)]);w[i]+=1
    return c/np.maximum(w,1)[:,None]
def tube(pts,rad,col,seg=9):
    P=[Vector(p) for p in pts];V=[];F=[]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();a=d.cross(Vector((0,0,1)) if abs(d.z)<.95 else Vector((1,0,0))).normalized();b=d.cross(a);r=rad(i/(len(P)-1))
        for j in range(seg):t=j/seg*2*math.pi;V.append(p+a*math.cos(t)*r+b*math.sin(t)*r)
    for i in range(len(P)-1):
        for j in range(seg):
            a,b=i*seg+j,i*seg+(j+1)%seg;F+=[(a,b,b+seg),(a,b+seg,a+seg)]
    F+=[(0,j+1,j) for j in range(1,seg-1)];k=(len(P)-1)*seg;F+=[(k,k+j,k+j+1) for j in range(1,seg-1)]
    return np.array(V),np.array(F),np.tile(hexc(col),(len(V),1))
def bez(a,b,c,d,n=12):
    a,b,c,d=map(Vector,(a,b,c,d));return [a*(1-t)**3+b*3*t*(1-t)**2+c*3*t*t*(1-t)+d*t**3 for t in [i/n for i in range(n+1)]]
def horn(p,d,l,r,col='#e6dcc2',up=(0,1,0)):
    p,d=Vector(p),Vector(d).normalized();u=Vector(up);return tube([p,p+d*l*.35,p+d*l*.7+u*l*.1,p+d*l+u*l*.28],lambda t:max(r*(1-t),.004),col,7)
def crown(p,r,col='#b9bec8',n=8):
    p=Vector(p);V=[];F=[]
    for i in range(n*2):t=i/(n*2)*2*math.pi;h=r*(1.15 if i%2 else .55);V+=[p+Vector((math.cos(t)*r,0,math.sin(t)*r)),p+Vector((math.cos(t)*r*1.12,h,math.sin(t)*r*1.12))]
    N=n*2
    for i in range(N):a,b=i*2,((i+1)%N)*2;F+=[(a,b,b+1),(a,b+1,a+1),(a,b+1,b),(a,a+1,b+1)]
    return np.array(V),np.array(F),np.tile(hexc(col),(len(V),1))
def join(parts):
    V=[];F=[];C=[];n=0
    for v,f,c in parts:V.append(np.asarray(v,float));F.append(np.asarray(f,int)+n);C.append(c);n+=len(v)
    return np.concatenate(V),np.concatenate(F),np.concatenate(C)
b64=lambda a:base64.b64encode(a.tobytes()).decode()
def save(n,frames,f,c,uv=None,extra=None):
    s=max(np.abs(v).max() for v in frames);o={'s':float(s)/32000,'p':[b64(np.round(v/s*32000).astype('<i2')) for v in frames],'i':b64(f.astype('<u2')),'c':b64(np.clip(c,0,255).astype('u1'))}
    if uv is not None:o['uv']=b64(uv.astype('<f4'))
    if extra:o.update(extra)
    json.dump(o,open(HERE+n+'.json','w'));print(n,len(frames[0]),'verts',len(f),'tris',os.path.getsize(HERE+n+'.json')//1024,'KB')
    # preview
    import tempfile;bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;v=frames[0];me=bpy.data.meshes.new('m');me.from_pydata([(x,-z,y) for x,y,z in v],[],f.tolist());ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for i in range(len(v)):ca.data[i].color=(*((np.clip(c[i],0,255)/255)**2.2),1)
    me.shade_smooth();ob=bpy.data.objects.new('o',me);sc.collection.objects.link(ob);mt=bpy.data.materials.new('m');mt.use_nodes=True;N=mt.node_tree;a=N.nodes.new('ShaderNodeVertexColor');a.layer_name='Col';N.links.new(a.outputs[0],N.nodes['Principled BSDF'].inputs[0]);me.materials.append(mt)
    lo,hi=v.min(0),v.max(0);m=(lo+hi)/2;ctr=Vector((m[0],-m[2],m[1]));r=float(np.linalg.norm(hi-lo));cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);cam.location=ctr+Vector((.75,-1.2,.4)).normalized()*r*1.35;cam.rotation_euler=(ctr-cam.location).to_track_quat('-Z','Y').to_euler();sc.camera=cam
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.42,.55,1);l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));l.data.energy=4;l.rotation_euler=(.8,.2,.7);sc.collection.objects.link(l);sc.render.engine='CYCLES';sc.cycles.samples=10;sc.render.resolution_x=sc.render.resolution_y=520;sc.render.filepath=os.environ.get('PREV',tempfile.gettempdir())+'/pv-'+n+'.png';bpy.ops.render.render(write_still=True)
mesh=lambda n:next(o for o in bpy.data.objects if o.type=='MESH' and n in o.name)
def norm(vs,h,base=None):
    b=vs[0] if base is None else base;k=h/(b[:,1].max()-b[:,1].min());c=(b.max(0)+b.min(0))/2;return [np.stack([(v[:,0]-c[0])*k,(v[:,1]-b[:,1].min())*k,(v[:,2]-c[2])*k],1) for v in vs]
def fur(v,c,amt=.12,sc=3):return c*np.array([[1+amt*noise.noise(Vector(p)*sc)] for p in v])
if name in('horse','horselo'):
    load(FARM+'Horse.fbx');o=mesh('Horse');fr=[grab(o,1 if name=='horse' else 0,1+20*i/8,'Run') for i in range(8)];v,f,mi=fr[0]
    # white horse: the page tints it; mane, tail and hoofs stay darker
    save(name,norm([three(x[0]) for x in fr],1.75),f,vcol(len(v),f,mi,['#ffffff','#8d8580']))
elif name=='lamb':
    load(FARM+'Sheep.fbx');o=mesh('Sheep');v,f,mi=grab(o,1,1,'Idle');v=three(v);c=vcol(len(v),f,mi,['#fffdf6','#efe2d0']);v=norm([v],1.5)[0]
    wool=(c[:,2]>240)&(v[:,1]>.5);n=np.array([noise.noise(Vector(p)*7) for p in v]);m=v[wool].mean(0);d=v-m;v+=d/np.maximum(np.linalg.norm(d,axis=1),.1)[:,None]*(n*.07*wool)[:,None];save(name,[v],f,c)
elif name=='calf':
    load(FARM+'Cow.fbx');o=mesh('Cow');v,f,mi=grab(o,1,1,'Idle');v=three(v);c=vcol(len(v),f,mi,['#c0793f','#a4622f','#e0b08c']);v=norm([v],1.7)[0];save(name,[v],f,fur(v,c))
elif name=='eagle':
    load(AN+'Eagle.fbx');o=mesh('Eagle');m=o.modifiers.new('d','DECIMATE');m.ratio=.13;fr=[grab(o,0,8,'Flying')];v,f,mi=fr[0];k=2.6/(np.ptp(three(v)[:,0]));save(name,[three(x[0])*k for x in fr],f,vcol(len(v),f,mi,['#6b4a2c','#e9b23a','#f7f1e2','#e0a838']))
elif name=='wing':
    load('x-wing/angel_wing_low_poly.fbx');o=mesh('Wing');m=o.modifiers.new('d','DECIMATE');m.ratio=.55;v,f,mi=grab(o);v=three(v);v=(v-[v[:,0].min(),v[:,1].min()+.45*np.ptp(v[:,1]),0])/np.ptp(v[:,0]);save(name,[v],f,np.tile(hexc('#ffffff'),(len(v),1)))
elif name in('lion','beast','scarlet'):
    load(AN+'Wolf.fbx');o=mesh('Wolf');v,f,mi=grab(o,1 if name=='lion' else 2,1,'Idle');v=np.stack([-v[:,1],v[:,2],v[:,0]],1);v[:,0]*=-1;f=f[:,::-1] if False else f;v=norm([v],2.0)[0]
    L=v[:,2].max()
    if name=='lion':
        c=np.tile(hexc('#d09a4c'),(len(v),1));P=[]
        nk=(v[:,2]>L*.36)&(v[:,2]<L*.72)&(v[:,1]>1.05);ctr=v[nk].mean(0);w=np.exp(-((v[:,2]-ctr[2])/.24)**2)*(v[:,1]>.95);v[:,0]*=1+w*.75;v[:,1]+=(v[:,1]-ctr[1])*w*.45;c=c*(1-w[:,None])+hexc('#7a4520')*w[:,None]
        save(name,[v],f,fur(v,c,.25,5))
    else:
        red=name=='scarlet';base='#a81722' if red else '#c79a50';dark='#5a070e' if red else '#2e1d0e'
        cut=(L*.47);tri=v[f].mean(1);hd=(tri[:,2]>cut)&(tri[:,1]>1.0);hv=np.unique(f[hd]);rm={a:i for i,a in enumerate(hv)};HV=v[hv];HF=np.array([[rm[i] for i in t] for t in f[hd]]);hb=HV[HV[:,2]<cut+.12].mean(0)
        BF=f[~hd];B=v.copy();B[:,0]*=1.35;low=B[:,1]<.28;  # bear's feet: broad and flat
        for sx in(-1,1):
            for q in(B[:,2]>0,B[:,2]<=0):
                k=low&q&(np.sign(B[:,0])==sx)
                if k.any():m=B[k].mean(0);B[k,0]=m[0]+(B[k,0]-m[0])*1.7;B[k,2]=m[2]+(B[k,2]-m[2])*1.55
        def spots(p,c0):
            c=np.tile(hexc(c0),(len(p),1));
            for i,q in enumerate(p):
                a=noise.voronoi(Vector(q)*5.4)[0][0]
                if a<.33 and q[1]>.35:c[i]=hexc(dark)
                elif q[1]<.55 and not red:c[i]=c[i]*.72+hexc('#e8cf9a')*.1
            return c
        u=np.array([(math.cos(a)*math.cos(b),math.sin(b),math.sin(a)*math.cos(b)) for b in np.linspace(-1.55,1.55,13) for a in np.linspace(0,2*math.pi,21)[:-1]]);CH=u*[.52,.58,.55]+[0,1.32,L*.33];CF=np.array([t for r in range(12) for q in range(20) for t in((r*20+q,(r+1)*20+q,r*20+(q+1)%20),(r*20+(q+1)%20,(r+1)*20+q,(r+1)*20+(q+1)%20))]);parts=[(B,BF,spots(B,base)),(CH,CF,spots(CH,base))];tips=[];H=[2,1,1,2,1,1,2];sh=Vector((0,1.45,L*.40))
        for i in range(7):
            k=i/3-1;yaw=k*1.02;up=(1-k*k)*1.0+.55;dist=.95+.35*(1-abs(k));tgt=Vector((math.sin(yaw)*1.75,1.5+up,L*.4+math.cos(yaw)*dist));pth=bez(sh+Vector((k*.28,-.1,-.2)),sh+Vector((k*.6,.55,.1)),tgt+Vector((-math.sin(yaw)*.5,.12,-.62*math.cos(yaw))),tgt)
            tv,tf,tc=tube([Vector(p) for p in bez(*[pth[0],pth[4],pth[8],pth[12]],n=26)] if False else pth,lambda t:.31-.12*t,base,18);parts.append((tv,tf,spots(tv,base)));R=Matrix.Rotation(yaw*.8,3,'Y')@Matrix.Rotation(.12,3,'X');s=.8
            hv2=np.array([tgt+R@(Vector(p-hb)*s) for p in HV]);hc=np.tile(hexc(base),(len(HV),1))*.95;ez=HV[:,2]
            muz=(ez>ez.max()-.2);hc[muz]=hexc('#4a0a0a' if not red else '#33040a');parts.append((hv2,HF,hc));top=max(hv2[:,1]);cen=hv2.mean(0)
            hw=hv2[:,0].max()-hv2[:,0].min();crn=Vector((cen[0],top-.12,cen[2]-.05))
            for j in range(H[i]):
                ox=(j-(H[i]-1)/2)*.24;b=crn+R@Vector((ox,0,0));parts.append(horn(b,R@Vector((ox*1.2,1,-.15)),.62,.075));
                if not red:parts.append(crown(b+Vector((ox*.25,.17,-.02)),.105))
            for sx in(-1,1):
                ec=tgt+R@Vector((sx*.115*s*1.1,.17*s,(ez.max()-hb[2]-.33)*s));q=horn(ec,(sx,.1,.6),.05,.034,'#ffcf2e');parts.append(q)
            if i==3 and not red:hv3=parts[-1]
            tips.append([round(float(x),3) for x in (cen[0],top,cen[2])])
        V,F,C=join(parts);save(name,[V],F,C,extra={'tips':tips})
elif name=='dragon':
    load('x-drag3/dragon.obj');o=mesh('dragon');me=o.data;me.calc_loop_triangles();v=np.array([o.matrix_world@x.co for x in me.vertices]);v=three(v);uvl=me.uv_layers[0].data;img=bpy.data.images.load(D+'x-drag3/dragon.png');W,Hh=img.size;px=np.array(img.pixels[:]).reshape(Hh,W,4)
    # split at the texture seams, keep the picture
    key={};V=[];U=[];F=[]
    for t in me.loop_triangles:
        q=[]
        for l,vi in zip(t.loops,t.vertices):
            u=tuple(round(x,4) for x in uvl[l].uv);k=(vi,u)
            if k not in key:key[k]=len(V);V.append(v[vi]);U.append(u)
            q.append(key[k])
        F.append(q)
    V=norm([np.array(V)],2.6)[0];U=np.array(U);F=np.array(F);print('dragon box',V.min(0),V.max(0),'tex',W,Hh);np.savez('/tmp/dragon.npz',V=V,U=U,F=F)
    tri=V[F].mean(1);zf=V[:,2].max();hd=(tri[:,1]>1.18)&(tri[:,2]>zf*.33);hv=np.unique(F[hd]);rm={a:i for i,a in enumerate(hv)};HV=V[hv];HF=np.array([[rm[i] for i in t] for t in F[hd]]);b=HV[HV[:,1]<1.32].mean(0);BF=F[~hd]
    Vs=[V];Us=[U];Fs=[BF];n=len(V);ex=[];tips=[];H=[2,1,1,2,1,1,2]
    for i in range(7):
        k=i/3-1;s=.8+.12*(1-abs(k));R=Matrix.Rotation(k*1.05,3,'Y')@Matrix.Rotation(.12+.34*abs(k)-(.12 if i%2 else -.05),3,'X');off=Vector((k*.42,-.08,-.10+.08*(1-abs(k))));h=np.array([Vector(b)+off+R@(Vector(p-b)*s*(1.12)) for p in HV]);Vs.append(h);Us.append(U[hv]);Fs.append(HF+n);n+=len(h)
        top=h[:,1].max();q=h[h[:,1]>top-.42];cc=q.mean(0);ex.append(crown((cc[0],top-.30,cc[2]),.17));tips.append([round(float(x),3) for x in (cc[0],top,cc[2])])
        for j in range(H[i]):
            ox=(j-(H[i]-1)/2)*.16;ex.append(horn((cc[0]+ox,top-.32,cc[2]),R@Vector((ox*2,1,-.25)),.5,.05,'#1d1414'))
    V2=np.concatenate(Vs);U2=np.concatenate(Us);F2=np.concatenate(Fs);uvi=lambda p:px[np.clip((p[:,1]%1*Hh).astype(int),0,Hh-1),np.clip((p[:,0]%1*W).astype(int),0,W-1),:3]*255;col=uvi(U2)
    # red as the text has it: keep the painting's light and shade
    red=px[...,:3].mean(2,keepdims=True);sat=np.clip(px[...,:3].max(2,keepdims=True)-px[...,2:3],0,1);p2=px.copy();p2[...,:3]=np.clip(red*np.array([1.75,.2,.17])+sat*np.array([.18,.05,0]),0,1);im=bpy.data.images.new('r',W,Hh);im.pixels=p2.ravel().tolist();im.scale(512,512);im.filepath_raw=HERE+'dragon.jpg';im.file_format='JPEG';im.save()
    c2=np.clip(col.mean(1,keepdims=True)*np.array([1.75,.2,.17]),0,255);save('dragon',[V2],F2,c2,U2,{'tips':tips});E=join(ex)
    load('drag2.blend');o=mesh('Dragon');fr=[grab(o,0,f,'Flying') for f in np.linspace(*[bpy.data.actions[0].frame_range[i] for i in(0,1)],7)[:6]];v0=three(fr[0][0]);f=fr[0][1];sp=np.ptp(v0[:,0]);g={x.name:x.index for x in o.vertex_groups}
    tc=v0[f].mean(1);yy=v0[np.abs(v0[:,0])<sp*.05][:,1];wt=(np.abs(tc[:,0])>sp*.05)&(tc[:,1]>np.percentile(yy,45));ids=np.unique(f[wt]);zz=v0[ids];rm={a:i for i,a in enumerate(ids)};WF=np.array([[rm[i] for i in t] for t in f[wt]]);k=6.6/sp;c0=np.array([0,zz[np.abs(zz[:,0])<sp*.09][:,1].mean(),zz[np.abs(zz[:,0])<sp*.09][:,2].mean()])
    WV=[(three(x[0])[ids]-c0)*k+[0,1.75,-.1] for x in fr];wc=np.tile(hexc('#6d0f16'),(len(ids),1));n=len(ids);save('dragonx',[np.concatenate([w,E[0]]) for w in WV],np.concatenate([WF,E[1]+n]),np.concatenate([wc,E[2]]))
