import sys,time,struct,os;from model import *
from scipy.interpolate import PchipInterpolator as PI
from scipy.spatial import Voronoi
from mathutils import Quaternion,Matrix
T0,TB,FEND=1.5,16.25,528
def frames(path='sim.bin'):
    b=open(path,'rb').read();o=0;out=[]
    while o<len(b):
        f,n=struct.unpack_from('ii',b,o);o+=8;out.append(np.frombuffer(b,'f4',14*n,o).reshape(n,14));o+=56*n
    return out
def pch(k):
    a=np.array(k,float);return PI(a[:,0],a[:,1])
Dk=pch([(0,np.log(4.1)),(1.25,np.log(4.75)),(1.6,np.log(6.2)),(2.5,np.log(11.5)),(3.5,np.log(19)),(4.5,np.log(30)),(5.5,np.log(44)),(6.5,np.log(60)),(7.5,np.log(77)),(8.6,np.log(89)),(12.6,np.log(91)),(14.1,np.log(91)),(16.2,np.log(82)),(16.6,np.log(87)),(17.7,np.log(93))])
Hk=pch([(0,43),(1.25,42),(2.5,38),(4.5,31),(8.6,23.8),(16.2,23.6),(16.5,27),(17.1,37),(17.5,43),(18,43)])
Zk=pch([(0,7.52),(1.25,7.55),(2.5,8.3),(3.5,8.8),(4.5,10),(5.5,13),(6.5,18),(7.5,22),(8.6,24),(14,24),(18,23.6)])
def cam(t):
    d=float(np.exp(Dk(t)));z=float(Zk(t));h=float(Hk(t))
    e=.06*np.exp(-d/30)
    sx=.012*np.sin(t*1.3)+.006*np.sin(t*2.9+1);sz=.010*np.sin(t*1.1+2)
    x=0;yaw=0
    pos=np.array([d*sx,16-d*np.cos(e),z+d*(sz+np.sin(e))]);tg=np.array([0,16,z])
    if 14.6<=t<TB:
        for tc,a in((14.65,.10),(15.3,.16),(15.88,.24)):
            if t>=tc:pos=pos+a*np.exp(-(t-tc)*9)*np.array([np.sin(t*90),0,np.cos(t*77)])
    if t>=TB:
        a=1.6*np.exp(-(t-TB)*3.2)+.25;tg=tg+a*np.array([np.sin(t*61),0,np.cos(t*53)])
    return pos,tg,h
def rate(u):return 1 if u<.06 else 1-(u-.06)/.06*.80 if u<.12 else .20 if u<.62 else .20+(u-.62)/.23 if u<.85 else 1.2
def simt(u):return sum(rate((i+.5)/300) for i in range(int(u*300)))/300
def img(n,emit=0,rough=.6,sc=None):
    m=mat(n,(1,1,1),rough);nt=m.node_tree;i=nt.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(os.path.abspath(n));b=nt.nodes['Principled BSDF'];nt.links.new(i.outputs[0],b.inputs['Base Color'])
    if emit:nt.links.new(i.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emit
    return m
def box(a,b,m,bev=0,name='bx'):
    a=Vector(a);b=Vector(b);bpy.ops.mesh.primitive_cube_add(size=1);o=C.object;o.name=name;o.location=(a+b)/2;o.scale=b-a;bpy.ops.object.transform_apply(location=False,rotation=False);o.data.materials.append(m)
    if bev:md=o.modifiers.new('b','BEVEL');md.width=bev;md.segments=3;smooth(o)
    return o
def quad(p,m,uv=((0,0),(1,0),(1,1),(0,1)),name='q'):
    me=bpy.data.meshes.new(name);me.from_pydata(p,[],[(0,1,2,3)]);u=me.uv_layers.new();[setattr(u.data[i],'uv',uv[i]) for i in range(4)];me.materials.append(m);o=bpy.data.objects.new(name,me);C.collection.objects.link(o);return o
def light(loc,to,en,sx,sy,col,spread=180,vis=False):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.energy=en;l.size=sx;l.size_y=sy;l.color=col;l.spread=math.radians(spread);o=bpy.data.objects.new('a',l);C.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=vis;o.visible_glossy=vis;return o
def coll(name,vs):
    c=bpy.data.collections.new(name)
    for i,o in enumerate(vs):
        o.name=f'{name}{i:02d}'
        for x in list(o.users_collection):x.objects.unlink(o)
        c.objects.link(o)
    return c
def setup(res=1.0,spp=16):
    reset();S=C.scene;M=mats()
    hi=coll('h',[build(M,**k) for k in VAR]);lo=coll('l',[build(M,**k,seg=(28,18),q_=.5) for k in VAR])
    # room
    cream=mat('cream',lin('#f3dfb4'),.85);wain=mat('wain',lin('#2f8a83'),.6);trim=mat('trim',lin('#fff6e2'),.5);fr=mat('fr',lin('#8f1226'),.4,coat=.3);ceil=mat('ceil',lin('#fbf3e0'),.9)
    fl=img('floor.png',rough=.38);wood=mat('wood',lin('#e0a65c'),.4,coat=.3);metal=mat('metal',lin('#5a6072'),.3,metal=.9);chair=mat('chair',lin('#e8553d'),.45);dark=mat('dark',lin('#15161c'),.6);hall=mat('hall',lin('#33364a'),.8)
    quad([(-30,-110,0),(30,-110,0),(30,40,0),(-30,40,0)],fl,((0,0),(2,0),(2,3.6),(0,3.6)),'floor')
    quad([(-15,40,0),(15,40,0),(15,40,48),(-15,40,48)],cream);quad([(-15,0,48),(-15,40,48),(15,40,48),(15,0,48)],ceil)
    quad([(15,40,0),(15,0,0),(15,0,48),(15,40,48)],cream)
    # left wall with a tall window hole y 9..31, z 17..41
    for a,b in(((0,0),(40,17)),((0,41),(40,48)),((0,17),(9,41)),((31,17),(40,41))):quad([(-15,a[0],a[1]),(-15,b[0],a[1]),(-15,b[0],b[1]),(-15,a[0],b[1])],cream)
    for y in(9,16.3,23.7,31):box((-15.5,y-.35,17),(-14.8,y+.35,41),trim)
    for z in(17,25,33,41):box((-15.5,9,z-.35),(-14.8,31,z+.35),trim)
    sky=mat('sky',lin('#bfe6ff'),1,emit=3.2);o=quad([(-22,-5,5),(-22,50,5),(-22,50,60),(-22,-5,60)],sky);o.visible_shadow=False;o.visible_diffuse=False
    # wainscot, rail, skirting
    for a,b in(((-15,39.7,0),(15,40,11)),((-15,0,0),(-14.75,40,11)),((14.75,0,0),(15,40,11))):box(a,b,wain)
    for a,b in(((-15,39.4,11),(15,40,11.8)),((-15,0,11),(-14.45,40,11.8)),((14.45,0,11),(15,40,11.8)),((-15,39.5,0),(15,40,1.3)),((-15,0,0),(-14.5,40,1.3)),((14.5,0,0),(15,40,1.3))):box(a,b,trim)
    # board
    box((-11.6,39.2,17.6),(11.6,40,34.4),mat('bw',lin('#a8692f'),.5),.12);quad([(-11,39.15,18.4),(11,39.15,18.4),(11,39.15,33.6),(-11,39.15,33.6)],img('board.png',rough=.9));box((-11,38.3,17.3),(11,39.4,17.9),trim)
    for x in(-6,-5,2.5):box((x,38.5,17.9),(x+.8,38.75,18.15),trim)
    # desk, laptop, pencil, chair
    box((-6,12.2,5.7),(6,19.8,6.3),wood,.18)
    for x in(-5.4,5.0):
        for y in(12.8,18.8):box((x,y,0),(x+.4,y+.4,5.7),metal)
    box((-5.2,15.2,6.3),(-1.2,18.2,6.5),metal,.06);sc=img('screen.png',emit=1.1,rough=.3)
    a=math.radians(14);L=[(-5.2,18.2,6.5),(-1.2,18.2,6.5),(-1.2,18.2+2.7*math.sin(a),6.5+2.7*math.cos(a)),(-5.2,18.2+2.7*math.sin(a),6.5+2.7*math.cos(a))]
    quad(L,sc);quad([(x+(-.12 if i in(0,3) else .12),y+.08,z+(.12 if i>1 else -.05)) for i,(x,y,z) in enumerate(L)],metal)
    bpy.ops.mesh.primitive_cylinder_add(radius=.12,depth=2.6,vertices=12);o=C.object;o.location=(3.6,14.2,6.42);o.rotation_euler=(math.pi/2,0,1.1);o.data.materials.append(mat('pcl',lin('#f3b61f'),.4))
    quad([(2.0,14.8,6.32),(4.6,15.3,6.32),(4.0,18.6,6.32),(1.4,18.1,6.32)],trim)
    box((-2.6,22,3.4),(2.6,26.5,3.9),chair,.2);box((-2.6,26.5,5.4),(2.6,27.1,9.6),chair,.25)
    for x in(-2.4,2.1):
        for y in(22.2,26.1):box((x,y,0),(x+.3,y+.3,3.4 if y<25 else 8),metal)
    # front frame
    for a,b in(((-16.2,-.7,0),(-15,.3,49.4)),((15,-.7,0),(16.2,.3,49.4)),((-16.2,-.7,48),(16.2,.3,49.4)),((-15,-.7,0),(15,.3,.35))):box(a,b,fr)
    for a,b in(((-60,-.5,0),(-16.2,0,90)),((16.2,-.5,0),(60,0,90)),((-16.2,-.5,49.4),(16.2,0,90))):box(a,b,hall)
    # lights
    light((0,20,47.6),(0,20,0),17000,22,30,(1,.93,.80));light((10,-130,64),(0,8,18),170000,50,44,(1,.95,.88))
    sl=bpy.data.lights.new('sun','SUN');sl.energy=5.2;sl.angle=.03;sl.color=(1,.86,.62);so=bpy.data.objects.new('sun',sl);C.collection.objects.link(so);so.rotation_euler=Vector((1.0,.25,-1.05)).to_track_quat('-Z','Y').to_euler()
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.55,.68,.9,1);bg.inputs[1].default_value=.22
    # instancer
    me=bpy.data.meshes.new('pts');po=bpy.data.objects.new('pts',me);C.collection.objects.link(po)
    ng=bpy.data.node_groups.new('g','GeometryNodeTree');ng.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');ng.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=ng.nodes;gi=N.new('NodeGroupInput');go=N.new('NodeGroupOutput');ip=N.new('GeometryNodeInstanceOnPoints');ci=N.new('GeometryNodeCollectionInfo');ci.inputs['Collection'].default_value=hi;ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=True
    def na(n,t):
        a=N.new('GeometryNodeInputNamedAttribute');a.data_type=t;a.inputs['Name'].default_value=n;return [x for x in a.outputs if x.enabled and x.name=='Attribute'][0]
    l=ng.links;l.new(gi.outputs[0],ip.inputs['Points']);l.new(ci.outputs[0],ip.inputs['Instance']);ip.inputs['Pick Instance'].default_value=True
    l.new(na('var','INT'),ip.inputs['Instance Index']);l.new(na('rot','QUATERNION'),ip.inputs['Rotation']);l.new(na('scl','FLOAT_VECTOR'),ip.inputs['Scale']);l.new(ip.outputs[0],go.inputs[0])
    md=po.modifiers.new('g','NODES');md.node_group=ng
    # glass
    gm=bpy.data.materials.new('glass');gm.use_nodes=True;nt=gm.node_tree;nt.nodes.clear();ou=nt.nodes.new('ShaderNodeOutputMaterial');mx=nt.nodes.new('ShaderNodeMixShader');tr=nt.nodes.new('ShaderNodeBsdfTransparent');gl=nt.nodes.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.02;gl.inputs[0].default_value=(.9,.97,1,1);tr.inputs[0].default_value=(.95,.98,.98,1);mx.inputs[0].default_value=.045
    nt.links.new(tr.outputs[0],mx.inputs[1]);nt.links.new(gl.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],ou.inputs[0])
    gs=gm.copy();gs.name='shard';gs.node_tree.nodes['Mix Shader'].inputs[0].default_value=.20;gs.node_tree.nodes['Transparent BSDF'].inputs[0].default_value=(.86,.95,.96,1)
    edge=mat('edge',(.75,.95,1),.2,emit=1.6);crk=mat('crk',(1,1,1),.4,emit=1.5)
    pane=quad([(-15,-.02,.3),(15,-.02,.3),(15,-.02,48),(-15,-.02,48)],gm,name='pane');sg=quad([(-4.6,0,-3.18),(4.6,0,-3.18),(4.6,0,3.18),(-4.6,0,3.18)],img('sign.png',rough=.7,emit=.12),name='sign');sg.location=(-9.4,-.12,16.6);sg.rotation_euler=(0,math.radians(-2.5),0)
    cb=bpy.data.cameras.new('c');cb.sensor_fit='HORIZONTAL';cb.sensor_width=36;co=bpy.data.objects.new('c',cb);C.collection.objects.link(co);S.camera=co;cb.clip_end=400;cb.dof.use_dof=True;cb.dof.aperture_blades=0
    r=S.render;r.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=spp;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.05;S.cycles.adaptive_min_samples=max(4,spp//2);S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.denoising_prefilter='FAST'
    try:S.cycles.denoising_quality='BALANCED'
    except Exception as e:print(e)
    S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2;S.cycles.transmission_bounces=2;S.cycles.transparent_max_bounces=12;S.cycles.caustics_reflective=False;S.cycles.caustics_refractive=False;S.cycles.sample_clamp_indirect=4;S.cycles.blur_glossy=1
    r.resolution_x=int(1080*res);r.resolution_y=int(1920*res);r.resolution_percentage=100;r.use_persistent_data=True
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=0
    r.image_settings.file_format='JPEG';r.image_settings.quality=97
    # shards
    rng=np.random.default_rng(5);cx,cz=2.0,23.0;n=300
    ang=rng.uniform(0,2*np.pi,n);rad=30*rng.random(n)**1.25;sd=np.c_[cx+rad*np.cos(ang),cz+rad*np.sin(ang)*1.1];sd=sd[(abs(sd[:,0])<14.9)&(sd[:,1]>.5)&(sd[:,1]<47.8)]
    al=np.r_[sd,sd*[-1,1]+[30,0],sd*[-1,1]-[30,0],sd*[1,-1]+[0,.6],sd*[1,-1]+[0,96]];vo=Voronoi(al)
    polys=[vo.vertices[vo.regions[vo.point_region[i]]] for i in range(len(sd))]
    ed=[]
    for (a,b),(i,j) in zip(vo.ridge_vertices,vo.ridge_points):
        if a>=0 and b>=0 and i<len(sd) and j<len(sd):ed.append((vo.vertices[a],vo.vertices[b]))
    sh=bpy.data.meshes.new('shards');so2=bpy.data.objects.new('shards',sh);C.collection.objects.link(so2);sh.materials.append(gs);sh.materials.append(edge)
    cr=bpy.data.meshes.new('cracks');cro=bpy.data.objects.new('cracks',cr);C.collection.objects.link(cro);cr.materials.append(crk)
    rv=rng.normal(size=(len(sd),6));
    G=dict(S=S,po=po,me=me,ci=ci,hi=hi,lo=lo,pane=pane,sign=sg,co=co,cb=cb,polys=polys,ed=ed,sh=sh,cr=cr,rv=rv,sd=sd,cx=cx,cz=cz,cro=cro,so2=so2);return G
def fill(me,name,typ,arr,key):
    a=me.attributes.get(name)
    if a and len(a.data)!=len(arr):me.attributes.remove(a);a=None
    if not a:a=me.attributes.new(name,typ,'POINT')
    a=me.attributes[name];a.data.foreach_set(key,arr.ravel())
def frame(G,fr,f):
    t=f/30;a=fr[min(f,len(fr)-1)].copy();n=len(a);pos,tg,h=cam(t);S=G['S']
    G['ci'].inputs['Collection'].default_value=G['hi'] if t<6.6 or t>TB+.55 and n<100 else G['lo']
    co=G['co'];co.location=pos;fw=Vector(tg)-Vector(pos);q=fw.to_track_quat('-Z','Y');co.rotation_euler=q.to_euler();G['cb'].lens=18/math.tan(math.radians(h/2))
    G['cb'].dof.focus_distance=max(1.5,np.linalg.norm(pos-np.array([0,16,z0(t)]))-1.0) if t<8 else 92;G['cb'].dof.aperture_fstop=.09+ .0 if t<2 else .09+(t-2)*.12 if t<8 else 50
    # hero bird: hits the lens in exactly the pose the video opens on
    th=TB+.70;te=(FEND-1)/30
    if t>=th:
        i=HERO(fr);u=min(1,(t-th)/(te-th-.06));p0=fr[int(round(th*30))][i,:3];k=u**1.7;end=np.array(pos)+np.array(fw.normalized())*3.35;a[i,:3]=p0*(1-k)+end*k+np.array([0,0,5*np.sin(np.pi*k)*(1-k)])
        q0=Quaternion(fr[int(round(th*30))][i,3:7]);q1=(-fw).to_track_quat('-Y','Z');sp=Quaternion((1,0,0),6.283*(1-k));qq=q0.slerp(q1 @ sp,min(1,u*2.2));a[i,3:7]=qq;a[i,10]=[6,7,8,7][(f//2)%4] if u<.93 else 5
        if u>=1:a[i,7:10]=(1.16,.72,1.16)
        # keep others out of the lens
        d=np.linalg.norm(a[:,:3]-pos,axis=1);bad=(d<7);bad[i]=False;a=a[~bad];n=len(a)
    if t<1.5:  # idle life for the first shot: breathing, a slow head-tilt, a blink
        br=.012*math.sin(t*5.2);a[0,7:10]=(1-br*.5,1-br*.5,1+br);tl=.10*math.sin(max(0,t-.15)*2.4);Q=Quaternion((0,1,0),tl)@Quaternion((0,0,1),.10*math.sin(t*1.9));a[0,3:7]=Q
        a[0,10]=3 if .62<t<.74 else 4 if 1.0<t<1.3 else 0
        if t>1.32:sq=(t-1.32)/.18;a[0,7:10]=(1+.13*sq,1+.13*sq,1-.18*sq)
        a[0,2]=6.3+a[0,9]*1.0
    me=G['me']
    if len(me.vertices)!=n:
        me.clear_geometry();me.vertices.add(n)
    me.vertices.foreach_set('co',a[:,:3].ravel());sc=a[:,7:10].copy()
    if t>9 and t<TB:  # squash against the glass
        c=np.clip((2.2-a[:,1])/1.1,0,1);sc[:,1]*=1-.13*c;sc[:,0]*=1+.05*c;sc[:,2]*=1+.05*c
    fill(me,'rot','QUATERNION',a[:,3:7],'value');fill(me,'scl','FLOAT_VECTOR',sc,'vector');fill(me,'var','INT',a[:,10].astype('i4'),'value');me.update()
    vis=pos[1]<-1.5;G['pane'].hide_render=t>=TB or not vis;G['sign'].hide_render=not vis and t<TB
    # cracks
    v=[];fc=[]
    if 14.6<t<TB:
        R=0
        for tc,r_ in((14.65,5.5),(15.3,12.5),(15.88,30)):
            if t>=tc:R=r_*(1-.35*math.exp(-(t-tc)*16))
        for p,q_ in G['ed']:
            dp=[math.hypot(p[0]-G['cx'],p[1]-G['cz']),math.hypot(q_[0]-G['cx'],q_[1]-G['cz'])]
            if min(dp)<R:
                if max(dp)>R:
                    k=(R-min(dp))/(max(dp)-min(dp)+1e-6);i_,o_=(p,q_) if dp[0]<dp[1] else (q_,p);p=i_;q_=i_+(o_-i_)*k
                d=q_-p;L=np.hypot(*d)
                if L<1e-3:continue
                nn=np.array([-d[1],d[0]])/L*.045;b=len(v)
                for w in(p+nn,q_+nn,q_-nn,p-nn):v.append((w[0],-.07,w[1]))
                fc.append((b,b+1,b+2,b+3))
    G['cr'].clear_geometry();G['cr'].from_pydata(v,[],fc);G['cr'].update()
    # shards
    v=[];fc=[];mi=[]
    if t>=TB:
        s=simt(t-TB)+.004
        for i,P in enumerate(G['polys']):
            c=P.mean(0);dx,dz=c[0]-G['cx'],c[1]-G['cz'];d=math.hypot(dx,dz);r_=G['rv'][i];fo=math.exp(-d/26)
            vel=np.array([dx*2.0*fo+r_[0]*7,-(48+95*fo*(.8+.25*abs(r_[1]))),dz*2.0*fo+14*fo+r_[2]*8]);pc=np.array([c[0],-.05,c[1]])+vel*s+np.array([0,0,-35])*s*s
            if pc[2]<.2:pc[2]=.2
            ax=Vector((r_[3],r_[4]*.6,r_[5]));Rm=np.array(Matrix.Rotation(s*(5+6*abs(r_[1])),3,ax.normalized()));sc_=.94;K=len(P);b=len(v)
            for yy in(-.05,.05):
                for w in P:v.append(tuple(pc+Rm@np.array([(w[0]-c[0])*sc_,yy,(w[1]-c[1])*sc_])))
            fc.append(tuple(range(b,b+K)));mi.append(0);fc.append(tuple(range(b+2*K-1,b+K-1,-1)));mi.append(0)
            for j in range(K):fc.append((b+j,b+(j+1)%K,b+K+(j+1)%K,b+K+j));mi.append(1)
        sg=G['sign'];sg.location=(-9.4-16*s,-.12-70*s,16.6+16*s-30*s*s);sg.rotation_euler=(2.2*s*2,-.04+1.5*s*2,1.2*s*2)
    m=G['sh'];m.clear_geometry();m.from_pydata(v,[],fc)
    if mi:m.polygons.foreach_set('material_index',mi)
    m.update();G['so2'].hide_render=not v;G['cro'].hide_render=not G['cr'].vertices
def z0(t):return float(Zk(t))
_h=[None]
def HERO(fr):
    if _h[0] is None:
        a=fr[int(round((TB+.70)*30))];s=(abs(a[:,0])/5+abs(a[:,2]-24)/6+abs(a[:,1]+38)/14);_h[0]=int(np.argmin(s))
    return _h[0]
if __name__=='__main__':
    mode=sys.argv[1];res=float(sys.argv[2]);spp=int(sys.argv[3]);G=setup(res,spp);fr=frames();os.makedirs('fr',exist_ok=True)
    fs=[int(round(float(x)*30)) for x in sys.argv[4].split(',')] if mode=='s' else range(*map(int,sys.argv[4].split(',')))
    for f in fs:
        out=f'test_{f:04d}.jpg' if mode=='s' else f'fr/{f:04d}.jpg'
        if mode!='s' and os.path.exists(out):continue
        t=time.time();frame(G,fr,f);G['S'].render.filepath=os.path.abspath('tmp_%s.jpg'%os.getpid());bpy.ops.render.render(write_still=True);os.replace('tmp_%s.jpg'%os.getpid(),out);print('[%d] %.1fs'%(f,time.time()-t),flush=True)
