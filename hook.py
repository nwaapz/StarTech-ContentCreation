"""After hook_shots.py, run uv run --with pillow --with opencv-python-headless --with imageio-ffmpeg python hook.py.

Uses macOS CoreText and the Liana ExtraBold and IRANSansDN Bold fonts in ~/Library/Fonts.
"""
from pathlib import Path
import subprocess
from farsi import caption_masks, LIANA
import wave
import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw
import imageio_ffmpeg as ff

root = Path(__file__).resolve().parent
shots = root / 'checks' / 'hook'
rate = 48000
fps = 30

def soundtrack():
    with wave.open(str(root/'TU5-effects.wav')) as wav:
        assert (wav.getframerate(), wav.getnchannels()) == (rate,2)
        source = np.frombuffer(wav.readframes(wav.getnframes()),'<i2').reshape(-1,2)/32768
    t = np.arange(5*rate)/rate
    # Line up the crack at 18.025 in the source with the first visible split.
    start = round((18.025-11/fps)*rate)
    mix = source[start:start+len(t)] * np.clip((1.42-t)*3,0,1)[:,None]
    rise = np.clip((t-.86)/2.14,0,1)
    cut = np.clip((3-t)*50,0,1)
    phase = 2*np.pi*(57*t + 73*2.14*rise**2)
    motor = (.072*np.sin(phase)+.032*np.sin(2*phase)+.019*np.sin(3*phase))
    mix += motor[:,None] * (rise**.7*cut)[:,None]
    mix += source[26*rate:31*rate] * (2*rise*cut)[:,None]
    # A short bass pulse under the freeze, leaving room for the unanswered question.
    elapsed = np.maximum(t-3,0)
    pulse = 2*np.pi*(52*elapsed+2*(1-np.exp(-elapsed*24)))
    mix += (.30*(np.sin(pulse)+.5*np.sin(2*pulse))*np.exp(-elapsed*4.5))[:,None]
    sweep = source[round(34.78*rate):round(34.99*rate)]
    sweep = np.concatenate((sweep,sweep[::-1]))
    mix[-len(sweep):] += 2.1*sweep
    mix *= (np.clip(t*120,0,1)*np.clip((5-t)*42,0,1))[:,None]
    mix = np.tanh(1.6*mix)
    with wave.open(str(shots/'sound.wav'),'wb') as wav:
        wav.setparams((2,2,rate,0,'NONE','not compressed'))
        wav.writeframes((mix*28500/np.max(np.abs(mix))).astype('<i2').tobytes())

def captions(font):
    masks=caption_masks(['این تسمه پاره بشه،','داخل موتورت چی می‌شه؟'],font)
    def line(alpha,width,color):
        mask=alpha.resize((width,round(alpha.height*width/alpha.width)),Image.Resampling.LANCZOS)
        layer=Image.new('RGBA',mask.size,color)
        layer.putalpha(mask)
        return layer
    return line(masks[0],745,'#f9fbff'),line(masks[1],856,'#ffb34b')

shade = Image.new('RGBA',(1080,800))
for y in range(800):
    v=np.clip((y-380)/420,0,1)
    ImageDraw.Draw(shade).line((0,y,1079,y),fill=(2,8,16,int(238*(1-v*v*(3-2*v)))))

def plate(i):
    index = 89 if 90<=i<140 else i
    with Image.open(shots/f'{index:03}.png') as raw:
        im=raw.convert('RGB')
    if im.size != (1080,1920):
        im=im.resize((1080,1920), Image.Resampling.LANCZOS)
    if 140 <= i < 149:
        # Approximate the shutter blur of the fast pullback around the valves.
        t=(i-139)/10
        scale=104+446*t*t*(3-2*t)
        speed=446*6*t*(1-t)/(10*scale)
        source=np.asarray(im)
        exposure=np.zeros(source.shape,np.float32)
        for offset in np.linspace(-.21,.21,17):
            transform=cv.getRotationMatrix2D((506,674),0,1+speed*offset)
            exposure+=cv.warpAffine(source,transform,im.size,borderMode=cv.BORDER_REPLICATE)
        im=Image.fromarray(np.rint(exposure/17).astype(np.uint8))
    return im

def frame(i,intro,question):
    im=plate(i)
    if i>=144:
        return im
    if i>=140:
        original=im.copy()
    im.paste(shade,(0,0),shade)
    def place(layer,cy):
        im.paste(layer,(520-layer.width//2,round(cy-layer.height/2)),layer)
    place(intro,325)
    # The two brief pulses mark the break and the narrowing valve clearance.
    def pulse(x,y,r,alpha):
        overlay = Image.new("RGBA",(420,420))
        ImageDraw.Draw(overlay).ellipse((210-r,210-r,210+r,210+r),
            outline=(255,179,75,round(245*alpha)),width=7)
        im.paste(overlay,(x-210,round(y-210)),overlay)
    if 10<=i<20:
        u=(i-10)/10
        pulse(540,754-38*u,42+156*u,1-u*u)
    if i>=90:
        place(question,463+32*max(0,1-(i-90)/6)**3)
        if i<117:
            u=(i-90)/27
            pulse(326,1187,111+76*max(0,1-u*3)**3,min(1,(1-u)*2))
    if i>=140:
        return Image.blend(im,original,(i-139)/5)
    return im

def export(font,slug):
    lines=captions(font)
    target=root/f'TU5-hook-5s-fa-{slug}.mp4'
    cmd=[ff.get_ffmpeg_exe(),'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
         '-s','1080x1920','-r','30','-i','-','-i',str(shots/'sound.wav'),'-c:v','libx264',
         '-preset','fast','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',
         '-movflags','+faststart',str(target)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as process:
        for i in range(150):
            if i<=117 or i>=140:
                pixels=frame(i,*lines).tobytes()
            process.stdin.write(pixels)
    if process.returncode or ff.count_frames_and_secs(str(target))!=(150,5.0):
        raise RuntimeError('Hook encode failed')
    print(target,flush=True)

if __name__ == '__main__':
    soundtrack()
    export(LIANA,'liana')
    export('IRANSansDN-Bold.ttf','iransans')
