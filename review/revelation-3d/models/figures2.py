# The four beasts, the angels with the trumpets and vials, the two witnesses, John and the woman clothed with the sun, carved from the author's own sheets.
#   python figures2.py <woman> <witnesses> <vial> <trumpet> <man> <calf> <eagle> <pouring vial> <sounding trumpet> <John> <John astonished> <John in wonder> <John kneeling>   ->  figures2.json, figures2.jpg
# Every outline is measured on a sheet 2000 across.
import carve
from carve import *
WOMAN,WIT,VIAL,TRUMP,MAN,CALF,EAGLE,POUR,SOUND,JOHN,JOHNA,JOHNW,JOHNK=range(13);SK=IM[0].shape[1]/2000;H0=440.
def area(P,w,h):
    im=Image.new('L',(w,h));ImageDraw.Draw(im).polygon([tuple(p) for p in P],fill=1);return np.asarray(im)>0
class Plain(Fig):
    """views: name -> (middle, top, bottom, way lat runs), so that every view is brought to one height"""
    def __init__(s,sheet,views,tall,sgn=1,q=.62,fills=(),lift=.96,sat=1.2,er=2):
        s.er=er;s.sheet=sheet;s.w=views;s.sgn=sgn;s.unit=H0/tall;s.base=100+H0;s.cx=750;s.v={};s.M=[];s.fl=fills;s.lift=lift;s.sat=sat;s.q=q
    def g(s,k):return H0/(s.w[k][2]-s.w[k][1])
    def P(s,k,P):m,t,b,d=s.w[k];g=s.g(k);return [(750+(x-m)*g,100+(y-t)*g) for x,y in P]
    def at(s,la,y,al,yk='s'):return (la*s.g('f') if 'f' in s.w else la*s.g(yk),100+(y-s.w[yk][1])*s.g(yk),750+(al-s.w['s'][0])*s.g('s') if 's' in s.w else 750+al)
    def prep(s,polys):
        for k,Q in polys.items():
            m,t,b,d=s.w[k];X=[p[0] for q in Q for p in q];Y=[p[1] for q in Q for p in q];x0,x1,y0,y1=int(min(X)-12),int(max(X)+12),int(min(Y)-12),int(max(Y)+12);y1=min(y1,1120)
            I=IM[s.sheet];c=I[int(y0*SK):int(y1*SK),int(x0*SK):int(x1*SK)];w,h=x1-x0,y1-y0;sm=cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA)
            u=np.zeros((h,w),bool)
            for q in Q:u|=area([(x-x0,y-y0) for x,y in q],w,h)
            D=nd.distance_transform_edt(u);O=nd.distance_transform_edt(~u);mk=np.where(u,3,2).astype('u1');mk[D>9]=1;mk[O>7]=0
            cv2.grabCut(sm,mk,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK);f=((mk==1)|(mk==3))&(O<4);f=nd.binary_opening(nd.binary_closing(f,np.ones((3,3)))|(D>5),np.ones((3,3)))
            T=c.copy()
            for kk,q,p in s.fl: # take off what is painted over the figure, with its own cloth from close by
                if kk!=k:continue
                z=cv2.resize(area([(x-x0,y-y0) for x,y in q],w,h).astype('u1'),(c.shape[1],c.shape[0]))>0;pc=I[int(p[1]*SK):int(p[3]*SK),int(p[0]*SK):int(p[2]*SK)];pc=np.concatenate([pc,pc[:,::-1]],1);pc=np.concatenate([pc,pc[::-1]],0);tl=np.tile(pc,(c.shape[0]//pc.shape[0]+1,c.shape[1]//pc.shape[1]+1,1))[:c.shape[0],:c.shape[1]].astype(float);tl=tl*.3+nd.gaussian_filter(tl,(40,40,0))*.7;a=nd.gaussian_filter(z.astype(float),3)[...,None];T=(T*(1-a)+tl*a).astype('u1')
            rq=s.q;T=cv2.resize(T,(int(w*SK*rq),int(h*SK*rq)),interpolation=cv2.INTER_AREA);F=cv2.resize(f.astype('u1'),(T.shape[1],T.shape[0]))>0
            e=nd.distance_transform_edt(~nd.binary_erosion(F,iterations=s.er),return_indices=True)[1];a=T[e[0],e[1]][...,::-1]/255.;l=a.mean(2,keepdims=True);a=np.clip((l+(a-l)*s.sat)*s.lift,0,1);im=Image.fromarray((a*255).astype('u1'));pos=place(im)
            g=s.g(k);full=cv2.warpAffine(f.astype('u1')*255,np.float32([[g,0,750+(x0-m)*g],[0,g,100+(y0-t)*g]]),(1500,2000),flags=cv2.INTER_LINEAR)>127
            s.v[k]=((x0,y0),750,d,pos,im.size,full)
    def uv(s,k,lat,y,al):
        (x0,y0),_,d,pos,(w,h),_=s.v[k];m,t,b,_=s.w[k];g=s.g(k);x=m+(al-750)/g if k=='s' else m+d*lat/g;yy=t+(y-100)/g;r=SK*s.q;return np.stack([pos[0]+np.clip((x-x0)*r,2,w-3),pos[1]+np.clip((yy-y0)*r,2,h-3)],1)
    def depth(s,poly,sig=4):
        """how deep the figure is, and where its middle lies, at every height, from the side view"""
        m=pmask(s.P('s',poly))&s.v['s'][5];ys=np.where(m.any(1))[0];lo=np.array([np.where(m[y])[0][0] for y in ys]);hi=np.array([np.where(m[y])[0][-1] for y in ys]);c=nd.gaussian_filter1d((lo+hi)/2.,sig);h=nd.gaussian_filter1d((hi-lo)/2.,sig);return lambda y:np.interp(y,ys,h),lambda y:np.interp(y,ys,c)
    def body(s,front,side,lim=((0,99),),R=90,sig=4):
        H,C=s.depth(side,sig);L=I_(lim);return dict(P=s.P('f',front),front=1,hw=lambda y,l:np.minimum(H(y),L(np.abs(l))),off=[lambda y,l:C(y)],R=R)
    def limb(s,poly,lat,hw,R=20):g=s.g('f');return dict(P=s.P('s',poly),hw=hw*g,off=[x*g for x in lat],R=R*g)
    def cut(s,parts,box,st,**k):return s.carve(parts,box,st,**k)
    def bar(s,P,r,uvf,seg=8,flat=1,smooth=0):return s.rod([s.at(*p) for p in P],np.array(r)*s.g('f'),uvf,seg,flat,smooth)
    def skin(s,k,b):
        r=SK*s.q;(x0,y0),pos=s.v[k][0],s.v[k][3];return lambda t,u:(pos[0]+(b[0]+(b[2]-b[0])*u-x0)*r,pos[1]+(b[1]+(b[3]-b[1])*abs((t*2)%2-1)-y0)*r)
BOX=(-175,175,94,546,560,940)
def inside(m):return [m[0],-m[1],m[2],m[3][:,::-1]]
def turned(f,a,b,prof,k='gold',seg=18):
    a,b=np.array(a,float),np.array(b,float);return f.bar([a+(b-a)*t for t,_ in prof],[r for _,r in prof],sw(k),seg)
def feather(n,sheet,mid,top,bot,P,root,tall,curve,st=4.6,q=.6,lift=.96):
    """one wing off the back view, hung from its root"""
    f=Plain(sheet,{'b':(root[0],top,bot,1)},tall,q=q,lift=lift,er=5);f.prep({'b':[P]});f.base=100+(root[1]-top)*f.g('b');U=f.P('b',P);x=[p[0]-750 for p in U];y=[p[1] for p in U]
    m=f.carve([dict(P=U,front=1,v='b',hw=2.6,off=[0],R=5)],(min(x)-4,max(x)+4,min(y)-4,max(y)+4,-2*st,2*st),st,views=('b',));m[0][:,2]-=m[0][:,2].mean();m[0][:,2]+=curve(m[0][:,0],m[0][:,1]);pack(n,[m])
exec(open(HERE+'figures2_measured.py').read())
finish('figures2',82)
