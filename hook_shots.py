"""Render hook plates with Blender -b TU5-timing-failure.blend -P hook_shots.py."""
from pathlib import Path
import bpy
import os
from mathutils import Vector
import sys

folder = Path(__file__).resolve().parent / 'checks' / 'hook'
folder.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
cam = scene.camera
cam.animation_data_clear()
cam.data.animation_data_clear()
scene.render.resolution_percentage = 100
scene.render.use_persistent_data = True
scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.compression = 12
scene.cycles.samples = 2
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = True
prefs = bpy.context.preferences.addons['cycles'].preferences
if os.getenv('HOOK_METAL') and 'METAL' in {d.type for d in prefs.get_devices_for_type('METAL')}:
    prefs.compute_device_type = 'METAL'
    for d in prefs.devices:
        d.use = d.type == 'METAL'
    scene.cycles.device = 'GPU'

def shot(frame, center, scale, ray):
    scene.frame_set(frame)
    cam.location = Vector(center) + Vector(ray)
    cam.rotation_euler = (-Vector(ray)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = scale

def render(i):
    path = folder / f'{i:03}.png'
    if path.exists():
        return
    scene.render.resolution_x, scene.render.resolution_y = (1080,1920) if i==89 else (720,1280)
    scene.cycles.samples = 5 if i==89 else 2
    if i < 30:
        f = 510 + i*5 if i <= 6 else 540 + (i-6)
        t = max(0, (i-9)/20)
        u = t*t*(3-2*t)
        shot(f, (0,65,327+10*u), 182-1.5*min(i,9)+139*u, (85-70*u,-1000,185-105*u))
    elif i < 90:
        t = (i-30)/59
        u = t*t*(3-2*t)
        f = round(781+106*(1.35*t-.35*t*t))
        shot(f, (-5-11*u,-14,198+14*u), 216-112*u, (42-85*u,-1000,48-37*u))
    else:
        # Return to the opening composition of the healthy cycle on the cut.
        t = (i-139)/10
        u = t*t*(3-2*t)
        shot(887 if i<144 else 1, (-16+16*u,-14+34*u,212-77*u),
             104+446*u, (-43+331*u,-1000,11+170*u))
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)

indices = list(map(int, sys.argv[sys.argv.index('--')+1:])) if '--' in sys.argv else [*range(90), *range(140,150)]
for index in indices:
    render(index)
