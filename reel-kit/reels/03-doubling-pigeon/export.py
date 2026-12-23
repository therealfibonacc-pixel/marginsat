import sys;sys.argv=['x'];exec(open('scene.py').read().split("if __name__=='__main__':")[0])
from mathutils.bvhtree import BVHTree
G=setup(.5,16);S=G['S'];dg=C.evaluated_depsgraph_get()
MID=['body','white','iris','pupil','glint','frame','beak','mouth','cere','feet','bar','scarf','lid']
rng=np.random.default_rng(1);R=rng.normal(size=(40,3));R/=np.linalg.norm(R,axis=1)[:,None]
def dump(o,fh):
    me=o.data;me.calc_loop_triangles();n=len(me.vertices);co=np.empty(n*3,'f4');me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    no=np.empty(n*3,'f4');me.vertex_normals.foreach_get('vector',no);no=no.reshape(-1,3)
    tr=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('vertices',tr);tm=np.empty(len(me.loop_triangles),'i4');me.loop_triangles.foreach_get('material_index',tm)
    names=[m.name.split('.')[0] for m in me.materials];mp=np.array([MID.index(x) for x in names]);tm=mp[tm]
    vm=np.zeros(n,'i4');vm[tr.reshape(-1,3).ravel()]=np.repeat(tm,3)
    col=np.empty(n*4,'f4');me.color_attributes['Col'].data.foreach_get('color',col);col=col.reshape(-1,4)[:,:3].copy()
    for m in me.materials:
        k=MID.index(m.name.split('.')[0])
        if k:col[vm==k]=np.array(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)[:3]
    bv=BVHTree.FromPolygons([tuple(x) for x in co],[tuple(x) for x in tr.reshape(-1,3)]);ao=np.ones(n,'f4')
    for i in range(n):
        N=Vector(no[i]);p=Vector(co[i])+N*.012;h=0;w=0
        for r in R:
            d=Vector(r);c=d.dot(N)
            if c<0:d=-d;c=-c
            w+=c;q=bv.ray_cast(p,d,.6)
            if q[0] is not None:h+=c*(1-q[3]/.6)
        ao[i]=1-h/w
    np.array([n,len(tr)//3],'i4').tofile(fh);np.c_[co,no,col,ao,vm.astype('f4')].astype('f4').tofile(fh);np.c_[tr.reshape(-1,3),tm].astype('i4').tofile(fh);return n,len(tr)//3
t=time.time()
with open('birds.bin','wb') as fh:
    for c in(G['hi'],G['lo']):
        for o in c.objects:print(o.name,dump(o,fh),flush=True)
print('birds',time.time()-t)
# room -> one mesh with lightmap
for o in list(C.scene.objects):
    if o.type=='MESH' and o.name in('pts','shards','cracks','pane','sign'):bpy.data.objects.remove(o)
bpy.ops.object.select_all(action='DESELECT')
obs=[o for o in C.scene.objects if o.type=='MESH']
for o in obs:
    o.select_set(True);C.view_layer.objects.active=o
bpy.ops.object.convert(target='MESH');bpy.ops.object.join();o=C.object;me=o.data;bpy.ops.object.transform_apply()
print([u.name for u in me.uv_layers]);lm=me.uv_layers.new(name='LM');me.uv_layers.active=lm
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.004,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
L=1024;im=bpy.data.images.new('lm',L,L,float_buffer=True)
for m in me.materials:
    nt=m.node_tree;n=nt.nodes.new('ShaderNodeTexImage');n.image=im;nt.nodes.active=n;n.select=True
    u=nt.nodes.new('ShaderNodeUVMap');u.uv_map='LM';nt.links.new(u.outputs[0],n.inputs[0])
    for x in nt.nodes:
        if x.type=='TEX_IMAGE' and x is not n:u2=nt.nodes.new('ShaderNodeUVMap');u2.uv_map='UVMap';nt.links.new(u2.outputs[0],x.inputs[0])
S.cycles.max_bounces=5;S.cycles.diffuse_bounces=4;S.render.bake.use_pass_color=False;S.render.bake.margin=6
def bake(d,i,spp):
    t=time.time();S.cycles.samples=spp;S.cycles.use_adaptive_sampling=False;S.render.bake.use_pass_direct=d;S.render.bake.use_pass_indirect=i;bpy.ops.object.bake(type='DIFFUSE');a=np.empty(L*L*4,'f4');im.pixels.foreach_get(a);print('bake',time.time()-t,a.reshape(-1,4)[:,:3].mean(),flush=True);return a.reshape(L,L,4)[:,:,:3].copy()
li=[x for x in S.objects if x.type=='LIGHT'];sun=[x for x in li if x.data.type=='SUN'][0]
sun.hide_render=True;A=bake(True,True,40)
for x in li:x.hide_render=x is not sun
S.world.node_tree.nodes['Background'].inputs[1].default_value=0;B=bake(False,True,24)
np.save('lmA.npy',A);np.save('lmB.npy',B)
me.calc_loop_triangles();nt_=len(me.loop_triangles);n=len(me.vertices);co=np.empty(n*3,'f4');me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
tl=np.empty(nt_*3,'i4');me.loop_triangles.foreach_get('loops',tl);tv=np.empty(nt_*3,'i4');me.loop_triangles.foreach_get('vertices',tv);tm=np.empty(nt_,'i4');me.loop_triangles.foreach_get('material_index',tm)
cn=np.empty(len(me.loops)*3,'f4');me.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3)
def uv(nm):a=np.empty(len(me.loops)*2,'f4');me.uv_layers[nm].uv.foreach_get('vector',a);return a.reshape(-1,2)
u1,u2=uv('UVMap'),uv('LM');names=[m.name.split('.')[0] if not m.name.endswith('.png') and '.png' not in m.name else m.name for m in me.materials];print(names)
cols=[tuple(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)[:3]+(m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value,) for m in me.materials]
import json;json.dump(dict(names=names,cols=cols,nt=nt_),open('room.json','w'))
np.c_[co[tv],cn[tl],u1[tl],u2[tl],np.repeat(tm,3)].astype('f4').tofile('room.bin')

if os.path.exists('baked_light.npz'):os.remove('baked_light.npz')  # drive.py now uses the fresh lmA/lmB bake
