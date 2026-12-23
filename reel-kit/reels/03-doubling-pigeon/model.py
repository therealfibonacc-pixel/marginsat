import bpy, bmesh, math, numpy as np
from mathutils import Vector
C=bpy.context
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name,col,rough=.5,sheen=0,metal=0,emit=0,coat=0,sss=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if sheen:b.inputs['Sheen Weight'].default_value=sheen;b.inputs['Sheen Roughness'].default_value=.4
    if coat:b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.05
    if emit:b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=emit
    return m
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
def mats():
    M={}
    # body: colour painted per vertex, soft feather noise on top
    m=mat('body',(1,1,1),.62,sheen=.35);nt=m.node_tree;b=nt.nodes['Principled BSDF']
    a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='Col'
    n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=9;n.inputs['Detail'].default_value=3
    tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.6,1.6,.55)
    nt.links.new(tc.outputs['Object'],mp.inputs[0]);nt.links.new(mp.outputs[0],n.inputs['Vector'])
    oi=nt.nodes.new('ShaderNodeObjectInfo')
    hs=nt.nodes.new('ShaderNodeHueSaturation')
    mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=.80;mr.inputs['To Max'].default_value=1.22
    nt.links.new(oi.outputs['Random'],mr.inputs['Value'])
    ma=nt.nodes.new('ShaderNodeMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=.5;ma.inputs[2].default_value=.76
    nt.links.new(n.outputs['Fac'],ma.inputs[0])
    mu=nt.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';nt.links.new(ma.outputs[0],mu.inputs[0]);nt.links.new(mr.outputs[0],mu.inputs[1])
    nt.links.new(a.outputs['Color'],hs.inputs['Color']);nt.links.new(mu.outputs[0],hs.inputs['Value']);nt.links.new(hs.outputs[0],b.inputs['Base Color'])
    bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.18;bp.inputs['Distance'].default_value=.06
    nt.links.new(n.outputs['Fac'],bp.inputs['Height']);nt.links.new(bp.outputs[0],b.inputs['Normal'])
    M['body']=m
    M['white']=mat('white',(.93,.93,.90),.18,coat=.6)
    M['iris']=mat('iris',lin('#ff8a1f'),.25,coat=.8)
    M['pupil']=mat('pupil',(.004,.004,.006),.06,coat=1)
    M['glint']=mat('glint',(1,1,1),.3,emit=3)
    M['frame']=mat('frame',lin('#e0202f'),.22,coat=.8)
    M['beak']=mat('beak',lin('#f59a2c'),.38,coat=.25)
    M['mouth']=mat('mouth',lin('#7a1f26'),.5)
    M['cere']=mat('cere',lin('#f4efe6'),.55)
    M['feet']=mat('feet',lin('#ec6a55'),.5)
    M['bar']=mat('bar',lin('#262b45'),.6,sheen=.3)
    M['scarf']=mat('scarf',lin('#c81e2e'),.85,sheen=.8)
    M['lid']=mat('lid',lin('#39456f'),.6,sheen=.3)
    return M
ELL=(1.0,.97,1.0)
def body_r(d):
    # d: unit directions (n,3) -> radius; a round bird with a slightly narrower head and a full chest
    z=d[:,2];y=d[:,1]
    r=1.0-.10*np.clip(z-.25,0,1)**1.2+.035*np.exp(-((z+.15)/.45)**2)*np.clip(-y,0,1)
    r-=.05*np.clip(-z-.72,0,1)/.28
    return r
def smooth(o):
    for p in o.data.polygons:p.use_smooth=True
def addmesh(name,bpyop,m,loc=(0,0,0),sc=(1,1,1),rot=(0,0,0),**k):
    bpyop(**k);o=C.object;o.name=name;o.location=loc;o.scale=sc;o.rotation_euler=rot
    o.data.materials.append(m);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);smooth(o);return o
def on_body(az,el,h=0):
    """point on the body: az 0 = front (-y), + to bird's left(+x); el up"""
    d=np.array([[math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)]])
    p=d[0]*(body_r(d)[0]+h)*np.array(ELL);return Vector(p),Vector(d[0])
def build(M,wing=0.,beak=0.,look=(0,0),blink=0.,wide=0.,lid=.42,seg=(64,40),q_=1.):
    """returns ONE joined mesh object of the pigeon, ball radius ~1, centre at origin, facing -y"""
    S=lambda n:max(8,int(round(n*q_)))
    parts=[]
    us=bpy.ops.mesh.primitive_uv_sphere_add
    b=addmesh('b',us,M['body'],segments=seg[0],ring_count=seg[1],radius=1)
    me=b.data;n=len(me.vertices);co=np.empty(n*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    d=co/np.linalg.norm(co,axis=1,keepdims=True);co=d*body_r(d)[:,None]*np.array(ELL)
    # tail nub: pull the back out a little
    t=np.exp(-(((d[:,0])/.30)**2+((d[:,2]+.28)/.22)**2))*(d[:,1]>0);co[:,1]+=.34*t;co[:,2]+=.02*t
    me.vertices.foreach_set('co',co.ravel())
    x,y,z=d.T
    head=np.array(lin('#41507f'));neck1=np.array(lin('#1f9d8a'));neck2=np.array(lin('#8a4fb0'));belly=np.array(lin('#c3cbdc'));back=np.array(lin('#8c99ba'));tail=np.array(lin('#39415f'))
    s=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
    zz=z+.10*np.cos(np.arctan2(x,-y))*0+.16*np.clip(y,0,1)
    f=s(-.35,.55,y)[:,None];base=belly*(1-f)+back*f
    k=(s(-.30,-.10,zz))[:,None];col=base*(1-k)+neck2*k
    k=(s(-.08,.08,zz))[:,None];col=col*(1-k)+neck1*k
    k=(s(.06,.24,zz))[:,None];col=col*(1-k)+head*k
    k=t[:,None];col=col*(1-k)+tail*k
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT');ca.data.foreach_set('color',np.c_[col,np.ones(n)].ravel().astype('f'))
    parts.append(b)
    # eyes + glasses
    for s_ in(-1,1):
        p,dr=on_body(s_*.40,.36);q=dr.to_track_quat('Z','Y').to_euler()
        er=.235*(1+.12*wide)
        e=addmesh('eye',us,M['white'],loc=p-dr*.075,sc=(er,er,.17),rot=q,segments=S(32),ring_count=max(5,S(18)),radius=1);parts.append(e)
        # iris/pupil shifted by look
        az=s_*.40+look[0]*.10-s_*.035;el=.36+look[1]*.10
        p2,d2=on_body(az,el);q2=d2.to_track_quat('Z','Y').to_euler()
        ir=.135*(1-.22*wide)
        parts.append(addmesh('ir',us,M['iris'],loc=p2+d2*.052,sc=(ir,ir,.05),rot=q2,segments=S(24),ring_count=max(5,S(12)),radius=1))
        parts.append(addmesh('pu',us,M['pupil'],loc=p2+d2*.075,sc=(ir*.62,ir*.62,.042),rot=q2,segments=S(24),ring_count=max(5,S(12)),radius=1))
        g=p2+d2*.118+Vector((.045,0,.05))
        if blink<=0:parts.append(addmesh('gl',us,M['glint'],loc=g-Vector((0,0,.05*(lid>.2))),sc=(.026,.026,.015),rot=q2,segments=S(10),ring_count=max(5,S(6)),radius=1))
        cut=-2 if blink>0 else 1-2*lid
        if lid>0 or blink>0:
            o=addmesh('lid',us,M['lid'],segments=S(36),ring_count=S(24),radius=1);bm=bmesh.new();bm.from_mesh(o.data)
            # slice the shell at the lid line, tilted a little so he looks unimpressed
            if blink<=0:bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,cut,0),plane_no=(s_*.10,-1,0),clear_outer=True)
            bm.to_mesh(o.data);bm.free();smooth(o);o.location=p-dr*.070;o.rotation_euler=q;o.scale=(er*1.05,er*1.05,.222);parts.append(o)
            # dark lash line along the edge
            vs=[];fs=[];N=S(20)
            for i in range(N+1):
                if blink>0:a=math.pi*(.12+.76*i/N);lx=-math.cos(a)*.86;ly=-.10-.42*math.sin(a)
                else:lx=(-1+2*i/N)*math.sqrt(max(0,1-cut*cut))*.97;ly=cut+s_*.10*lx
                lz=math.sqrt(max(0,1-lx*lx-ly*ly))
                v=Vector((lx*er*1.05,ly*er*1.05,lz*.222));w=.020*(1-.6*abs(-1+2*i/N)**3)
                for j in range(6):b_=2*math.pi*j/6;vs.append(v+Vector((0,w*math.cos(b_),w*math.sin(b_))))
            for i in range(N):
                for j in range(6):fs.append((i*6+j,(i+1)*6+j,(i+1)*6+(j+1)%6,i*6+(j+1)%6))
            me=bpy.data.meshes.new('ls');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('ls',me);C.collection.objects.link(o);me.materials.append(M['pupil']);smooth(o);o.location=p-dr*.070;o.rotation_euler=q;parts.append(o)
        parts.append(addmesh('fr',bpy.ops.mesh.primitive_torus_add,M['frame'],loc=p+dr*.055,rot=q,major_radius=.275,minor_radius=.036,major_segments=S(40),minor_segments=max(6,int(10*q_))))
        # temple arm
        n_=S(22);vs=[];fs=[]
        for i in range(n_+1):
            a0=s_*(.66+.86*i/n_);pa,da=on_body(a0,.375-.10*(i/n_)**2,.018)
            for j in range(6):b_=2*math.pi*j/6;vs.append(pa+da*.026*math.cos(b_)+Vector((0,0,.030*math.sin(b_))))
        for i in range(n_):
            for j in range(6):fs.append((i*6+j,(i+1)*6+j,(i+1)*6+(j+1)%6,i*6+(j+1)%6))
        me=bpy.data.meshes.new('ar');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('ar',me);C.collection.objects.link(o);me.materials.append(M['frame']);smooth(o);parts.append(o)
    pb,db=on_body(0,.40,.055)
    parts.append(addmesh('br',us,M['frame'],loc=pb,sc=(.115,.03,.03),segments=S(16),ring_count=max(5,S(8)),radius=1))
    # beak
    def cone(nm,l,w,h,m,pitch,z0):
        o=addmesh(nm,us,m,segments=S(28),ring_count=max(5,S(16)),radius=1);me=o.data
        for v in me.vertices:
            u=(1-v.co.y)/2 # 0 at back .. 1 at tip(-y)
            taper=(1-u**1.7)**.62 if u<1 else 0
            v.co=Vector((v.co.x*w*(.35+.95*taper),-u*l,v.co.z*h*(.25+1.0*taper)-.10*l*u**2.2*(1 if nm=='bu' else -.2)))
        p,_=on_body(0,.13);o.location=(0,p.y+.05,p.z+z0);o.rotation_euler=(pitch,0,0);return o
    parts.append(cone('bd',.31,.145,.055,M['beak'],math.radians(4+30*beak),-.035))
    parts.append(cone('bu',.37,.165,.095,M['beak'],math.radians(-2-12*beak),.03))
    if beak>.2:
        p,_=on_body(0,.13);parts.append(addmesh('mo',us,M['mouth'],loc=(0,p.y-.03,p.z-.01),sc=(.12,.10,.05+.05*beak),segments=S(16),ring_count=max(5,S(10)),radius=1))
    for s_ in(-1,1):
        p,_=on_body(0,.13);parts.append(addmesh('ce',us,M['cere'],loc=(s_*.055,p.y-.06,p.z+.125),sc=(.068,.095,.052),segments=S(16),ring_count=max(5,S(10)),radius=1))
    # scarf: ring on the body surface
    N=S(72);K=max(6,int(12*q_));vs=[];fs=[]
    for i in range(N):
        a=2*math.pi*i/N;el=-.16-.05*math.cos(a);wob=.012*math.sin(a*7)
        c,dr=on_body(a,el,.015);t1=dr.cross(Vector((0,0,1))).normalized();up=t1.cross(dr).normalized()*-1
        for j in range(K):
            b_=2*math.pi*j/K;vs.append(c+dr*(.075+wob)*math.cos(b_)+up*(.125+wob)*math.sin(b_))
    for i in range(N):
        for j in range(K):fs.append((i*K+j,((i+1)%N)*K+j,((i+1)%N)*K+(j+1)%K,i*K+(j+1)%K))
    me=bpy.data.meshes.new('sc');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('sc',me);C.collection.objects.link(o);me.materials.append(M['scarf']);smooth(o);parts.append(o)
    p,dr=on_body(.42,-.26,.07);parts.append(addmesh('kn',us,M['scarf'],loc=p,sc=(.115,.10,.12),segments=S(20),ring_count=max(5,S(12)),radius=1))
    for k_,(a_,l_) in enumerate(((.36,.24),(.56,.20))):
        p2,d2=on_body(a_,-.50,.05);parts.append(addmesh('ta',us,M['scarf'],loc=p2,sc=(.085,.05,l_),rot=(-.55,(.12,-.18)[k_],a_),segments=S(20),ring_count=max(5,S(12)),radius=1))
    # wings
    for s_ in(-1,1):
        r=math.radians
        o=addmesh('w',us,M['body'],segments=S(32),ring_count=max(5,S(20)),radius=1);me=o.data;cl=[]
        nv=len(me.vertices);cc=np.empty(nv*3);me.vertices.foreach_get('co',cc);cc=cc.reshape(-1,3)
        # local wing: hinge at origin, extends down (-z), thin in x, long in y
        u=(1-cc[:,2])/2 # 0 top..1 tip
        dn=np.clip(u*.90,0,.98);w=np.c_[cc[:,0]*.075*(1-.4*u)-s_*(1-np.sqrt(1-dn**2))*.80*(1-min(1,wing*1.6)),cc[:,1]*.43*(1-.42*u**2)+.20*u**1.5,-u*.90+.05]
        cwing=np.array(lin('#9aa6c6'))[None]*np.ones((nv,1));dk=np.array(lin('#262b45'))
        for c0 in(.52,.72):
            kk=np.exp(-((u-c0)/.045)**6)[:,None];cwing=cwing*(1-kk)+dk*kk
        kk=s(.86,.97,u)[:,None];cwing=cwing*(1-kk)+dk*kk
        me.vertices.foreach_set('co',w.ravel())
        ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT');ca.data.foreach_set('color',np.c_[cwing,np.ones(nv)].ravel().astype('f'))
        p,dr=on_body(s_*1.66,-.02,.085);o.location=p
        o.rotation_euler=(0,s_*(-r(2)-r(122)*wing),s_*.09);parts.append(o)
    # tail + feet
    p,dr=on_body(math.pi,-.28,.22)
    parts.append(addmesh('tl',us,M['bar'],loc=p+Vector((0,.02,.0)),sc=(.21,.27,.055),rot=(.28,0,0),segments=S(24),ring_count=max(5,S(12)),radius=1))
    for s_ in(-1,1):
        fx=s_*.30
        parts.append(addmesh('lg',us,M['feet'],loc=(fx,-.10,-.94),sc=(.05,.05,.09),segments=S(12),ring_count=max(5,S(8)),radius=1))
        for a in(-.5,0,.5):
            parts.append(addmesh('to',us,M['feet'],loc=(fx+math.sin(a)*.12,-.12-math.cos(a)*.12,-.985),sc=(.042,.135,.034),rot=(0,0,a),segments=S(12),ring_count=max(5,S(8)),radius=1))
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    C.view_layer.objects.active=b;bpy.ops.object.join();b.location=(0,0,0);bpy.ops.object.transform_apply()
    return b

VAR=[dict(),dict(look=(1.2,0)),dict(look=(-1.2,0)),dict(blink=1),dict(beak=.8),dict(lid=0,wide=1,wing=.10),
     dict(lid=0,wide=1,wing=.95,beak=.7),dict(lid=0,wide=1,wing=.55),dict(lid=0,wide=1,wing=.22,beak=.9),dict(look=(0,1.0),lid=.28)]
