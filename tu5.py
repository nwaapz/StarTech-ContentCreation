"""IKCO TU5 JP4 single-cylinder teaching section. Run with Blender in background.
All construction dimensions in millimetres. Bore and stroke nominal, other geometry illustrative.
"""
import bpy, math, sys
from math import sin,cos,pi,sqrt,atan2,asin
from mathutils import Vector
from pathlib import Path
out=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.name='TU5 | Intake cutaway'
S.unit_settings.system='METRIC'
S.unit_settings.scale_length=.001
S.unit_settings.length_unit='MILLIMETERS'
S['Reference']='TU5JP4 / L4  •  Illustrative section, nominal bore and stroke only'
S['Bore (mm)']=78.5
S['Stroke (mm)']=82.
S['Pose']='Intake, 78 degrees after top dead centre. Timing drive shown behind the section.'
def collection(name):
    global C
    C=bpy.data.collections.new(name)
    S.collection.children.link(C)
def obj(name,data=None,loc=(0,0,0),parent=None):
    o=bpy.data.objects.new(name,data)
    C.objects.link(o)
    o.parent=parent
    o.location=loc
    if data is None:
        o.empty_display_type='PLAIN_AXES'
        o.empty_display_size=3
    return o
def mat(name,h,metal=.6,rough=.32):
    m=bpy.data.materials.new(name)
    col=tuple((int(h[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
    m.diffuse_color=col
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=col
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    return m
alloy=mat('01 • Honed aluminium','d1dae0',.79,.24)
steel=mat('02 • Forged steel','8597a8',.8,.29)
cast=mat('03 • Graphite casting','415265',.62,.39)
edge=mat('04 • Machined faces','a8b7c4',.66,.35)
dark=mat('05 • Gunmetal','223044',.65,.32)
belt=mat('06 • Toothed rubber','171c25',.04,.68)
gold=mat('07 • Bronze bushings','e7ab59',.72,.27)
blue=mat('08 • Intake','16b9f1',.46,.24)
red=mat('09 • Exhaust','ff6732',.46,.26)
black=mat('10 • Recesses','0c111a',.12,.56)
china=mat('11 • Ceramic','f4f2dc',.05,.23)
Y=(pi/2,0,0)
def mesh(n,v,f,m,p,par=None,b=0,smooth=()):
    d=bpy.data.meshes.new(n)
    d.from_pydata(v,[],f)
    d.update()
    o=obj(n,d,p,par)
    d.materials.append(m)
    for i in smooth: d.polygons[i].use_smooth=True
    if b:
        mod=o.modifiers.new('Edge radius','BEVEL')
        mod.width=b
        mod.segments=3
        mod.harden_normals=True
        mod.limit_method='ANGLE'
        o.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return o
def tube(n,p,r,h,m,par=None,inner=0,rot=None,b=.35,k=64,arc=2*pi):
    closed=arc==2*pi
    N=k if closed else k+1
    v=[]; f=[]; sm=[]
    profile=[(r,-h/2),(r,h/2)]
    if inner: profile +=[(inner,h/2),(inner,-h/2)]
    for R,z in profile:
        v.extend((R*cos(i*arc/k),R*sin(i*arc/k),z) for i in range(N))
    for j in range(len(profile) if inner else 1):
        a=j*N; c=(j+1)%len(profile)*N
        for i in range(k):
            l=(i+1)%N
            if j%2==0 and k>12: sm.append(len(f))
            f.append((a+i,a+l,c+l,c+i))
    if not inner: f.extend([tuple(reversed(range(N))),tuple(range(N,2*N))])
    if not closed: f.extend([(0,N,2*N,3*N),(N-1,4*N-1,3*N-1,2*N-1)])
    o=mesh(n,v,f,m,p,par,b,sm)
    if rot: o.rotation_euler=rot
    return o
def axle(n,p,r,h,m,par=None,inner=0,b=.35,k=64):
    return tube(n,p,r,h,m,par,inner,Y,b,k)
def plate(n,pts,y,depth,m,par=None,b=.6):
    pts=list(pts)
    if sum(x*z1-z*x1 for (x,z),(x1,z1) in zip(pts,pts[1:]+pts[:1]))<0: pts.reverse()
    k=len(pts)
    v=[(x,dy,z) for dy in (-depth/2,depth/2) for x,z in pts]
    f=[tuple(range(k)),tuple(reversed(range(k,2*k)))]
    f.extend((i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k))
    return mesh(n,v,f,m,(0,y,0),par,b)
def box(n,p,w,d,h,m,par=None,b=.45,angle=0):
    o=plate(n,[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],0,d,m,par,b)
    o.location=p; o.rotation_euler.y=angle
    return o
def wire(n,pts,r,m,par=None):
    cr=bpy.data.curves.new(n,'CURVE')
    cr.dimensions='3D'; cr.bevel_depth=r;cr.bevel_resolution=4
    sp=cr.splines.new('POLY');sp.points.add(len(pts)-1)
    for pt,xyz in zip(sp.points,pts): pt.co=(*xyz,1)
    o=obj(n,cr,parent=par); cr.materials.append(m)
    return o
def bolt(p,r,par=None):
    x,y,z=p
    axle('Washer',p,r*1.25,1.3,dark,par,b=.22)
    axle('Hex head',(x,y-1.6,z),r,2.4,alloy,par,b=.22,k=6)
    axle('Hex socket',(x,y-2.85,z),r*.48,.18,black,par,b=.04,k=6)
collection('01   /   Sectioned block')
tube('Cylinder liner • 78.50 bore',(0,0,140),43,130,steel,inner=39.25,arc=pi)
tube('Barrel • rear half',(0,0,140),50,128,cast,inner=43,arc=pi)
for side in [-1,1]:
    def slab(n,pts,y,depth,m,b=.6):
        return plate(n,[(side*x,z) for x,z in pts],y,depth,m,b=b)
    slab('Block • section wall',[(43,76),(51,76),(62,59),(66,63),(57,93),(57,192),(63,196),(63,205),(43,205)],16,42,cast)
    slab('Water jacket',[(46,95),(53,91),(53,190),(46,195)],-5.2,.7,dark,.24)
    slab('Jacket • cut edge',[(47,99),(49,98),(49,189),(47,191)],-5.7,.4,steel,.14)
    for z in [87,127,165,196]:
        box('Casting rib',(side*58,17,z),5,43,4,cast)
    for z in [80,200]:bolt((side*53,-6,z),3)
    box('Head gasket',(side*51,15,206),24,43,2,black)
    slab('Crankcase • skirt',[(51,76),(62,76),(77,26),(77,-55),(82,-58),(82,-66),(63,-66),(63,20)],21,34,cast, b=1.6)
    for z in [-60,12,56]: bolt((side*(71 if z<20 else 62),3,z),3.7)
    slab('Lower bridge',[(63,-55),(76,-55),(76,-67),(47,-81),(0,-81),(0,-70),(44,-70)],20,31,cast)
collection('02   /   Crankshaft')
a=math.radians(78)
R=41; L=133
x=R*sin(a); z=R*cos(a)
pin=z+sqrt(L*L-x*x)
crank=obj('Crank • 41 mm throw')
crank.rotation_euler.y=a
axle('Main journal',(0,45,0),15,52,steel,crank)
for y in [16]:
    plate('Crank web',[(-16,0),(-13,43),(-9,51),(9,51),(13,43),(16,0),(26,-31),(20,-44),(0,-49),(-20,-44),(-26,-31)],y,10,steel,crank,2.2)
    axle('Counterweight milling',(0,y-5,-31),8,1,dark,crank,b=.3)
axle('Crankpin • section',(0,3,R),11,28,steel,crank)
axle('Crankpin • oilway',(0,-11.2,R),3.7,.6,dark,crank)
axle('Crank axis • section',(0,3,0),15,25,steel,crank)
axle('Oil seal',(0,-10,0),12,2,dark,crank)
bolt((0,-11,0),8,crank)
axle('Web relief',(0,10.5,-31),6.2,1.3,black,crank)
axle('Balance bore',(0,9.7,-31),7.8,1.3,edge,crank,6.2,b=.2)
collection('03   /   Piston and conrod')
rod=obj('Connecting rod • big end',loc=(x,0,z))
rod.rotation_euler.y=-asin(x/L)
plate('Drop forging',[(-12,10),(-8,37),(-6,L-10),(6,L-10),(8,37),(12,10)],0,13,alloy,rod,1.2)
plate('Recessed web',[(-8,19),(-4,42),(-3,L-13),(3,L-13),(4,42),(8,19)],-6.55,.55,steel,rod,.23)
axle('Big end',(0,0,0),17,20,alloy,rod,11.1)
axle('Bearing shell',(0,-10.25,0),12.8,1.1,gold,rod,11,b=.16)
axle('Machined rim',(0,-10.2,0),16.7,.9,steel,rod,15,b=.12)
axle('Small end',(0,0,L),12,18,gold,rod,8)
for i in [-1,1]:
    box('Rod cap lug',(i*15,0,-2),7,17,8,steel,rod)
    tube('Rod cap screw',(i*15,0,-8),3.6,4,dark,rod,k=6)
piston=obj('Piston • wrist axis',loc=(0,0,pin))
skirt=tube('Piston skirt',(0,0,-2),38.85,34,alloy,piston,inner=34,b=1.2)
tube('Crown',(0,0,23),39.05,16,alloy,piston,b=.55)
for i,dz in enumerate([16,21.5,26.5]):
    tube('Oil control' if i==0 else 'Compression ring',(0,0,dz),39.19,3 if i==0 else 1.8,dark,piston,38.85,b=.12)
    if i==0:tube('Expander',(0,0,dz),39.21,.65,gold,piston,39,b=.06)
tool=axle('Wrist pin bore • cutter',(0,0,0),11.65,95,steel,piston,b=0)
tool.hide_render=True
tool.display_type='WIRE'
tool.hide_set(True)
cut=skirt.modifiers.new('Pin bore','BOOLEAN')
cut.operation='DIFFERENCE';cut.object=tool
axle('Pin surround',(0,-34,0),11.65,4.4,steel,piston,8.65,b=.35)
axle('Wrist pin',(0,0,0),8.6,73,alloy,piston,5.8,b=.45)
axle('Circlip',(0,-36.7,0),10.45,.75,dark,piston,8.5,b=.18)
for i in range(-5,6):
    a1=i*.173
    axle('Oil drain',(38.98*sin(a1),-38.98*cos(a1),16),.65,1.1,black,piston,b=.08,k=12).rotation_euler.z=a1
axle('Hollow pin • shadow',(0,-32,0),5.8,.6,black,piston)
collection('04   /   Head and ports')
for sign,accent in [(-1,blue),(1,red)]:
    def section(n,pts,mid,depth,m,b=.55):
        return plate(n,[(sign*x,z) for x,z in pts],mid,depth,m,b=b)
    section('Cylinder head • lower seat',[(36,207),(65,207),(65,224),(51,224),(33,211)],15,40,edge)
    section('Port roof',[(6,220),(10,240),(22,247),(65,247),(65,241),(43,241),(28,236),(16,217)],17,38,cast)
    section('Port interior',[(16,217),(28,236),(43,245),(65,245),(65,224),(51,224),(33,211)],35,4,accent)
    section('Port floor highlight',[(32,211),(51,224),(66,224),(66,226),(50,226),(31,213)],-5,2,accent)
    section('Port lip',[(65,219),(71,219),(71,250),(65,250)],16,42,cast)
    box('Flange trim',(sign*69,-5.5,234.5),4,2,24,accent)
    for dz in [213,244]:bolt((sign*57,-6,dz),2.3)
    box('Cam bearing tower',(sign*51,33,271),24,10,49,cast,b=2)
    axle('Cam carrier',(sign*51,33,298),20,10,edge,b=1.2)
    section('Central plug well',[(5,220),(5,258),(21,258),(17,234),(12,218)],16,39,edge)
tube('Spark plug • thread',(0,0,228),5.1,20,steel)
for i in range(7):tube('Thread',(0,0,220+1.6*i),5.6,.7,dark,b=.1)
tube('Insulator',(0,0,254),5.7,34,china)
tube('Plug hex',(0,0,241),8,11,alloy,k=6)
for i in range(5):tube('Ceramic ribs',(0,0,254+i*3),6.4,1.9,china,b=.55)
tube('Terminal',(0,0,274),3.5,7,gold)
tube('Electrode',(0,0,216),1.2,5,alloy)
wire('Ground strap',[(4,0,219),(4,0,212),(0,0,212)],.95,steel)
for sign,accent,title in [(-1,blue,'Intake'),(1,red,'Exhaust')]:
    collection(('05' if sign<0 else '06')+'   /   '+title+' cam and valves')
    angle=atan2(33,83)
    dist=math.hypot(33,83)
    lift=8.5 if sign<0 else 0
    cam=obj(title+' • camshaft',loc=(51*sign,0,298))
    cam.rotation_euler.y=sign*angle+(pi if sign<0 else -.5*pi)
    axle('Cam • core',(0,15,0),9,91,steel,cam)
    axle('Bearing journal',(0,0,0),12,9,alloy,cam)
    axle('Front bearing',(0,-29,0),12,6,alloy,cam)
    axle('Cam ID',(0,-32.4,0),9,1,accent,cam)
    bolt((0,-33,0),5,cam)
    for i,y in enumerate([-16,16]):
        axis=obj(title+' • seat '+str(i+1),loc=(sign*18,y,215))
        axis.rotation_euler.y=sign*angle
        moving=obj(title+' • valve '+str(i+1),loc=(0,0,-lift),parent=axis)
        radius=14.5 if sign<0 else 12.8
        tube('Valve face',(0,0,0),radius,2.7,accent,moving,b=.75)
        tube('Seat bevel',(0,0,1.6),radius*.86,1.6,steel,moving,b=.6)
        tube('Stem fillet',(0,0,3.2),5.5,2.8,alloy,moving,b=1.1)
        tube('Valve stem',(0,0,35),2.95,67,alloy,moving)
        tube('Valve guide',(0,0,32),5.3,18,gold,axis)
        tube('Spring seat',(0,0,40),11.7,2.4,steel,axis)
        tube('Retainer',(0,0,66),11.8,3,accent,moving)
        tube('Hydraulic bucket',(0,0,(dist-13+67)/2),13.3,dist-13-67,alloy,moving,b=.8)
        wire('Return spring',[(9.3*cos(t*2*pi*6.5),9.3*sin(t*2*pi*6.5),41.8+t*(22-lift)) for t in (j/220 for j in range(221))],1.45,steel,axis)
        pts=[]
        for j in range(96):
            t=2*pi*j/96
            r=13+8.5*max(0,cos(t))**3
            pts.append((r*sin(t),r*cos(t)))
        plate('Cam lobe '+str(i+1),pts,y,13,steel,cam,b=.7)
        plate('Lobe • inset',[(.84*u,.84*v) for u,v in pts],y-6.55,.65,accent,cam,b=.26)
collection('07   /   Timing drive')
# Clockwise external tangents and contact arcs in the XZ plane.
wheels=[(-51,298,45),(51,298,45),(75,117,23),(0,0,22.5),(-74,149,20)]
track=65
def pulley(cx,cz,r,role,color):
    hub=obj(role,loc=(cx,track,cz))
    axle('Tooth bed',(0,0,0),r-1.6,21,steel,hub,r-6,b=.55,k=96)
    axle('Front lip',(0,-10.7,0),r-2,1.6,alloy,hub,r-5.8,b=.24,k=96)
    axle('Datum band',(0,-11.6,0),r-3.1,.55,color,hub,r-4.3,b=.12,k=96)
    axle('Boss',(0,0,0),r*.32,21,steel,hub)
    for i in range(6):
        t=i*pi/3+.18
        box('Spoke',(sin(t)*r*.56,0,cos(t)*r*.56),.195*r,12,r*.68,steel,hub,1.1,t)
    axle('Front hub',(0,-11,0),r*.25,3,alloy,hub)
    bolt((0,-13,0),.14*r,hub)
    box('Timing mark',(0,-12.1,r-4),3.3,1,7,china,hub)
    return hub
for i,(cx,cz,r) in enumerate(wheels):
    if i in [0,1,3]:
        pulley(cx,cz,r,['Intake • cam pulley','Exhaust • cam pulley','','Crank sprocket'][i],[blue,red,None,gold][i])
    else:
        side=1 if cx>0 else -1
        plate('Roller bracket',[(side*51,cz-25),(cx+side*7,cz-9),(cx+side*7,cz+9),(side*51,cz+25)],33,15,cast,b=2)
        axle('Idler post',(cx,42,cz),11,34,steel)
        bolt((cx,24,cz),6)
        axle('Guide roller',(cx,track,cz),r-1.5,22,dark,inner=r-5)
        axle('Bearing',(cx,track,cz),r-5,20,steel)
        axle('Seal',(cx,53,cz),r-8,4,black)
        bolt((cx,50,cz),6)
normals=[]
for (u,v,r),(j,k,q) in zip(wheels,wheels[1:]+wheels[:1]):
    normals.append(atan2(k-v,j-u)+math.acos((r-q)/math.hypot(j-u,k-v)))
path=[]
for i,(u,v,r) in enumerate(wheels):
    start=normals[i-1]; sweep=(start-normals[i])%(2*pi)
    for j in range(81):
        t=start-sweep*j/80
        path.append(Vector((u+r*cos(t),v+r*sin(t))))
def band(name,offset,width,y,dep,m):
    v=[];f=[]
    for i,p in enumerate(path):
        d=((path[(i+1)%len(path)]-p).normalized()+(p-path[i-1]).normalized()).normalized()
        for w,h in [(offset,-dep/2),(offset+width,-dep/2),(offset+width,dep/2),(offset,dep/2)]:
            v.append((p.x-d.y*w,y+h,p.y+d.x*w))
    for i in range(len(path)):
        for j in range(4):
            q=4*i+j;l=4*i+(j+1)%4
            f.append((q,l,(l+4)%len(v),(q+4)%len(v)))
    mesh(name,v,f,m,(0,0,0),b=.12)
band('Synchronous belt • backing',0,3.6,track,25.4,belt)
band('Belt • ply',1.45,.65,track-12.72,.22,steel)
segments=list(zip(path,path[1:]+path[:1]))
length=sum((q-p).length for p,q in segments)
pitch=length/round(length/(pi*45/20))
at=0
for p,q in segments:
    d=q-p
    while at<d.length:
        loc=p+d.normalized()*at
        normal=Vector((-d.y,d.x)).normalized()
        loc-=normal*.8
        box('Drive tooth',(loc.x,track,loc.y),pitch*.49,24.8,1.9,belt,b=.28,angle=-atan2(d.y,d.x))
        at+=pitch
    at-=d.length
collection('08   /   Studio')
def point(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
cam=obj('Section • portrait',bpy.data.cameras.new('Portrait'),(288,-1000,316))
point(cam,(0,20,135))
cam.data.type='ORTHO';cam.data.ortho_scale=486;cam.data.clip_end=4000
S.camera=cam
def light(name,loc,watts,size,rgb):
    d=bpy.data.lights.new(name,'AREA');d.energy=watts*10000;d.shape='DISK';d.size=size;d.color=rgb
    o=obj(name,d,loc);point(o,(0,0,145))
light('Key',(-240,-320,510),620,320,(.83,.92,1))
light('Warm strip',(295,-150,230),340,215,(1,.85,.67))
light('Rim',(-125,170,380),790,210,(.55,.76,1))
light('Front',(-50,-260,5),170,240,(.79,.9,1))
world=bpy.data.worlds.new('Midnight')
world.use_nodes=True;S.world=world
nt=world.node_tree
bg=nt.nodes.get('Background')
bg.inputs[0].default_value=(.24,.32,.44,1)
bg.inputs[1].default_value=.52
mix=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(nt.nodes.new('ShaderNodeLightPath').outputs[0],mix.inputs[0])
nt.links.new(bg.outputs[0],mix.inputs[1])
back=nt.nodes.new('ShaderNodeBackground')
back.inputs[0].default_value=(.009,.017,.032,1)
nt.links.new(back.outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],nt.nodes.get('World Output').inputs[0])
S.render.engine='CYCLES'
S.cycles.samples=24;S.cycles.use_denoising=True;S.cycles.max_bounces=5
S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=100
S.render.fps=30
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure=-1.05
S.render.image_settings.file_format='PNG'
S.render.filepath='//TU5-preview.png'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active
        sp.clip_end=5000;sp.overlay.show_overlays=False
        sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
        sp.region_3d.view_distance=490
        sp.region_3d.view_location=(0,15,135)
        sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
        sp.region_3d.view_perspective='ORTHO'
bpy.context.view_layer.update()
if '--draft' in sys.argv:
    S.render.resolution_percentage=40;S.cycles.samples=4
    S.render.filepath=str(out/'draft.png')
detail=obj('Head • three quarter',bpy.data.cameras.new('Valve train'),(-740,-920,480))
point(detail,(0,0,254))
detail.data.type='ORTHO'; detail.data.ortho_scale=231;detail.data.clip_end=4000
if '--draft' not in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'TU5-cutaway.blend'))
bpy.ops.render.render(write_still=True)
S.camera=detail
S.render.resolution_x=1440;S.render.resolution_y=1152
S.render.filepath=str(out/('detail-draft.png' if '--draft' in sys.argv else 'TU5-valves.png'))
bpy.ops.render.render(write_still=True)
