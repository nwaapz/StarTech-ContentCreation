"""Blender background build on TU5-cutaway.blend. Keyframed 50 s edit at 30 fps."""
from pathlib import Path
import bpy, math, sys
from mathutils import Vector
root=Path(__file__).resolve().parent
exec((root/'cycle.py').read_text().split('for f in range(1,242):')[0])
S.name='TU5 | Timing belt failure'
S.frame_end=1500
S['Pose']='Two healthy cycles, then an illustrative belt break. Timing, recoil and bending are schematic.'
S['Cycle']='1–480 normal / 481–1050 loss of timing / 1051–1350 comparison / 1351–1500 inspection'
S.render.filepath='//failure-full/frame-'
S.render.use_persistent_data=True
S.render.resolution_percentage=100
S.camera.data.ortho_scale=550
for n,f in [('INTAKE II',241),('COMPRESSION II',301),('POWER II',361),('EXHAUST II',421),('BELT DETAIL',481),('SNAP',541),('CAMS STOP',560),('INERTIA',661),('RISING PISTON',781),('CONTACT',901),('DAMAGE',960),('REVIEW • IN TIME',1051),('REVIEW • LOST TIMING',1201),('BENT VALVE',1351)]:
    S.timeline_markers.new(n,frame=f)
def clamp(t):return max(0,min(1,t))
def ease(t):
    t=clamp(t)
    return t*t*(3-2*t)
def lerp(a,b,t):return a+(b-a)*t
def progress(f,start,end):return clamp((f-start)/(end-start))
def curves(action):
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                yield from bag.fcurves
for action in {data.animation_data.action for data in [gas,nt,light]}:
    for c in curves(action):
        values=[tuple(pt.co) for pt in c.keyframe_points]
        for f,v in values:c.keyframe_points.insert(f+240,v,options={'FAST'})
        c.update()
for f,op in [(481,.05),(507,.32),(559,.32),(716,.21),(781,.12),(882,.02),(961,0),(1500,0)]:
    mix.inputs[0].default_value=op;key(mix.inputs[0],'default_value',f)
# The break is halfway along the upper span. Peel each loose end off its own wheel.
break_s=dist[80]+(dist[81]-dist[80])/2
assert abs(path[80].y-343)<.1 and abs(path[81].y-343)<.1
timing=O['Belt • ply'].users_collection[0]
broken=bpy.data.collections.new('10   /   Ruptured timing belt')
S.collection.children.link(broken)
def show(o,spans):
    for f,state in spans:
        o.hide_render=not state;key(o,'hide_render',f)
        o.hide_viewport=not state;key(o,'hide_viewport',f)
intact=[(1,True),(541,False),(1051,True),(1201,False)]
ruptured=[(f,not v) for f,v in intact]
for name in ['Belt • ply','Synchronous belt • backing']:show(O[name],intact)
def on_path(s):
    s%=dist[-1]
    j=bisect_right(dist,s)-1
    d=tangent[j]
    return path[j]+(s-dist[j])*d,d
def split_coord(s):
    return (s-break_s+dist[-1]/2)%dist[-1]-dist[-1]/2
def loose(s,t):
    # Integrate the released section at constant arc length, bending away from the pulley.
    side=-1 if s<0 else 1
    t=clamp(t*(1 if side==1 else 1.11))
    release=146*min(1,t*1.38)
    if abs(s)>=release:return on_path(break_s+s)
    base,d=on_path(break_s+side*release)
    distance=release-abs(s)
    start=atan2(-side*d.y,-d.x)
    if start<0:start+=2*pi
    # In mirrored coordinates the free tangent starts left and swings down outside.
    swing=ease(t*2.9)
    tip=lerp(start,0,swing)+ease((t-.34)/.29)*(-1.45+.35*sin(t*pi*3)*(1-t)+.13*side)
    stiffness=lerp(49,31,ease(t))
    def direction(l):
        u=ease(l/stiffness)
        a=lerp(start,tip,u)+.28*sin(l*.062+side*3*t)*u*(1-t)
        return Vector((side*cos(a),sin(a)))
    steps=1+int(distance/2)
    for k in range(steps):base+=direction((k+.5)*distance/steps)*(distance/steps)
    return base,-side*direction(distance)
# Split the backing, inner ply and bright exposed cord ends with the same deformation.
total=dist[-1]
def ribbon(t):
    vs=[];faces=[];mats=[]
    samples=[i*total/640 for i in range(641)]
    cache=[]
    for u in samples:
        p,d=loose(u if u<total/2 else min(-.00001,u-total),t)
        cache.append((p,Vector((-d.y,d.x))))
    for idx,(inside,outside,front,rear) in enumerate([(0,3.6,52.3,77.7),(1.45,2.1,52.12,52.32)]):
        for j,(p,n) in enumerate(cache):
            start=len(vs)
            for w,y in [(inside,front),(outside,front),(outside,rear),(inside,rear)]:
                q=p+n*w
                vs.append((q.x,y,q.y))
            if j:
                for k in range(4):
                    b=start+k;c=start+(k+1)%4
                    faces.append((b-4,c-4,c,b));mats.append(idx)
            if j in [0,640]:
                faces.append(tuple(range(start,start+4)));mats.append(2)
    return vs,faces,mats
vs,faces,mats=ribbon(0)
mesh=bpy.data.meshes.new('Peeled backing')
mesh.from_pydata(vs,[],faces)
for m in ['06 • Toothed rubber','02 • Forged steel','07 • Bronze bushings']:mesh.materials.append(bpy.data.materials[m])
for face,i in zip(mesh.polygons,mats):face.material_index=i
strip=bpy.data.objects.new('Belt • released ends',mesh);broken.objects.link(strip)
show(strip,ruptured)
strip.shape_key_add(name='Basis')
for f in range(542,613,2):
    k=strip.shape_key_add(name='Release %03d'%f,from_mix=False)
    coords=ribbon((f-540)/72)[0]
    k.data.foreach_set('co',[value for p in coords for value in p])
    for frame,weight in [(f-2,0),(f,1),(f+2,0)]:
        if frame>612:continue
        k.value=weight;key(k,'value',frame)
def snapped_teeth(f,t):
    for i,o in enumerate(teeth):
        s=split_coord((i+(1440+96)/18)*pitch)
        p,d=loose(s,t)
        p+=Vector((d.y,-d.x))*.8
        a=-atan2(d.y,d.x)
        a+=round((previous[i]-a)/(2*pi))*2*pi
        previous[i]=a
        move(o,p.x,p.y,f);turn(o,a,f)
# Kink in the exposed part of each intake stem. Keep upper stem and retainer in their guides.
from mathutils import Matrix
valve_angle=-atan2(33,83)
pivot=14
def bent_point(z,b):
    # At full compression the lower stem bows and its head rotates toward the crown.
    ang=.313*b
    return Vector(((z-pivot)*sin(ang),0,pivot+(z-pivot)*cos(ang)+1.35*b))
def bottom(b):
    point=Matrix.Rotation(valve_angle,3,'Y')@(bent_point(0,b)+Vector((0,0,-8.5)))
    angle=valve_angle+.313*b
    return 215+point.z-14.5*abs(sin(angle))-1.35*cos(angle)
def bend_for(h):
    if h<=bottom(0):return 0.
    lo=0.;hi=1.
    for i in range(19):
        b=(hi+lo)/2
        if bottom(b)<h:lo=b
        else:hi=b
    return hi
def stem_mesh(n,mat):
    vs=[];faces=[]
    levels=[2,4,6,8,10,11,12,13,14,15,16,17,18,19,20,22,25,30,40,50,59,68.5]
    for j,z in enumerate(levels):
        for i in range(36):
            a=2*pi*i/36
            vs.append((2.95*cos(a),2.95*sin(a),z))
            if j:
                p=j*36+i;q=j*36+(i+1)%36
                faces.append((p-36,q-36,q,p))
    faces.extend([tuple(reversed(range(36))),tuple(range(len(vs)-36,len(vs)))])
    mesh=bpy.data.meshes.new(n)
    mesh.from_pydata(vs,[],faces);mesh.materials.append(mat)
    for p in list(mesh.polygons)[:-2]:p.use_smooth=True
    return mesh
def deform_stem(o):
    o.data=stem_mesh('Stem with bend zone',o.data.materials[0])
    o.location.z=0
    o.shape_key_add(name='Straight')
    k=o.shape_key_add(name='Impact bend')
    for v in k.data:
        x,y,z=v.co
        w=1-ease((z-10)/10)
        p=bent_point(z,1)+Vector((x*cos(.313),y,-x*sin(.313)))
        v.co=v.co.lerp(p,w)
    return k
heads=[];stems=[]
for valve,_ in banks[0][2]:
    for child in list(valve.children):
        if child.name.startswith('Valve stem'):stems.append(deform_stem(child))
        elif child.name.startswith(('Valve face','Seat bevel','Stem fillet')):
            heads.append((child,child.location.z))
def bend_at(f,b):
    for o,h in heads:
        p=bent_point(h,b)
        move(o,p.x,p.z,f);turn(o,.313*b,f)
    for k in stems:k.value=b;key(k,'value',f)
def crown_at(degree):
    a=radians(degree)
    return 31+41*cos(a)+sqrt(133**2-(41*sin(a))**2)
def contact_angle():
    lo=300.;hi=360.
    for _ in range(40):
        mid=(lo+hi)/2
        if crown_at(mid)>bottom(0):hi=mid
        else:lo=mid
    return lo
contact=contact_angle()
print('CONTACT',contact,bottom(0),bottom(1),bend_for(205),flush=True)
def pose(f,crank_deg,cam_deg):
    a=radians(crank_deg)
    x=41*sin(a);z=41*cos(a)
    h=crown_at(crank_deg)
    turn(crank,a,f);turn(O['Crank sprocket'],a,f)
    move(rod,x,z,f);turn(rod,-asin(x/133),f)
    piston.location.z=h-31;key(piston,'location',f,2)
    charge.location.z=h;key(charge,'location',f,2)
    charge.scale.z=max(.001,205-h);key(charge,'scale',f,2)
    for shaft,pulley,pairs,peak in banks:
        delta=(radians(cam_deg)-peak)/2
        lift=profile(delta)[0]-13
        turn(shaft,pairs[0][0].parent.rotation_euler.y+pi+delta,f)
        turn(pulley,radians(cam_deg)/2,f)
        for valve,spring in pairs:
            valve.location.z=-lift;key(valve,'location',f,2)
            spring.scale.z=(22-lift)/22;key(spring,'scale',f,2)
    for roller in rollers:turn(roller,radians(cam_deg)*22.5/(23 if roller.location.x>0 else 20),f)
    if f<=540 or 1051<=f<=1200:animate_belt(f,a)
    elif f<=612 or f in (1050,1201):snapped_teeth(f,clamp((f-540)/72))
    if f>=900 or f==1:bend_at(f,bend_for(h) if (901<=f<=1050 or f>=1201) else 0)
for f in range(1,481):pose(f,(f-1)*3,(f-1)*3)
for f in range(481,541):
    t=(f-481)/59
    d=1440+96*(1.55*t-.55*t*t)
    pose(f,d,d)
def failure_angle(f):
    for a0,b0,d0,d1 in [(540,612,96,158),(612,660,158,180),(660,780,180,270),(780,900,270,contact)]:
        if f<=b0:return lerp(d0,d1,progress(f,a0,b0))
    return lerp(contact,360,1-(1-progress(f,900,960))**2)
for f in range(541,961):
    c=96+14*(1-(1-progress(f,540,560))**2)
    pose(f,1440+failure_angle(f),1440+c)
for f in [1050]:pose(f,1800,1550)
for f in range(1051,1351):
    deg=lerp(285,360,ease((f-(1051 if f<=1200 else 1201))/123))
    pose(f,1440+deg,1440+deg if f<=1200 else 1550)
# Last shot shows two inspection samples outside the engine.
demo=bpy.data.collections.new('11   /   Valve inspection')
S.collection.children.link(demo)
target=Vector((900,0,30))
for idx in range(2):
    anchor=bpy.data.objects.new(['Healthy sample','Damaged sample'][idx],None)
    demo.objects.link(anchor)
    anchor.location=(900+(-18 if idx==0 else 18),0,0)
    anchor.empty_display_size=2
    for original in banks[0][2][0][0].children:
        if not original.name.startswith(('Valve face','Valve stem','Stem fillet','Seat bevel')):continue
        dup=original.copy();dup.data=original.data.copy()
        dup.animation_data_clear();dup.parent=anchor
        demo.objects.link(dup)
        if original.name.startswith('Valve stem'):
            dup.data.shape_keys.animation_data_clear()
            dup.data.shape_keys.key_blocks[1].value=idx*bend_for(205)
        else:
            h=next(z for ob,z in heads if ob==original)
            dup.location=bent_point(h,idx*bend_for(205))
            dup.rotation_euler.y=.313*idx*bend_for(205)
            if original.name.startswith('Valve face'):
                dup.data.materials[0]=bpy.data.materials['09 • Exhaust' if idx else '08 • Intake']
    for f,ang in [(1351,-.38),(1420,.05),(1500,.4)]:
        anchor.rotation_euler.z=ang;key(anchor,'rotation_euler',f,2)
for name in ['Key','Rim','Warm strip','Front']:
    src=O[name];dup=src.copy();dup.data=src.data.copy()
    demo.objects.link(dup)
    dup.location=target+.31*(src.location-Vector((0,0,145)))
    dup.data.energy*=.1;dup.data.size*=.31
    show(dup,[(1,False),(1351,True)])
for o in demo.objects:
    if o.type=='MESH':show(o,[(1,False),(1351,True)])
# Continuous master camera with hard cuts on adjacent frames.
cam=S.camera
def shot(f,target,scale,ray):
    cam.location=Vector(target)+Vector(ray)
    cam.rotation_euler=(-Vector(ray)).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    key(cam,'location',f);key(cam,'rotation_euler',f);key(cam.data,'ortho_scale',f)
base=(288,-1000,181)
shot(1,(0,20,135),550,base);shot(480,(0,20,135),550,base)
for f in [481,540,545,612,660]:
    t=ease((f-481)/59);u=ease((f-545)/67)
    shot(f,(0,44,260+24*t-61*u),415-36*t+237*u,(120-120*t,-1000,122-90*t+36*u))
shot(661,(0,20,135),550,base);shot(780,(0,20,135),550,base)
shot(781,(-6,-8,202),227,(42,-1000,48))
shot(900,(-10,-14,212),120,(42,-1000,48))
shot(901,(-16,-16,212),87,(-65,-1000,5))
shot(960,(-16,-16,212),87,(-65,-1000,5))
shot(1050,(-16,-16,212),87,(-65,-1000,5))
for f in (1051,1200,1201,1350):
    shot(f,(-8,-16,208),148,(55,-1000,46))
shot(1351,(900,0,31),145,(0,-1000,125))
shot(1500,(900,0,31),145,(0,-1000,125))
for action in bpy.data.actions:
    for c in curves(action):
        if c.data_path.startswith('hide_'):continue
        for pt in c.keyframe_points:pt.interpolation='LINEAR'
        c.update()
S.frame_set(1)
bpy.context.view_layer.update()
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active;sp.clip_end=5000
        sp.region_3d.view_distance=570
        sp.region_3d.view_perspective='CAMERA'
        sp.region_3d.view_camera_zoom=2
        sp.camera=cam
cam.data.passepartout_alpha=1
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'TU5-timing-failure.blend'))
