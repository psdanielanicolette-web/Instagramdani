#!/usr/bin/env python3
"""Pega el cierre de marca (tarjeta rosada con la espiral y la frase de firma) al final de un reel.

Decisión del 14-12: este cierre va al final de los 4 Reels (opción B: primero la espiral,
después la frase; fondo #F8E6EA; espiral del Reel 1 al 60 %). El cierre está pre-renderizado en
assets/firma/cierre_firma_espiral.mp4 (tools/cierre_espiral.py con TARJETA=1): 0,6 s de rosado
liso + 6,2 s de tarjeta.

Uso:
  python3 tools/agregar_cierre.py <reel.mp4> <corte_s> <salida_1080.mp4> [<salida_720p.mp4>]

<corte_s>: segundo del reel donde empieza el fundido (0,6 s) hacia el rosado. El reel se usa
hasta corte+0,6 y el total queda en corte + 6,8 s. Sin audio (la música va en Instagram).
"""
import json
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CIERRE = RAIZ / "assets" / "firma" / "cierre_firma_espiral.mp4"
FUNDIDO = 0.6
LARGO = 6.8


def duracion(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True, check=True).stdout)


def agregar(reel, corte, salida, rev=None):
    corte = float(corte)
    if duracion(reel) < corte + FUNDIDO - 0.01:
        sys.exit(f"✗ el reel dura menos que el corte + {FUNDIDO} s")
    Path(salida).parent.mkdir(parents=True, exist_ok=True)
    filtro = (f"[0:v]trim=0:{corte + FUNDIDO},setpts=PTS-STARTPTS,fps=30,format=yuv420p,setsar=1,settb=1/30[a];"
              f"[1:v]fps=30,format=yuv420p,setsar=1,settb=1/30[b];"
              f"[a][b]xfade=transition=fade:duration={FUNDIDO}:offset={corte},format=yuv420p")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(reel), "-i", str(CIERRE), "-filter_complex", filtro,
                    "-an", "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-movflags", "+faststart", str(salida)],
                   check=True)
    if rev:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(salida), "-vf", "scale=720:1280",
                        "-c:v", "libx264", "-crf", "22", "-an", str(rev)], check=True)
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                      "stream=codec_name,width,height,r_frame_rate:format=duration", "-of", "json", str(salida)],
                                     capture_output=True, text=True, check=True).stdout)
    v = info["streams"][0]
    d = float(info["format"]["duration"])
    ok = v["width"] == 1080 and v["height"] == 1920 and v["r_frame_rate"] == "30/1" and abs(d - (corte + LARGO)) < 0.1
    print(f"{'✓' if ok else '✗'} {Path(salida).name}: {v['codec_name']} {v['width']}×{v['height']} {v['r_frame_rate']} fps {d:.2f} s")
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 3:
        sys.exit(__doc__)
    sys.exit(0 if agregar(a[0], a[1], a[2], a[3] if len(a) > 3 else None) else 1)
