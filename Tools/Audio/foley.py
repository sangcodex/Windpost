"""Slice and level the original Sound project reel into game samples."""
from pathlib import Path
import os
import wave
import numpy as np

root = Path(__file__).resolve().parents[2]
output = Path(os.getenv("WP_PROJECT",root)) / "Assets/Resources/Audio"
tracks = {}
for path in (root/"ArtSource/Sound").glob("*.wav"):
    with wave.open(str(path)) as f:
        assert f.getframerate()==48000 and f.getsampwidth()==2
        tracks[path.stem.split("-")[-1]]=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,f.getnchannels()).mean(axis=1)

def sample(name, start, end, source="2b971ffb720a", gain=.8, speed=1):
    x=tracks[source][round(start*48000):round(end*48000)].copy()
    x=np.interp(np.arange(0,len(x),2*speed),np.arange(len(x)),x)
    x[:45]*=np.linspace(0,1,45)
    x[-960:]*=np.linspace(1,0,960)
    x*=min(29000/np.max(np.abs(x)),gain*4600/np.mean(x*x)**.5)
    return x

def save(name,x):
    with wave.open(str(output/(name+".wav")),"wb") as f:
        f.setparams((1,2,24000,0,"NONE",""))
        f.writeframes(np.clip(x,-32000,32000).astype('<i2').tobytes())

for key,args in {
    "swords":(.065,.57), "forge":(1.956,2.45), "bow":(4.925,5.86), "guard":(7.928,9.23),
    "hurt":(11.027,11.72), "owl":(13.90,15.71), "bird":(16,17.61),"fruit":(17.96,18.34),
    "thunder":(21.94,27.95), "howl":(0,2.86,"5b3530d6ab5d",.7,.82), "zap":(0,.69,"3efa0684426d"),
    "whistle":(0,1.37,"667ee73e064e",.6), "drop":(0,.46,"f5a58fb5d510"), "wing":(0,1.02,"648af8126094"),
    "break":(0,.52,"795f20b48229"), "snow":(.005,.377,"648af8126094",.42,.69),
    "mud":(1.113,1.51,"648af8126094",.46,.71)}.items():
    save(key,sample(key,*args))
taps=[]
for speed in (1.17,1.13,1.17,.69,.71):
    tick=sample("distress",1.963,2.417,speed=speed)
    length=round((.26 if speed>1 else .74)*24000)
    tick=tick[:length]
    tick[-480:]*=np.linspace(1,0,480)
    taps.extend((tick,np.zeros(length-len(tick))))
save("distress",np.concatenate(taps))
