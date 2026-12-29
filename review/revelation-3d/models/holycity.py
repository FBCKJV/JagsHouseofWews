# The holy city, "foursquare": one plan of streets and blocks for its sides and one for its top, modelled and shaded in Blender (free, `pip install bpy`).
#   python holycity.py            ->  holycity.json (the houses, the cornice, the coping, and where everything stands), cityside.jpg, citytop.jpg (the pavement of gold)
# The great palaces and the pavement of gold are the author's own sheets (city.json, gold.jpg); the smaller houses about them are modelled here.
import bpy,bmesh,json,math,random,base64,os,sys
import numpy as np
from mathutils import Matrix,Vector
HERE=os.path.dirname(os.path.abspath(__file__));P=lambda f:os.path.join(HERE,f)
rnd=random.Random(21);CITY=json.load(open(P('city.json')))
hexc=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
GOLD,PALE,DEEP,GLASS,PEARL,GREEN,WATER=map(hexc,('#e6b550','#f6dc98','#b97a22','#ffe9a8','#f4efe8','#5f8f45','#8fdcf2'))
GEMS=[hexc(c) for c in('#2b57c9','#1fae62','#b3202c','#8a4fc0','#59b7b0','#e0a53a')]
class Mesh:
    def __init__(s):s.v=[];s.f=[];s.c=[];s.e=[]
    def face(s,pts,c,e=0):
        n=len(s.v);s.v+=pts;s.f.append(tuple(range(n,n+len(pts))));s.c.append(c);s.e.append(e)
    def box(s,x0,x1,y0,y1,z0,z1,c,e=0,bottom=False,taper=0):
        a=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)];t=taper;b=[(x0+t,y0+t,z1),(x1-t,y0+t,z1),(x1-t,y1-t,z1),(x0+t,y1-t,z1)]
        for i in range(4):j=(i+1)%4;s.face([a[i],a[j],b[j],b[i]],c,e)
        s.face(b,c,e)
        if bottom:s.face(a[::-1],c,e)
    def lathe(s,prof,n,c,cx=0,cy=0,e=0,ph=0):
        for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
            for i in range(n):
                a,b=[(i+k)/n*2*math.pi+ph for k in(0,1)];q=lambda r,t,z:(cx+math.cos(t)*r,cy+math.sin(t)*r,z);cc=c(z0) if callable(c) else c
                if r1<1e-4:s.face([q(r0,a,z0),q(r0,b,z0),q(0,0,z1)],cc,e)
                elif r0<1e-4:s.face([q(0,0,z0),q(r1,b,z1),q(r1,a,z1)],cc,e)
                else:s.face([q(r0,a,z0),q(r0,b,z0),q(r1,b,z1),q(r1,a,z1)],cc,e)
    # a row of lit, round-headed windows on all four sides of a box
    def lights(s,hx,hy,z,w,h,nx,ny,d=.012):
        for sx,(L,n,off) in((0,(hx,nx,hy)),(1,(hy,ny,hx)),(2,(hx,nx,hy)),(3,(hy,ny,hx))):
            R=Matrix.Rotation(sx*math.pi/2,3,'Z')
            for i in range(n):
                x=(-1+(2*i+1)/n)*L*.88;arc=[(x-w,z),(x+w,z)]+[(x+math.cos(a)*w,z+h+math.sin(a)*w) for a in(0,math.pi/4,math.pi/2,3*math.pi/4,math.pi)]
                s.face([tuple(R@Vector((p,-off-d,q))) for p,q in arc],GLASS,1)
                for k in(-1,1):s.face([tuple(R@Vector((x+k*w*1.25+j*w*.22,-off-d*2.2,q))) for j,q in((-1,z-.01),(1,z-.01),(1,z+h+w*.5),(-1,z+h+w*.5))],PALE)
def house(): # an arcaded house about a garden court
    m=Mesh();m.box(-.5,.5,-.5,.5,0,.06,PALE);t=.27
    for x0,x1,y0,y1 in((-.46,.46,-.46,-.46+t),(-.46,.46,.46-t,.46),(-.46,-.46+t,-.46+t,.46-t),(.46-t,.46,-.46+t,.46-t)):m.box(x0,x1,y0,y1,.06,.62,GOLD)
    m.box(-.49,.49,-.49,-.43+t,.62,.66,PALE);m.box(-.49,.49,.43-t,.49,.62,.66,PALE);m.box(-.49,-.43+t,-.49,.49,.62,.66,PALE);m.box(.43-t,.49,-.49,.49,.62,.66,PALE)
    m.lights(.46,.46,.12,.055,.12,5,5);m.lights(.46,.46,.4,.04,.08,7,7)
    m.box(-.19,.19,-.19,.19,.06,.1,GREEN);m.lathe([(.0,.1),(.13,.2),(.15,.32),(.08,.44),(0,.5)][1:],6,GREEN)
    for x in(-.4,.4):
        for y in(-.4,.4):m.box(x-.075,x+.075,y-.075,y+.075,.66,.8,GOLD);m.lathe([(.1,.8),(.07,.88),(0,1.02)],6,DEEP,x,y)
    return m
def hall(): # a pillared hall
    m=Mesh();m.box(-.5,.5,-.42,.42,0,.05,PALE);m.box(-.47,.47,-.39,.39,.05,.1,PALE);m.box(-.34,.34,-.26,.26,.1,.6,GOLD);m.lights(.34,.26,.18,.04,.2,5,3)
    for i in range(7):
        x=-.42+.14*i
        for y in(-.34,.34):m.lathe([(.034,.1),(.026,.14),(.024,.54),(.036,.6)],6,PEARL,x,y)
    for y in(-.17,0,.17):
        for x in(-.42,.42):m.lathe([(.034,.1),(.026,.14),(.024,.54),(.036,.6)],6,PEARL,x,y)
    m.box(-.47,.47,-.39,.39,.6,.67,PALE);z,r=.67,.92
    for i in range(9): # the roof, in ribs
        a,b=-.49+i*.98/9,-.49+(i+1)*.98/9;c=GOLD if i%2 else tuple(v*.8 for v in GOLD)
        for k in(-1,1):q=[(a,k*.41,z),(b,k*.41,z),(b,0,r),(a,0,r)];m.face(q if k<0 else q[::-1],c)
    m.box(-.5,.5,-.02,.02,r-.03,r+.03,PALE)
    m.face([(.47,-.41,z),(.47,.41,z),(.47,0,r)],GOLD);m.face([(-.47,.41,z),(-.47,-.41,z),(-.47,0,r)],GOLD)
    for x in(-.475,.475):m.face([(x,-.09*(1 if x>0 else -1),.71),(x,.09*(1 if x>0 else -1),.71),(x,0,.85)],GEMS[0],.6)
    return m
def dome(): # a round house with a dome of pearl
    m=Mesh();m.box(-.48,.48,-.48,.48,0,.07,PALE);m.box(-.4,.4,-.4,.4,.07,.5,GOLD);m.lights(.4,.4,.14,.055,.14,4,4);m.box(-.44,.44,-.44,.44,.5,.56,PALE)
    m.lathe([(.33,.56),(.33,.8),(.36,.82),(.36,.86)],12,GOLD)
    for i in range(12):
        a=(i+.5)/12*2*math.pi;c,s=math.cos(a),math.sin(a);R=.325;w=.035;m.face([(c*R-s*k,s*R+c*k,z) for k,z in((-w,.6),(w,.6),(w,.73),(0,.78),(-w,.73))],GLASS,1)
    m.lathe([(.34,.86),(.338,.93),(.315,1.02),(.265,1.1),(.19,1.17),(.08,1.23)],20,PEARL);m.lathe([(.08,1.22),(.06,1.32),(.085,1.34),(0,1.5)],6,GOLD)
    for x in(-.37,.37):
        for y in(-.37,.37):m.lathe([(.055,.56),(.05,.7),(.075,.72),(0,.88)],6,DEEP,x,y)
    return m
def tower(): # a stepped tower, a jewel at its head
    m=Mesh();m.box(-.46,.46,-.46,.46,0,.08,PALE);z=.08
    for h,w,n in((.42,.4,4),(.38,.31,3),(.34,.23,2),(.3,.15,2)):
        m.box(-w,w,-w,w,z,z+h,GOLD);m.lights(w,w,z+.07,w*.13,h*.45,n,n);m.box(-w-.03,w+.03,-w-.03,w+.03,z+h,z+h+.035,PALE,bottom=True);z+=h+.035
    m.lathe([(.14,z),(.1,z+.12),(.04,z+.3)],8,DEEP);m.lathe([(.03,z+.28),(.07,z+.36),(0,z+.48)],6,GEMS[1],e=.6);return m
def garden(): # a grove about a pool
    m=Mesh();m.box(-.5,.5,-.5,.5,0,.05,PALE);m.box(-.45,.45,-.45,.45,.05,.07,GREEN);m.lathe([(.22,.07),(.22,.11),(.18,.11)],12,PALE);m.lathe([(.18,.1),(0,.1001)],12,WATER,e=.35)
    for i in range(8):
        a=i/8*2*math.pi+.39;r=.36+.04*(i%2);x,y=math.cos(a)*r,math.sin(a)*r;k=.8+.3*((i*5)%3)/2;m.lathe([(.015,.07),(.015,.16)],4,DEEP,x,y);m.lathe([(.03*k,.13),(.095*k,.2),(.1*k,.29),(.05*k,.4),(0,.44)],6,lambda z:tuple(c*(1+(z-.2)*.9) for c in GREEN),x,y)
    return m
def cornice(): # one length of the cube's edge: x along it, set with a jewel on either outward face
    m=Mesh() # out over the top (z) and out over the side (y)
    pr=[(-.3,-.02),(-.3,.34),(.1,.34),(.16,.46),(.34,.46),(.46,.34),(.46,.16),(.34,.1),(.34,-.3),(-.02,-.3)]
    for a,b in zip(pr,pr[1:]):m.face([(-.5,-a[0],a[1]),(.5,-a[0],a[1]),(.5,-b[0],b[1]),(-.5,-b[0],b[1])][::-1],PALE if a==(.34,.1) else GOLD)
    for (x,k) in((-.25,0),(.25,1)):
        for side in(0,1):
            c=(x,.1,.34) if side==0 else (x,-.34,-.1);u=Vector((1,0,0));w=Vector((0,1,0)) if side==0 else Vector((0,0,1));n=Vector((0,0,1)) if side==0 else Vector((0,-1,0));C=Vector(c);q=[C+u*.17*i+w*.13*j for i,j in((-1,0),(0,-1),(1,0),(0,1))]
            for i in range(4):
                p=[q[i],q[(i+1)%4],C+n*.09]
                if (p[1]-p[0]).cross(p[2]-p[0]).dot(n)<0:p=p[::-1]
                m.face([tuple(z) for z in p],k,.45) # the jewel's colour is given where it stands
    return m
def coping(): # one length of the top of the jasper wall
    J=hexc('#a9d6bd');m=Mesh();m.box(-.5,.5,-.56,.56,0,.1,PALE,bottom=True);m.box(-.5,.5,-.62,.62,.1,.22,J,bottom=True);m.box(-.27,.27,-.5,-.3,.22,.62,J);m.box(-.31,.31,-.54,-.26,.62,.7,GOLD,bottom=True,taper=.04);m.box(-.5,.5,-.49,-.36,.22,.36,J)
    m.box(-.14,.14,-.62,-.44,-3.66,-.37,J);m.box(-.2,.2,-.68,-.44,-4.2,-3.7,J,taper=.03);m.box(-.19,.19,-.67,-.44,-.35,0,GOLD,taper=0);m.face([(-.09,-.685,-.18),(0,-.685,-.27),(.09,-.685,-.18),(0,-.685,-.09)],0,.5);return m
KIT=dict(house=house(),hall=hall(),dome=dome(),tower=tower(),garden=garden(),cornice=cornice(),coping=coping())

bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.threads_mode='FIXED';sc.render.threads=4
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.light_settings.distance=1.2
def obj(name,m):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in m.v],[],m.f);me.update();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);return o
def ambient(o,ground=True): # how much of the sky each corner sees, looked at from a little inside its face, so that no corner is buried in its neighbour
    from mathutils.bvhtree import BVHTree
    me=o.data;t=BVHTree.FromPolygons([v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);out_=[];g=random.Random(3);D=[]
    for i in range(72):a,u=i*2.39996,(i+.5)/72;q=math.sqrt(u);D.append((math.cos(a)*q,math.sin(a)*q,math.sqrt(1-u)))
    for p in me.polygons:
        n=p.normal;u=n.orthogonal().normalized();v=n.cross(u)
        for i in p.vertices:
            e=p.center-me.vertices[i].co;c=me.vertices[i].co+e*min(.22,.022/max(e.length,1e-6))+n*.006;k=0
            for x,y,z in D:
                d=u*x+v*y+n*z;h=t.ray_cast(c,d,1.1)[3]
                if ground and d.z<-1e-4 and c.z/-d.z<1.1:h=1 if h is None else h
                k+=h is None
            out_.append(k/72)
    return np.array(out_)
out={'kit':{}};B=lambda a:base64.b64encode(a.tobytes()).decode();protos={}
for name,m in KIT.items():
    o=obj(name,m);ao=ambient(o,name not in('cornice','coping'));pos=[];col=[];k=0;s=5/32767
    for f,c,e in zip(m.f,m.c,m.e):
        n=len(f);gem=isinstance(c,int);cc=(1,1,1) if gem else c
        for i in range(1,n-1):
            for j in(0,i,i+1):
                p=m.v[f[j]];pos.append((p[0],p[2],-p[1]));q=.3+.7*min(1,float(ao[k+j])*1.12) if e<.3 else 1;col.append([min(255,int(x*q*255)) for x in cc]+[int((.5+e*.5 if gem else e*.5)*255)])
        k+=n
    out['kit'][name]={'p':B(np.round(np.array(pos)/s).astype('i2')),'c':B(np.array(col,'u1')),'s':s};print(name,len(pos)//3,'triangles');protos[name]=o;o.hide_render=True;o.location=(0,0,-500)

# ---- the plan: x across, z along (three.js), streets between blocks; what = one of the author's palaces or a house of the kit
E=21.3
def plan(top):
    L=[];lots=[];cuts=[3.1,7.4,8.0,12.3,12.9,17.0,17.6,E] if not top else [1.0,5.4,6.6,10.9,11.5,15.8,16.4,E]
    xs=[(cuts[i],cuts[i+1]) for i in range(0,8,2)];zc=[1.0,5.6,6.2,10.8,11.4,16.0,16.6,E];zs=[(zc[i],zc[i+1]) for i in range(0,8,2)]
    for sx in(-1,1):
        for sz in(-1,1):
            for i,(a,b) in enumerate(xs):
                for j,(c,d) in enumerate(zs):
                    x,z,w,h=sx*(a+b)/2,sz*(c+d)/2,b-a,d-c
                    if top and (math.hypot(max(abs(x)-w/2,0),max(abs(z)-h/2,0))<7.2 or (z>-2 and abs(x)-w/2<6.4)):continue
                    lots.append((x,z,w,h));face=0 if abs(x)>abs(z) else 1;rot=(-math.pi/2 if x>0 else math.pi/2) if face==0 else (math.pi if z>0 else 0)
                    low=not top and z>16;r=rnd.random();near=max(0,1-math.hypot(x,z)/26)
                    if low:
                        for u in(-1,1):
                            for v in(-1,1):L.append((rnd.choice(['garden','garden','house']),x+u*w/4,z+v*h/4,rot,1.9))
                    elif r<(.5 if top else .36):
                        k=rnd.choice(['spire','dome','tower']);q=(min(w,h)*.985)/(2*CITY[k]['half']);L.append((k,x,z,rot,q:=min(q,4.35) if not top else min(q,8.5+near*2)))
                        if CITY[k]['half']*2*q<w*.55:
                            for u in(-1,1):
                                for v in(-1,1):L.append((rnd.choice(['house','dome2','garden','tower2']),x+u*w*.345,z+v*h*.345,rot,1.25))
                    elif r<.8:
                        for u in(-1,1):
                            for v in(-1,1):
                                k=rnd.choices(['house','hall','dome2','tower2','garden'],[3,2,2,3,1.4])[0];L.append((k,x+u*w*.25,z+v*h*.25,rot+rnd.choice([0,math.pi/2]),1.95 if k!='tower2' else 1.7+rnd.random()*.3+near*(.5 if top else 0)*0))
                    else:
                        g=rnd.random()<.5;L.append(('garden' if g else 'house',x,z,rot,min(w,h)*.52))
                        for u in(-1,0,1):
                            for v in(-1,0,1):
                                if u or v:L.append((rnd.choice(['house','dome2','tower2','hall','house']),x+u*w*.345,z+v*h*.345,rot+rnd.choice([0,math.pi/2]),1.22))
    return L,lots
name=lambda k:{'dome2':'dome','tower2':'tower'}.get(k,k) if k in('dome2','tower2') else k
def paving(which): # the pavement as the light falls on it among the houses, looked at straight down; the houses shade it but are not seen
    L,lots=plan(which=='top');made=[]
    for k,x,z,r,s in L:
        if k in CITY:
            me=protos.get('_'+k)
            if not me:
                m=Mesh();R=CITY[k]['rings'];m.lathe([(q[1]*1.25,q[0]) for q in R if q[1]>.02],4,GOLD,ph=math.pi/4);me=protos['_'+k]=obj('_'+k,m);me.hide_render=True;me.location=(0,0,-500)
            o=bpy.data.objects.new('h',me.data)
        else:o=bpy.data.objects.new('h',protos[{'dome2':'dome','tower2':'tower'}.get(k,k)].data)
        sc.collection.objects.link(o);o.location=(x,-z,0);o.rotation_euler=(0,0,r);o.scale=(s,s,s);o.visible_camera=False;made.append(o)
    def mat(n,build):
        m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();d=t.nodes.new('ShaderNodeBsdfDiffuse');u=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(d.outputs[0],u.inputs[0]);build(t,d);return m
    lin=lambda c:tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in c)+(1,)
    def tiles(size,mul):
        def b(t,d):
            g=t.nodes.new('ShaderNodeNewGeometry');s_=t.nodes.new('ShaderNodeVectorMath');s_.operation='SCALE';s_.inputs[3].default_value=1/size;i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(P('gold.jpg'),check_existing=True);x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=mul
            t.links.new(g.outputs['Position'],s_.inputs[0]);t.links.new(s_.outputs[0],i.inputs[0]);t.links.new(i.outputs[0],x.inputs[6]);t.links.new(x.outputs[2],d.inputs[0])
        return b
    flat=lambda c:(lambda t,d:setattr(d.inputs[0],'default_value',lin(c)))
    street,plinth,kerb=mat('s',tiles(5.5,(1.5,1.45,1.35,1))),mat('p',tiles(3.2,(1.05,.95,.8,1))),mat('k',flat(PALE));gem=[mat('g%d'%i,flat(c)) for i,c in enumerate(GEMS)]
    def slab(x,z,w,h,z0,z1,m):
        q=Mesh();q.box(x-w/2,x+w/2,-z-h/2,-z+h/2,z0,z1,GOLD);o=obj('slab',q);o.data.materials.append(m);made.append(o)
    slab(0,0,44,44,-.1,0,street)
    for x,z,w_,h in lots:slab(x,z,w_+.1,h+.1,0,.05,kerb);slab(x,z,w_-.12,h-.12,.05,.06,plinth)
    # a line of jewels down the midst of each street
    n=0
    if which=='side':
        for z in[i*.55 for i in range(-39,40)]:
            for x in(-2.2,2.2):slab(x,z,.2,.2,0,.02,gem[n%6]);n+=1
        for x in[i*.55 for i in range(5,39)]:
            for k in(-1,1):slab(k*x,0,.2,.2,0,.02,gem[n%6]);n+=1
    else:
        for i in range(132):a=i/132*2*math.pi;slab(math.cos(a)*7.0,math.sin(a)*7.0,.2,.2,0,.02,gem[i%6])
        for i in range(30):
            for k in(-1,1):slab(k*6.1,6+i*.52,.2,.2,0,.02,gem[(i)%6])
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=44;co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);co.location=(0,0,60);sc.camera=co;made.append(co)
    sc.render.resolution_x=sc.render.resolution_y=2048;sc.cycles.samples=20;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;sc.view_settings.view_transform='Standard';sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=84;sc.render.filepath=P('city%s.jpg'%which);bpy.ops.render.render(write_still=True)
    for o in made:bpy.data.objects.remove(o)
    names=['spire','dome','tower','house','hall','dome2','tower2','garden'];return [[names.index(k),round(x,2),round(z,2),round(r,3),round(s,2)] for k,x,z,r,s in L]
for q in('side','top'):out[q]=paving(q);print(q,len(out[q]),'standing')
json.dump(out,open(P('holycity.json'),'w'),separators=(',',':'))
