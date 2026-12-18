"""Blender 5.3. Run in background on TU5-cutaway.blend. Native keys, no playback scripts."""
import bpy, math, sys
from pathlib import Path
from math import sin,cos,pi,sqrt,asin,atan2,radians
from mathutils import Vector
from bisect import bisect_right
root=Path(__file__).resolve().parent
S=bpy.context.scene
O=S.objects
assert S.name=='TU5 | Intake cutaway' and len(O)==427
S.name='TU5 | Four strokes'
S.frame_start=1
S.frame_end=240
S.render.fps=30
S.render.fps_base=1
S.sync_mode='FRAME_DROP'
S['Pose']='720 degree teaching cycle. Nominal bore and stroke. Cam profiles and phase are illustrative.'
S['Cycle']='1 intake / 61 compression / 121 power / 181 exhaust / 241 wrap'
for i,n in enumerate(['INTAKE','COMPRESSION','POWER','EXHAUST']):
    S.timeline_markers.new(n,frame=1+i*60)
S.timeline_markers.new('SPARK',frame=119)
def key(o,path,f,i=-1):
    o.keyframe_insert(data_path=path,index=i,frame=f)
def turn(o,a,f):
    o.rotation_euler.y=a
    key(o,'rotation_euler',f,1)
def move(o,x,z,f):
    o.location.x=x
    o.location.z=z
    key(o,'location',f,0); key(o,'location',f,2)
crank=O['Crank • 41 mm throw']
rod=O['Connecting rod • big end']
piston=O['Piston • wrist axis']
# Support function for a flat follower. Smoothly join base circle to eccentric nose.
# The same profile determines both the mesh and the lift at each crank angle.
def profile(t):
    gap=17.5*cos(t)-9
    ramp=2.1
    w=min(1,max(0,(gap+ramp)/(2*ramp)))
    return 13+max(0,gap-ramp)+ramp*w*w,-17.5*sin(t)*w
def reshape(o,scale):
    vs=o.data.vertices
    N=len(vs)//2
    for i in range(N):
        t=-2*pi*i/N
        h,d=profile(t)
        for v in [vs[i],vs[i+N]]:
            v.co.x=scale*(h*sin(t)+d*cos(t))
            v.co.z=scale*(h*cos(t)-d*sin(t))
    o.data.update()
banks=[]
for name,peak in [('Intake',110),('Exhaust',610)]:
    shaft=O[name+' • camshaft']
    pulley=O[name+' • cam pulley']
    for child in shaft.children:
        if child.name.startswith('Cam lobe'):reshape(child,1)
        if child.name.startswith('Lobe • inset'):reshape(child,.84)
    pairs=[]
    for i in [1,2]:
        valve=O[name+' • valve '+str(i)]
        spring=next(o for o in valve.parent.children if o.name.startswith('Return spring'))
        spring.location.z=41.8
        # Keep wire thickness constant while the coil pitch changes.
        pts=spring.data.splines[0].points
        for j,pt in enumerate(pts):
            t=j/(len(pts)-1)
            pt.co=(9.3*cos(10*pi*t),9.3*sin(10*pi*t),22*t,1)
        spring.data.bevel_depth=1.25
        bucket=next(o for o in valve.children if o.name.startswith('Hydraulic bucket'))
        bucket.scale.x=bucket.scale.y=15.1/13.3
        pairs.append((valve,spring))
    banks.append((shaft,pulley,pairs,radians(peak)))
# Recover the closed belt centre line from the static backing strip.
verts=O['Synchronous belt • backing'].data.vertices
path=[Vector((v.co.x,v.co.z)) for v in list(verts)[::4]]
path.append(path[0])
dist=[0.]
tangent=[]
for p,q in zip(path,path[1:]):
    dist.append(dist[-1]+(q-p).length)
    tangent.append((q-p).normalized())
teeth=sorted([o for o in O if o.name.startswith('Drive tooth')],key=lambda o:o.name)
pitch=dist[-1]/len(teeth)
previous=[None]*len(teeth)
def animate_belt(f,angle):
    # Forty teeth pass in two crank turns, an integer pitch wrap for the loop.
    for i,o in enumerate(teeth):
        s=((i+angle*10/pi)*pitch)%dist[-1]
        j=bisect_right(dist,s)-1
        d=tangent[j]
        p=path[j]+d*(s-dist[j])+Vector((d.y,-d.x))*.8
        a=-atan2(d.y,d.x)
        if previous[i] is not None:a+=round((previous[i]-a)/(2*pi))*2*pi
        previous[i]=a
        move(o,p.x,p.y,f)
        turn(o,a,f)
rollers=[o for o in O if o.name.startswith('Guide roller')]
# Translucent charge at the cut plane, with an independent pent-roof section.
fx=bpy.data.collections.new('09   /   Combustion cues')
S.collection.children.link(fx)
gas=bpy.data.materials.new('Charge • intake to exhaust')
gas.use_nodes=True
nt=gas.node_tree
emit=nt.nodes.new('ShaderNodeEmission')
transparent=nt.nodes.new('ShaderNodeBsdfTransparent')
mix=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(transparent.outputs[0],mix.inputs[1]);nt.links.new(emit.outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
def sheet(name,pts,z):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([(x,0,h) for x,h in pts],[],[tuple(range(len(pts)))])
    mesh.materials.append(gas)
    ob=bpy.data.objects.new(name,mesh);fx.objects.link(ob)
    ob.location=(0,-1,z);ob.visible_shadow=False
    ob.visible_diffuse=False;ob.visible_glossy=False
    ob.display_type='SOLID';ob.hide_select=True
    return ob
charge=sheet('Cylinder charge',[(-39,0),(39,0),(39,1),(-39,1)],0)
roof=sheet('Chamber charge',[(-39,0),(39,0),(7,13),(-7,13)],205)
light=bpy.data.lights.new('Ignition • plug','POINT')
flash=bpy.data.objects.new('Spark • burn',light);fx.objects.link(flash)
flash.location=(0,-6,211)
light.color=(1,.37,.075)
light.shadow_soft_size=6
for f,c,opacity,power in [(1,(.06,.48,1),.05,0),(9,(.03,.54,1),.32,0),
 (60,(.04,.59,1),.38,0),(83,(.06,.48,1),.43,0),(115,(.33,.27,1),.64,0),
 (118,(.52,.46,1),.64,0),(120,(9,5,1.3),.95,8200),(123,(7,2.4,.15),.88,4600),
 (130,(4,.84,.04),.7,2100),(153,(1.8,.29,.03),.62,360),(180,(.92,.17,.028),.53,30),
 (187,(.67,.24,.13),.44,0),(228,(.43,.25,.19),.29,0),(237,(.41,.25,.19),.14,0),
 (241,(.06,.48,1),.05,0)]:
    emit.inputs[0].default_value=(*c,1);key(emit.inputs[0],'default_value',f)
    mix.inputs[0].default_value=opacity;key(mix.inputs[0],'default_value',f)
    light.energy=power;key(light,'energy',f)
    gas.diffuse_color=(*(min(1,x) for x in c),opacity);key(gas,'diffuse_color',f)
for f in range(1,242):
    a=pi*(f-1)/60
    x=41*sin(a);z=41*cos(a)
    pin=z+sqrt(133**2-x*x)
    turn(crank,a,f);turn(O['Crank sprocket'],a,f)
    move(rod,x,z,f);turn(rod,-asin(x/133),f)
    piston.location.z=pin;key(piston,'location',f,2)
    charge.location.z=pin+31;key(charge,'location',f,2)
    charge.scale.z=max(.001,205-31-pin);key(charge,'scale',f,2)
    for shaft,pulley,pairs,peak in banks:
        delta=(a-peak)/2
        lift=profile(delta)[0]-13
        turn(shaft,pairs[0][0].parent.rotation_euler.y+pi+delta,f)
        turn(pulley,a/2,f)
        for valve,spring in pairs:
            valve.location.z=-lift;key(valve,'location',f,2)
            spring.scale.z=(22-lift)/22;key(spring,'scale',f,2)
    for roller in rollers:
        turn(roller,a*22.5/(23 if roller.location.x>0 else 20),f)
    animate_belt(f,a)
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for pt in curve.keyframe_points:pt.interpolation='LINEAR'
                    curve.update()
S.render.filepath='//cycle-frames/frame-'
S.camera.data.ortho_scale=550
S.render.use_persistent_data=True
S.render.resolution_percentage=100
S.frame_set(31)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active;sp.region_3d.view_distance=570
        sp.shading.cavity_type='BOTH'
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'TU5-four-stroke.blend'))
