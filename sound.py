"""Original synthesized mechanical cues, timed to the slowed demonstration."""
import numpy as np
from pathlib import Path
import wave
rate=48000
random=np.random.default_rng(535)
mix=np.zeros((rate*50,2))
def put(t,x,pan=0):
    i=round(rate*t)
    n=min(len(x),len(mix)-i)
    if n<=0:return
    mix[i:i+n]+=x[:n,None]*np.sqrt([1-pan,1+pan])
def timebase(sec):return np.arange(int(rate*sec))/rate
def noise(n,lo,hi):
    f=np.fft.rfftfreq(n,1/rate)
    y=np.fft.rfft(random.normal(size=n))
    y*=1/np.sqrt(1+(f/hi)**6)/np.sqrt(1+(lo/np.maximum(f,1))**6)
    x=np.fft.irfft(y,n)
    return x/np.std(x)
def metal(start,vol,pan=0,large=False):
    s=timebase(1.7 if large else .36)
    bands=[(185,.30,.57),(410,.36,.33),(789,.20,.31),(1622,.26,.12),(2957,.16,.13),(4507,.08,.08)] if large else [(520,.035,.28),(1234,.073,.22),(2470,.048,.12),(3813,.028,.14)]
    x=sum(np.sin(2*np.pi*f*s)*a*np.exp(-s/t) for f,t,a in bands)
    x+=noise(len(s),400,6500)*np.exp(-s/.012)*.31
    put(start,vol*x*(1-np.exp(-s/.00045)),pan)
def air(start,duration,vol,low,high,pan):
    s=timebase(duration)
    put(start,vol*noise(len(s),low,high)*np.sin(np.pi*s/duration)**1.65,pan)
def thump(start,vol,pan):
    s=timebase(1.55)
    u=2*np.pi*(48*s+6.6*(1-np.exp(-s*15)))
    x=(np.sin(u)+.38*np.sin(u*2)+.18*np.sin(u*3.1))*np.exp(-s*4)
    x+=.47*noise(len(s),65,390)*np.exp(-s*10)
    put(start,x*vol*(1-np.exp(-s/.002)),pan)
for t in (0,8):
    metal(t+.026,.16,-.32)
    air(t+.02,2.4,.039,165,1480,-.31)
    metal(t+2.51,.19,-.24)
    air(t+2.21,1.79,.022,60,430,0)
    metal(t+3.954,.16)
    thump(t+3.976,.33,0)
    air(t+4,1.7,.038,95,595,0)
    metal(t+5.52,.17,.34)
    air(t+5.53,2.48,.055,100,860,.29)
    metal(t+7.86,.13,.25)
s=timebase(18.025)
fade=np.minimum(1,s*6)*np.clip((18.025-s)*40,0,1)
put(0,(noise(len(s),42,260)*.016+noise(len(s),600,1320)*.003)*fade)
for j in range(90):metal(j/5+.003,.029+.012*(j%2),.12*np.sin(j/9))
air(15.91,2.1,.051,165,1280,-.27)
air(17.37,.75,.041,700,4600,0)
s=timebase(.7)
snap=noise(len(s),330,9500)*np.exp(-s/.039)*.46+noise(len(s),105,780)*np.exp(-s/.13)*.22
put(18.025,snap*(1-np.exp(-s/.0005)))
thump(18.03,.22,0)
for i,t in enumerate([18.085,18.19,18.37,18.65,19.12,19.58,20.07]):
    metal(t,.21*np.exp(-i*.26),(-1)**i*.62)
    air(t,.44,.036,230,2600,(-1)**i*.52)
air(21.3,4.9,.023,65,510,0)
air(25.5,4.65,.029,85,860,-.14)
for t,v in [(30,1),(42.56,.59)]:
    thump(t,.36*v,0)
    metal(t,.58*v,-.15,True)
    metal(t+.039,.24*v,.27,True)
    air(t,.7,.088*v,340,3300,-.1)
    air(t+.1,1.55,.036*v,145,920,.18)
for t in [35,40,45]:
    air(t-.23,.48,.034,90,900,0)
    metal(t,.13)
air(35.1,3.8,.021,60,360,0)
air(40.1,2.6,.02,60,480,0)
air(46.3,3.45,.017,420,1810,.22)
for dt,gain in [(.031,.11),(.054,.075),(.098,.055),(.165,.033)]:
    d=int(dt*rate)
    mix[d:]+=mix[:-d,::-1]*gain
mix=np.tanh(1.52*mix)
mix*=.88/np.max(np.abs(mix))
mix[-4800:]*=np.linspace(1,0,4800)[:,None]
with wave.open(str(Path(__file__).with_name('TU5-effects.wav')),'wb') as w:
    w.setparams((2,2,rate,0,'NONE','not compressed'))
    w.writeframes((mix*32767).astype('<i2').tobytes())
print('Peak and RMS (dBFS)',20*np.log10(np.max(np.abs(mix))),20*np.log10(np.sqrt(np.mean(mix**2))))
