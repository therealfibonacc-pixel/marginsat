# the pigeon on his own, four expressions, rendered in Blender (Cycles). Start here for a new Reel.
import time;from model import *
reset();M=mats();s=C.scene
xs=[VAR[0],VAR[6],VAR[3],VAR[1]]
for i,k in enumerate(xs):
    o=build(M,**k);o.location=(2.5*(i%2)-1.25,0,1+2.5*(1-i//2));o.rotation_euler=(0,0,[0,-.35,.4,.9][i])
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True;s.render.resolution_x=900;s.render.resolution_y=900
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.78,.85,1);w.node_tree.nodes['Background'].inputs[1].default_value=.6
def area(loc,en,size,col):
    l=bpy.data.lights.new('a','AREA');l.energy=en;l.size=size;l.color=col;o=bpy.data.objects.new('a',l);C.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,2))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-5,-7,8),900,4,(1,.94,.85));area((6,-4,3),250,5,(.8,.88,1));area((2,6,7),600,3,(1,.95,.9))
c=bpy.data.cameras.new('c');c.lens=60;o=bpy.data.objects.new('c',c);C.collection.objects.link(o);o.location=(0,-10.5,3.2);o.rotation_euler=(Vector((0,0,2.2))-o.location).to_track_quat('-Z','Y').to_euler();s.camera=o
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
import os;s.render.filepath=os.path.abspath('bird_preview.png');t=time.time();bpy.ops.render.render(write_still=True);print('T',time.time()-t, sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH')//4)
