import bpy,math,random,sys
import os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(HERE,'..','engine'));from cams import *
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def mat(n,c,r=.5,spec=.5,noise=None,bump=0,scale=6,stretch=(1,1,1),c2=None,emit=0):
  m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]
  b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r
  if 'Specular IOR Level' in b.inputs:b.inputs['Specular IOR Level'].default_value=spec
  if emit:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=emit
  if c2:
    tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch
    no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=9;no.inputs['Roughness'].default_value=.62;no.inputs['Distortion'].default_value=noise or 0
    ra=nt.nodes.new('ShaderNodeValToRGB');ra.color_ramp.elements[0].color=(*c,1);ra.color_ramp.elements[1].color=(*c2,1);ra.color_ramp.elements[0].position=.33;ra.color_ramp.elements[1].position=.70
    L=nt.links.new;L(tc.outputs['Object'],mp.inputs[0]);L(mp.outputs[0],no.inputs['Vector']);f=[o for o in no.outputs if o.name in('Fac','Factor')][0];L(f,ra.inputs[0]);L(ra.outputs[0],b.inputs['Base Color'])
    if bump:bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=bump;bu.inputs['Distance'].default_value=.03;L(f,bu.inputs['Height']);L(bu.outputs[0],b.inputs['Normal'])
  return m
def box(n,lo,hi,m,bv=.04,rot=None):
  import bmesh
  me=bpy.data.meshes.new(n);bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);c=[(a+b)/2 for a,b in zip(lo,hi)];s=[b-a for a,b in zip(lo,hi)]
  for v in bm.verts:v.co=Vector((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
  if bv:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bv,min(s)*.45),segments=3,profile=.5,affect='EDGES')
  bm.to_mesh(me);o=bpy.data.objects.new(n,me);o.location=c;sc.collection.objects.link(o);me.materials.append(m)
  if rot:o.rotation_euler=rot
  for p in me.polygons:p.use_smooth=len(p.vertices)==4 and bv>0 and p.area<min(s)*.5
  return o
def cyl(n,r,d,loc,m,rot=(0,0,0),r2=None,v=64,bv=.02):
  bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=d,location=loc,rotation=rot);o=bpy.context.object;o.data.materials.append(m)
  for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
  return o
wall=mat('wall',(.80,.66,.50),.9,.2,c2=(.86,.73,.57),scale=1.2,bump=.05)
wains=mat('wains',(.30,.055,.065),.55,.4,c2=(.36,.07,.08),scale=2,stretch=(3,1,.3),bump=.08)
wood=mat('wood',(.36,.17,.07),.42,.5,noise=1.2,c2=(.62,.34,.15),scale=1.1,stretch=(.35,3.2,3.2),bump=.10)
dark=mat('dark',(.24,.10,.045),.45,.5,noise=1.0,c2=(.40,.19,.085),scale=1.6,stretch=(.4,4,4),bump=.08)
board=mat('board',(.030,.085,.062),.82,.25,noise=2.2,c2=(.068,.145,.115),scale=.42,stretch=(1,1,.7),bump=.02)
Y=6
box('wall',(-16,Y+.35,-8),(16,Y+.7,20),wall,0)
box('wains',(-16,Y+.22,-8),(16,Y+.4,3.55),wains,0);box('rail',(-16,Y+.02,3.5),(16,Y+.4,3.78),dark,.05)
for i in range(-9,10):box(f'groove{i}',(i*1.7-.05,Y+.14,-6),(i*1.7+.05,Y+.24,3.5),dark,.02)
x0,x1,z0,z1=-4.95,4.95,4.62,12.35
box('board',(x0,Y+.05,z0),(x1,Y+.33,z1),board,0)
fw=.24
for n,a,b in(('ft',(x0-fw,Y-.14,z1),(x1+fw,Y+.34,z1+fw)),('fl',(x0-fw,Y-.13,z0-fw),(x0,Y+.33,z1+.02)),('fr',(x1,Y-.13,z0-fw),(x1+fw,Y+.33,z1+.02))):box(n,a,b,wood,.05)
box('ledge',(x0-.3,Y-.75,z0-.24),(x1+.3,Y+.34,z0-.04),wood,.06)
ch=mat('chalk',(.92,.90,.86),.9);cy=mat('chalky',(.95,.72,.22),.9);cp=mat('chalkp',(.92,.42,.46),.9)
for x,m,r in((-3.6,ch,.1),(-2.9,cy,-.25),(3.2,cp,.3),(3.75,ch,-.1)):cyl('c',.075,.62,(x,Y-.42,z0+.035),m,(0,math.pi/2,r))
box('er',(1.7,Y-.62,z0-.04),(2.6,Y-.24,z0+.14),mat('felt',(.12,.10,.10),1),.04);box('erw',(1.7,Y-.62,z0+.14),(2.6,Y-.24,z0+.30),wood,.05)
# desk
box('desk',(-9,-2.6,-.42),(9,3.2,0),wood,.09);box('apron',(-8.6,-2.25,-7),(8.6,2.9,-.42),dark,.03)
# props
red=mat('bookr',(.45,.03,.055),.5,.5);blu=mat('bookb',(.05,.10,.26),.5,.5);pap=mat('paper',(.90,.85,.74),.9);gre=mat('bookg',(.10,.26,.17),.5)
def book(x,y,z,w,d,h,m,r):
  o=box('bk',(x-w/2,y-d/2,z),(x+w/2,y+d/2,z+.07),m,.025,(0,0,r));p=box('bp',(x-w/2+.05,y-d/2+.06,z+.07),(x+w/2-.07,y+d/2-.06,z+h-.07),pap,.0,(0,0,r));q=box('bk2',(x-w/2,y-d/2,z+h-.07),(x+w/2,y+d/2,z+h),m,.025,(0,0,r));s=box('sp',(x-w/2-.03,y-d/2,z),(x-w/2+.06,y+d/2,z+h),m,.03,(0,0,r))
book(3.65,1.4,0,1.9,1.4,.42,blu,.10);book(3.6,1.4,.42,1.7,1.3,.36,red,-.12);book(3.7,1.4,.78,1.5,1.2,.30,gre,.16)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=.42,location=(3.62,1.35,1.47));ap=bpy.context.object;ap.data.materials.append(mat('apple',(.62,.03,.035),.22,.6))
for v in ap.data.vertices:
  r=math.hypot(v.co.x,v.co.y)/.42;v.co.z-=.16*math.exp(-(r*3.2)**2)*(1 if v.co.z>0 else -.6);v.co.x*=1+.10*v.co.z;v.co.y*=1+.10*v.co.z
for p in ap.data.polygons:p.use_smooth=True
cyl('stem',.025,.26,(3.64,1.35,1.86),dark,(.15,.2,0))
bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.44,depth=.95,location=(-4.05,1.6,.475));cup=bpy.context.object;cup.data.materials.append(mat('cup',(.86,.80,.70),.35,.5))
for p in cup.data.polygons:p.use_smooth=len(p.vertices)==4
random.seed(4)
for i,m in enumerate((cy,cp,blu,gre,red,cy)):
  a=i*1.05;o=cyl('pen',.055,1.5,(-4.05+.17*math.cos(a),1.6+.17*math.sin(a),1.15),m,(.16*math.sin(a+1.5),.18*math.cos(a),0));
# clock on wall (seen in close shots)
cyl('ck',.95,.16,(7.0,Y+.25,9.6),dark,(math.pi/2,0,0));cyl('ckf',.84,.18,(7.0,Y+.23,9.6),pap,(math.pi/2,0,0))
# posters
for x,z,m in((-7.0,8.2,cy),(-7.2,5.6,cp),(7.1,6.3,blu)):box('po',(x-.8,Y+.28,z-1.0),(x+.8,Y+.33,z+1.0),m,0)
# light: sun through window panes, big soft window, warm fill, cool rim
sun=bpy.data.lights.new('sun','SUN');sun.energy=6.5;sun.angle=.02;sun.color=(1,.80,.55);so=bpy.data.objects.new('sun',sun);so.rotation_euler=(math.radians(58),0,math.radians(-52));sc.collection.objects.link(so)
bl=mat('blk',(.5,.4,.3),1)
d=so.rotation_euler.to_matrix()@Vector((0,0,-1))
import mathutils
c=Vector((0.3,Y,8.0))-d*14;rx=d.cross(Vector((0,0,1))).normalized();uz=rx.cross(d).normalized()
def quad(a0,a1,b0,b1):
  me=bpy.data.meshes.new('q');P=[c+rx*a+uz*b for a,b in((a0,b0),(a1,b0),(a1,b1),(a0,b1))];me.from_pydata(P,[],[(0,1,2,3)]);o=bpy.data.objects.new('q',me);me.materials.append(bl);sc.collection.objects.link(o);o.visible_camera=False;o.visible_diffuse=False;o.visible_glossy=False
ax=[-2.6,-.9,.9,2.6];bz=[-2.9,-1.0,1.0,2.9]
quad(-30,ax[0]-.0,-30,30);quad(ax[3],30,-30,30);quad(ax[0],ax[3],-30,bz[0]);quad(ax[0],ax[3],bz[3],30)
for a in ax[1:3]:quad(a-.11,a+.11,bz[0],bz[3])
for b in bz[1:3]:quad(ax[0],ax[3],b-.11,b+.11)
def area(loc,tgt,size,e,col):
  l=bpy.data.lights.new('a','AREA');l.size=size;l.energy=e;l.color=col;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
area((-11,-9,13),(0,2,3),7,2100,(1,.90,.76));area((12,-6,7),(0,3,3),8,700,(.62,.74,1));area((0,-15,16),(0,4,5),12,900,(1,.93,.84))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0];bg.inputs[0].default_value=(.75,.68,.62,1);bg.inputs[1].default_value=.36
def cam(k,os=1.0):
  c=CAM[k];cd=bpy.data.cameras.new(k);o=bpy.data.objects.new(k,cd);sc.collection.objects.link(o);o.location=c['p'];o.rotation_euler=(Vector(c['t'])-Vector(c['p'])).to_track_quat('-Z','Y').to_euler()
  cd.sensor_fit='HORIZONTAL';cd.sensor_width=36;cd.lens=36*c['f']/W/os;cd.shift_x=-(c['cx']-W/2)/W/os;cd.shift_y=(c['cy']-H/2)/W/os
  if k!='A':cd.dof.use_dof=True;cd.dof.focus_distance=(Vector(c['t'])-Vector(c['p'])).length;cd.dof.aperture_fstop=.27
  return o
sc.render.engine='CYCLES';cy_=sc.cycles;cy_.device='CPU';cy_.use_denoising=True;cy_.max_bounces=5;cy_.use_adaptive_sampling=True;cy_.adaptive_threshold=.02
try:sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
except Exception as e:print('view',e)
sc.view_settings.exposure=.38
k,scale,sp=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]);os=1.12
sc.camera=cam(k,os);sc.render.resolution_x=int(W*os*scale);sc.render.resolution_y=int(H*os*scale);cy_.samples=sp
sc.render.filepath=os.path.join(HERE,f'plate_{k}{"" if scale==1 or k!="A" else "_test"}.png');sc.render.image_settings.file_format='PNG'
import time;t=time.time();bpy.ops.render.render(write_still=True);print('done',k,round(time.time()-t,1))
