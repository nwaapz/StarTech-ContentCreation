"""Encode the Blender preview frames with an optional teaching overlay. Requires Pillow and imageio-ffmpeg."""
from pathlib import Path
import math,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg as ff
base=Path(__file__).resolve().parent
from farsi import FARSI, font, draw_text
label=font(14,2)
headline=font(36)
caption=font(21,2)
small=font(15,0)
ink='#f2f6fa'
muted='#a3b6c8'
colors=['#48cfff','#ad9cff','#ffb43f','#ff7948']
names=['Intake','Compression','Power','Exhaust']
lines=['The piston draws in air and fuel.','The piston compresses the mixture.','Expanding gases push the piston down.','The piston pushes exhaust gases out.']
def lift(a,peak):
    gap=17.5*math.cos(math.radians((a-peak)/2))-9
    return (max(0,gap-2.1)+2.1*min(1,max(0,(gap+2.1)/4.2))**2)/8.5
def preview(f,frame=None,tag='FOUR-STROKE CYCLE'):
    if frame is None:
        frame=Image.open(base/'cycle-frames'/('frame-%04d.png'%f)).convert('RGB')
    if '--clean' in sys.argv:return frame
    overlay=Image.new('RGBA',(1080,1920))
    draw=ImageDraw.Draw(overlay)
    def text(x,y,t,ft,color,anchor='lm'):
        limit=470 if y in (56,883) else 235
        draw_text(draw,(2*x,2*y),t,font=ft,fill=color,anchor=anchor,max_width=limit*2)
    def bar(x,y,width,color,h=3):
        if width>=.5:
            draw.rectangle((2*x,2*y,2*(x+width)-1,2*(y+h)-1),fill=color)
    i=(f-1)//60
    deg=(f-1)*3
    accent=colors[i]
    text(32,23,'TU5    /    1.6  16V',label,muted)
    text(508,23,tag,label,muted,'rm')
    text(508 if FARSI else 31,56,names[i],headline,ink,'rm' if FARSI else 'lm')
    text(32 if FARSI else 508,59,'0%d   /   04'%(i+1),small,accent,'lm' if FARSI else 'rm')
    for j in range(4):
        x=32+121*j
        bar(x,83,113,'#273543')
        bar(x,83,113*min(1,max(0,(f-60*j)/60)),colors[j])
    text(270,883,'The spark ignites the mixture.' if 117<=f<=128 else lines[i],caption,ink,'mm')
    for j,(cx,name,peak,color) in enumerate([(32,'INTAKE',110,colors[0]),(286,'EXHAUST',610,colors[3])]):
        amount=lift(deg,peak)
        text(cx,919,name,label,color)
        text(cx+222,919,'OPEN' if amount>.001 else 'CLOSED',label,ink if amount>.001 else muted,'rm')
        bar(cx,935,222,'#273543',4)
        bar(cx,935,222*amount,color,4)
    if frame.size!=overlay.size:
        overlay=overlay.resize(frame.size,Image.Resampling.LANCZOS)
    frame.paste(overlay,mask=overlay.getchannel('A'))
    return frame
if '--sheet' in sys.argv:
    sheet=Image.new('RGB',(4*540+3*4,960),'#243442')
    for j in range(4):
        sheet.paste(preview(31+60*j),(544*j,0))
    sheet.resize((1448,640),Image.Resampling.LANCZOS).save(base/('TU5-cycle-overview-fa.png' if FARSI else 'TU5-cycle-overview.png'))
elif '--still' in sys.argv:
    preview(31).save(base/'cycle-frames'/'layout.png')
else:
    target=base/('TU5-cycle-clean.mp4' if '--clean' in sys.argv else 'TU5-cycle-preview.mp4')
    cmd=[ff.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','540x960','-r','30','-i','-','-an','-vcodec','libx264','-threads','4','-preset','fast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(target)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as process:
        for i in range(1,241):process.stdin.write(preview(i).tobytes())
    if process.returncode:raise RuntimeError('Encoding failed')
    print(target.name,ff.count_frames_and_secs(str(target)))
