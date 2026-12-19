"""Build the two 50-second previews from the Blender PNG sequences.
Use uv run --with opencv-python-headless --with pillow --with imageio-ffmpeg python reel.py.
"""
from pathlib import Path
import math,sys,subprocess
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg as ff
base=Path(__file__).resolve().parent
exec((base/'preview.py').read_text().split("if '--sheet'")[0])
cv.setNumThreads(3)
# Each range starts at a camera cut. Hold the final contact and the comparison endpoints.
ranges=[(481,540,2),(541,581,1),(582,612,2),(613,660,5),(661,780,3),(781,900,3),
        (901,960,3),(1051,1174,4),(1201,1324,4),(1351,1500,6)]
def files_for(a,b,step):
    return [*range(a,b,step),b]
def read(n):
    directory='cycle-frames' if n<=480 else 'failure-frames'
    n=(n-1)%240+1 if n<=480 else n
    file=base/directory/('frame-%04d.png'%n)
    if '--follow' in sys.argv and not file.exists():
        import time
        deadline=time.monotonic()+120
        while not file.exists() and time.monotonic()<deadline:time.sleep(.4)
        time.sleep(.35)
    return cv.cvtColor(cv.imread(str(file)),cv.COLOR_BGR2RGB)
# Interpolate only inside slow camera shots. The belt snap is rendered frame by frame.
yy,xx=np.indices((960,540),dtype=np.float32)
grid=np.dstack((xx,yy))
dis=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST)
def intervals(left,right,steps):
    if steps<2:return
    g1,g2=[cv.cvtColor(p,cv.COLOR_RGB2GRAY) for p in (left,right)]
    flow=dis.calc(g1,g2,None)
    back=dis.calc(g2,g1,None)
    for k in range(1,steps):
        t=k/steps
        p=cv.remap(left,grid-flow*t,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        q=cv.remap(right,grid-back*(1-t),None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        yield cv.addWeighted(p,1-t,q,t,0)
def frames():
    for n in range(1,481):yield n,read(n)
    for idx,(a,b,step) in enumerate(ranges):
        ns=files_for(a,b,step)
        left=read(a)
        yield a,left
        for l,r in zip(ns,ns[1:]):
            right=read(r)
            for k,frame in enumerate(intervals(left,right,r-l),1):yield l+k,frame
            yield r,right
            left=right
        if idx+1<len(ranges):
            for f in range(b+1,ranges[idx+1][0]):yield f,left
def full_size(frame):
    return Image.fromarray(cv.resize(frame,(1080,1920),interpolation=cv.INTER_LANCZOS4))

def classic(n,frame=None):
    if FARSI:
        img=full_size(read(n) if frame is None else frame)
        return np.asarray(preview(1+(n-1)%240,img,'HEALTHY CYCLE   %d / 2'%(1+(n-1)//240)))
    # Reuse the identical healthy loop and caption style.
    img=preview(1+(n-1)%240)
    draw=ImageDraw.Draw(img)
    draw.rectangle((255,6,539,36),fill=img.getpixel((254,6)))
    draw_text(draw,(508,23),'HEALTHY CYCLE   %d / 2'%(1+(n-1)//240),font=font(7,2),fill=muted,anchor='rm',max_width=245)
    return np.asarray(img)
alert='#ff7252'
sky='#55cfff'
green='#5cdfbe'
white='#f6f9ff'
stat=font(15,0)
sentence=font(22,2)
title=font(34)
# start, headline, shot label, narration, emphasis
cards=[
 (481,'Timing belt','SLOW MOTION','The crank drives both camshafts.\nWatch the belt between them.',sky),
 (541,'The belt snaps','SLOW MOTION','The cams lose their drive.\nThe intake valves stay open.',alert),
 (661,'Still turning','SLOW MOTION','Momentum keeps the crank turning.\nThe piston starts to rise.',alert),
 (781,'Out of time','SLOW MOTION','The piston is coming up.\nThe intake valve is still in its path.',alert),
 (901,'Contact','SLOW MOTION','The piston catches the valve edge\nand bends the stem.',alert),
 (1051,'Healthy timing','REPLAY   1 / 2','The intake valve has closed.\nThe piston clears it.',green),
 (1201,'Broken belt','REPLAY   2 / 2','At the same crank angle,\nthe open valve gets hit.',alert),
 (1351,'Valve damage','INSPECTION','A bent valve may no longer seal.\nThe cylinder can lose compression.',alert)]
def graphic(n,frame):
    ix=max(j for j,card in enumerate(cards) if card[0]<=n)
    a,heading,tag,body,tint=cards[ix]
    b=cards[ix+1][0] if ix+1<len(cards) else 1501
    ov=Image.new('RGBA',(1080,1920))
    draw=ImageDraw.Draw(ov)
    def text(x,y,t,ft,color,anchor='lm'):
        limit=476 if y>=880 or y==56 else (235 if y==23 else 200)
        draw_text(draw,(2*x,2*y),t,font=ft,fill=color,anchor=anchor,max_width=limit*2)
    def line(x,y,r,z,c,w=2):
        draw.line((2*x,2*y,2*r,2*z),fill=c,width=2*w)
    def ring(x,y,r,c,width=2):
        draw.ellipse(((x-r)*2,(y-r)*2,(x+r)*2,(y+r)*2),outline=c,width=width*2)
    for y in range(144):
        alpha=round(246*min(1,(144-y)/72)**1.4)
        line(0,y,540,y,(4,9,16,alpha),1)
        line(0,959-y,540,959-y,(4,9,16,alpha),1)
    text(32,23,'TU5    /    1.6  16V',label,muted)
    text(508,23,tag,label,muted,'rm')
    text(508 if FARSI else 30,56,heading,title,white,'rm' if FARSI else 'lm')
    line(32,84,508,84,'#304050',3)
    line(32,84,32+476*(n-a+1)/(b-a),84,tint,3)
    for j,row in enumerate(body.splitlines()):text(270,887+j*30,row,sentence,white,'mm')
    if 481<=n<=540:
        t=(n-481)/59
        y=281+(327-281)*t
        x=275-5*t
        line(x,y-66,x,y-14,sky,2)
        line(x-6,y-22,x,y-14,sky,2);line(x+6,y-22,x,y-14,sky,2)
        text(x,y-82,'TIMING BELT',stat,sky,'mm')
    if 541<=n<=554:
        r=9+(n-541)*3.1
        ring(270,331,r,(255,115,74,int(230*(555-n)/14)))
    if 902<=n<=911:
        r=10+(n-902)*4
        ring(102,597-(n-901)*.95,r,(255,138,68,int(245*(912-n)/10)))
    if 961<=n<=1050:
        ring(201,364,55,alert)
        line(245,328,354,212,alert)
        line(354,212,477,212,alert)
        draw.rounded_rectangle((684,348,968,422),radius=10,fill=(4,9,16,215))
        text(478,194,'BENT STEM',stat,white,'rm')
    if n>=1351:
        for x,t,c in [(150,'STRAIGHT',sky),(390,'BENT',alert)]:
            line(x-42,750,x+42,750,c,3)
            text(x,778,t,stat,c,'mm')
    frame=full_size(frame) if FARSI else Image.fromarray(frame)
    if frame.size!=ov.size:
        ov=ov.resize(frame.size,Image.Resampling.LANCZOS)
    frame.paste(ov,mask=ov.getchannel('A'))
    return np.asarray(frame)
def encoder(path,audio=False):
    size='1080x1920' if FARSI else '540x960'
    cmd=[ff.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',size,'-r','30','-i','-']
    if audio:cmd+=['-i',str(base/'TU5-effects.wav'),'-c:a','aac','-b:a','192k']
    else:cmd+=['-an']
    cmd+=['-vcodec','libx264','-threads','2','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(path)]
    return subprocess.Popen(cmd,stdin=subprocess.PIPE)
if __name__=='__main__':
    if FARSI:
        target=base/'TU5-50s-reel-fa-liana.mp4'
        if '--sheet' in sys.argv:
            selected=[31,91,121,211,510,560,710,820,990,1110,1250,1410]
            sheet=Image.new('RGB',(540*4,960*3),'#040910')
            for j,n in enumerate(selected):
                if n<=480:
                    annotated=classic(n)
                else:
                    shot=next((r for r in ranges if r[0]<=n<=r[1]),None)
                    available=files_for(*shot) if shot else [960]
                    nearest=min(available,key=lambda f:abs(f-n))
                    annotated=graphic(n,read(nearest))
                sheet.paste(Image.fromarray(annotated).resize((540,960),Image.Resampling.LANCZOS),(j%4*540,j//4*960))
            sheet.save(base/'checks/farsi-liana.png')
            sys.exit(0)
        with encoder(target,True) as output:
            for index,(n,frame) in enumerate(frames(),1):
                assert index==n
                output.stdin.write((classic(n,frame) if n<=480 else graphic(n,frame)).tobytes())
                if n%120==0 or n==1500: print('Encoded Farsi',n,flush=True)
        assert output.returncode==0
        count,seconds=ff.count_frames_and_secs(str(target))
        assert count==1500 and seconds==50
        print(target.name,count,seconds,flush=True)
        sys.exit(0)
    clean=base/'TU5-50s-clean.mp4'
    titled=base/'TU5-50s-reel.mp4'
    with encoder(clean) as c,encoder(titled,True) as t:
        for index,(n,frame) in enumerate(frames(),1):
            assert index==n
            c.stdin.write(frame.tobytes())
            annotated=classic(n) if n<=480 else graphic(n,frame)
            t.stdin.write(annotated.tobytes())
            if n%120==0 or n==1500:print('Encoded',n,flush=True)
    assert c.returncode==t.returncode==0
    for p in (clean,titled):
        count,seconds=ff.count_frames_and_secs(str(p))
        print(p.name,count,seconds,flush=True)
        assert count==1500 and seconds==50
