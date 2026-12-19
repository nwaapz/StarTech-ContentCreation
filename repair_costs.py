"""Extend the Liana reel to 58 seconds with an animated repair-cost comparison.

uv run --with pillow --with opencv-python-headless --with imageio-ffmpeg python repair_costs.py
"""
from pathlib import Path
from functools import lru_cache
import subprocess
import sys
import wave
import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg as ff
from farsi import caption_masks

ROOT=Path(__file__).resolve().parent
OUTPUT=ROOT/'TU5-58s-reel-fa-liana.mp4'
STRINGS=[
    'حداقل هزینهٔ تقریبی', 'برای خدمات زیر • میلیون تومان',
    'سوپاپ سالم','سوپاپ خم‌شده',
    'از حدود ۵۲', 'از حدود ۴۶٫۲', 'از حدود ۹٫۱',
    'تعویض سرسیلندر کامل • قطعه و اجرت',
    'فقط اجرت تعمیر سرسیلندر • قطعات جدا',
    'با افزایش فرضی ۳۰٪ روی برآوردهای قبلی',
    'مبلغ نهایی وابسته به میزان آسیب است.',
    'آذر ۱۴۰۵ • برآورد سناریویی',
]
MASKS=dict(zip(STRINGS,caption_masks(STRINGS)))

@lru_cache(maxsize=80)
def caption(text,size,color,width):
    a=MASKS[text]
    ratio=min(size/256,width/a.width)
    a=a.resize((round(a.width*ratio),round(a.height*ratio)),Image.Resampling.LANCZOS)
    ink=Image.new('RGBA',a.size,color)
    ink.putalpha(a)
    return ink

def label(im,text,x,y,size,color='#f4f8ff',width=930,anchor='m'):
    ink=caption(text,size,color,width)
    shift={'m':ink.width//2,'r':ink.width,'l':0}[anchor]
    im.paste(ink,(round(x-shift),round(y-ink.height/2)),ink)

def smooth(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

def load_valves():
    cap=cv.VideoCapture(str(ROOT/'TU5-50s-clean.mp4'))
    cap.set(cv.CAP_PROP_POS_FRAMES,1350)
    images=[]
    for i in range(150):
        ok,img=cap.read()
        if not ok:raise RuntimeError('Missing valve comparison frames')
        # Crop only the clear 3D plates, with no captions baked into them.
        images.append(Image.fromarray(cv.cvtColor(img,cv.COLOR_BGR2RGB)).crop((0,195,540,750)))
    cap.release()
    return images

def ending(frame,plates):
    t=frame/30
    im=Image.new('RGB',(1080,1920),'#030a13')
    # Preserve the source's slow valve turn over the longer comparison.
    p=plates[round(frame*149/389)].resize((610,627),Image.Resampling.LANCZOS)
    # Soft edges merge the 3D plate into the layout.
    x=np.arange(p.width)
    y=np.arange(p.height)
    mask=np.minimum(np.minimum(x/40,(p.width-1-x)/40)[None,:],
                    np.minimum(y/35,(p.height-1-y)/35)[:,None])
    im.paste(p,(235,304),Image.fromarray(np.uint8(np.clip(mask,0,1)*255)))
    label(im,STRINGS[0],540,168,76)
    label(im,STRINGS[1],540,258,37,'#a4b8cb')
    draw=ImageDraw.Draw(im)
    for x,word,color in [(404,STRINGS[2],'#58d3f1'),(674,STRINGS[3],'#ff8b67')]:
        draw.line((x-55,942,x+55,942),fill=color,width=5)
        label(im,word,x,985,39,color,width=260)
    rows=[('TU5',STRINGS[4],STRINGS[7],'#103b53','#64dcff'),
          ('EF7',STRINGS[5],STRINGS[7],'#31204d','#d5b1ff'),
          ('XU7P',STRINGS[6],STRINGS[8],'#482c1b','#ffc18c')]
    for j,(engine,amount,detail,bg,accent) in enumerate(rows):
        progress=smooth((t-1-j*.55)/.45)
        if progress<=0:continue
        layer=Image.new('RGBA',(944,176))
        ld=ImageDraw.Draw(layer)
        ld.rounded_rectangle((0,0,943,175),radius=22,fill=bg)
        ld.rounded_rectangle((933,16,943,159),radius=4,fill=accent)
        ld.text((30,29),engine,font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',52),fill=accent)
        label(layer,amount,898,57,79,width=560,anchor='r')
        label(layer,detail,898,128,39,width=875,anchor='r')
        layer.putalpha(layer.getchannel('A').point(lambda a:round(a*progress)))
        im.paste(layer,(68+round((1-progress)*60),1060+j*195),layer)
    label(im,STRINGS[9],540,1694,34,'#bec9d5')
    label(im,STRINGS[10],540,1742,32,'#91a7bb')
    label(im,STRINGS[11],540,1790,29,'#91a7bb')
    return im

def sound():
    with wave.open(str(ROOT/'TU5-effects.wav')) as w:
        sr=w.getframerate()
        audio=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype(np.float64)/32768
    mix=np.zeros((sr*58,2))
    mix[:len(audio)]=audio
    # Extend the quiet mechanical ambience across the cost card.
    ambience=audio[46*sr:48*sr]
    mix[50*sr:]=np.tile(ambience,(4,1))*.35
    for onset,hz in [(46,610),(46.55,720),(47.1,850)]:
        t=np.arange(round(.3*sr))/sr
        cue=.055*(np.sin(2*np.pi*hz*t)+.25*np.sin(2*np.pi*1.5*hz*t))*np.exp(-t*16)*np.minimum(1,t*200)
        idx=round(onset*sr)
        mix[idx:idx+len(t)]+=cue[:,None]
    mix[-sr:]*=np.linspace(1,0,sr)[:,None]
    target=ROOT/'checks/58s-effects.wav'
    with wave.open(str(target),'wb') as w:
        w.setparams((2,2,sr,0,'NONE','not compressed'))
        w.writeframes((np.clip(mix,-.97,.97)*32767).astype('<i2').tobytes())
    return target

def main():
    plates=load_valves()
    ending(210,plates).save(ROOT/'TU5-repair-costs-preview.png')
    if '--still' in sys.argv:return
    cmd=[ff.get_ffmpeg_exe(),'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
         '-s','1080x1920','-r','30','-i','-','-i',str(sound()),'-c:v','libx264',
         '-threads','3','-preset','fast','-crf','16','-pix_fmt','yuv420p',
         '-c:a','aac','-b:a','192k','-movflags','+faststart',str(OUTPUT)]
    source=cv.VideoCapture(str(ROOT/'TU5-50s-reel-fa-liana.mp4'))
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for n in range(1740):
            if n<1350:
                ok,bgr=source.read()
                if not ok:raise RuntimeError(f'Could not decode frame {n}')
                rgb=cv.cvtColor(bgr,cv.COLOR_BGR2RGB)
            else:
                rgb=np.asarray(ending(n-1350,plates))
            proc.stdin.write(rgb.tobytes())
            if (n+1)%300==0:print('Encoded',n+1,flush=True)
    source.release()
    assert proc.returncode==0
    assert ff.count_frames_and_secs(str(OUTPUT))==(1740,58.0)
    print(OUTPUT,flush=True)

if __name__=='__main__':main()
