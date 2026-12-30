"""Prepare crossfaded, peak-safe exploration stems for runtime playback."""
from pathlib import Path
import os
import subprocess
root=Path(__file__).resolve().parents[2]
audio=Path(os.getenv("WP_PROJECT",root))/"Assets/Resources/Audio"
for key,length in {"upland":48,"ore":37,"storm":42}.items():
    source=next((root/"ArtSource/Sound").glob(f"music-{length}s-*.wav"))
    mix=f"[0:a]asplit=2[h][t];[h]atrim=0:1.2,asetpts=PTS-STARTPTS[front];[t]atrim=1.2:{length},asetpts=PTS-STARTPTS[body];[body][front]acrossfade=d=1.2:c1=qsin:c2=qsin,loudnorm=I=-22:LRA=10:TP=-2,aresample=44100[mix]"
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",source,"-filter_complex",mix,"-map","[mix]","-b:a","148k","-map_metadata","-1",audio/f"{key}.mp3"],check=True)
