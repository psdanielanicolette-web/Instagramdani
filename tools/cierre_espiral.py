#!/usr/bin/env python3
"""Cierre de marca: tarjeta rosada con la frase de firma escribiéndose sobre la espiral del Reel 1.

Uso:
  python3 tools/cierre_espiral.py <capas_texto> <salida_dir> [A B C]      # opciones con el final del Reel 1
  FONDO=F8E6EA OPACIDAD=0.6 TARJETA=1 python3 tools/cierre_espiral.py <capas_texto> assets/firma/cierre_firma_espiral.mp4 B
      → el cierre de marca elegido (14-12): opción B, fondo rosado claro, espiral al 60 %

<capas_texto>: carpeta de tools/capas_texto_firma.js (una capa por palabra, línea y @usuario).
La espiral se toma tal cual del Reel 1 v11 (assets/referencias/reel1_v11.mp4, 35,5-42,7 s):
el trazo acuarelado se dibuja de afuera hacia adentro y el punto del centro late. Se pasa al
rosado como capa multiplicada (igual que la acuarela sobre papel) al 80 % (20 % más transparente).

Cada opción es un tramo de ≈10,5 s: el final del Reel 1 (32,0-35,2 s), el fundido al rosado y
la tarjeta, con una sincronía distinta entre la frase y la espiral.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
REEL1 = RAIZ / "assets" / "referencias" / "reel1_v11.mp4"
W, H, FPS = 1080, 1920, 30
ROSADO = np.array(list(bytes.fromhex(os.environ.get("FONDO", "F4D5DC").lstrip("#"))), np.float32)
PAPEL = np.array([243, 233, 223], np.float32)   # fondo crema del cierre del Reel 1
OPACIDAD = float(os.environ.get("OPACIDAD", 0.8))  # 0,8 = 20 % más transparente que en el Reel 1
PUNTO = (538, 964)                              # centro de la espiral en el Reel 1
Y0 = 560                                        # sobre esto está la frase del Reel 1: no se usa
T0 = 3.5                                        # inicio de la tarjeta dentro del tramo
DUR = 10.5


def leer_video(ss, t, fps=FPS):
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", str(ss), "-t", str(t), "-i", str(REEL1),
           "-vf", f"fps={fps}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def mapa(f):
    """Multiplicador de la acuarela (1 = papel limpio) a partir de un cuadro del cierre del Reel 1."""
    m = np.clip(f.astype(np.float32) / PAPEL, 0, 1)
    m[:Y0] = 1
    return 1 - m  # "tinta": 0 = nada


# ---------------------------------------------------------------- utilidades de tiempo
def ease_out3(x):
    x = np.clip(x, 0, 1)
    return 1 - (1 - x) ** 3


def io2(x):
    x = np.clip(x, 0, 1)
    return 2 * x * x if x < 0.5 else 1 - (-2 * x + 2) ** 2 / 2


def latido(t):
    """Doble gaussiana cada 1,1 s, como el punto del Reel 1."""
    if t < 0:
        return 0.0
    f = t % 1.1
    return float(np.exp(-((f - 0.12) / 0.06) ** 2) + 0.6 * np.exp(-((f - 0.32) / 0.07) ** 2))


OPCIONES = {
    # A · Se dibujan juntas: el trazo avanza mientras la frase se escribe; el punto aparece con "adentro."
    "A": dict(nombre="juntas", dibujo=(0.0, 3.1), entra_fade=0.0, paso=0.40, frase_desde=0.25,
              giro=(3.0, 3.0), escala=(1.0, 1.0), punto=3.15),
    # B · Primero la espiral: se dibuja y, cuando llega al centro, la frase se escribe encima mientras gira
    "B": dict(nombre="primero_espiral", dibujo=(0.0, 2.0), entra_fade=0.0, paso=0.16, frase_desde=1.9,
              giro=(9.0, 2.0), escala=(1.0, 1.0), punto=2.0),
    # C · Gira hacia adentro: la espiral ya está, gira y se recoge hacia el centro mientras se escribe
    "C": dict(nombre="gira_hacia_adentro", dibujo=None, entra_fade=0.9, paso=0.30, frase_desde=0.6,
              giro=(14.0, 4.0), escala=(1.07, 0.97), punto=0.9),
}


def render(op, capas_dir, salida, seq, punto_sprite, tail, sentido):
    cfg = OPCIONES[op]
    cajas = json.loads((capas_dir / "capas.json").read_text())
    palabras = sorted(k for k in cajas if k.startswith("p"))
    cap = {k: np.asarray(Image.open(capas_dir / f"{k}.png").convert("RGBA")).astype(np.float32) / 255
           for k in palabras + ["linea", "usuario"]}
    fx0, fy0, fx1, fy1 = cajas["frase"]
    centro = ((fx0 + fx1) / 2, (fy0 + fy1) / 2)           # la espiral detrás de la frase
    n_pal = len(palabras)
    fin_frase = cfg["frase_desde"] + cfg["paso"] * (n_pal - 1) + 0.65
    t_linea = fin_frase + 0.15
    t_usuario = t_linea + 0.3

    salida.parent.mkdir(parents=True, exist_ok=True)
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16",
                            "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(salida)],
                           stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        t = i / FPS
        c = t - T0  # tiempo de la tarjeta
        img = np.empty((H, W, 3), np.float32)
        img[:] = ROSADO
        if c > -0.6:
            # ---- espiral
            if cfg["dibujo"]:
                a, b = cfg["dibujo"]
                k = io2((c - a) / (b - a)) if c > a else 0.0
                tinta = seq[int(round(k * (len(seq) - 1)))] if c > a else None
                alfa = 1.0
            else:
                tinta = seq[-1]
                alfa = ease_out3((c) / cfg["entra_fade"]) if c > 0 else 0.0
            if tinta is not None and alfa > 0:
                g0, g1 = cfg["giro"]
                # giro: velocidad que baja de g0 a g1 °/s a lo largo de 4 s, luego constante
                tt = max(c, 0)
                ang = sentido * (g1 * tt + (g0 - g1) * min(tt, 4) * (1 - min(tt, 4) / 8))
                e0, e1 = cfg["escala"]
                esc = e0 + (e1 - e0) * io2(tt / 4.5)
                tot = tinta.copy()
                # punto que late
                tp = c - cfg["punto"]
                if tp >= 0:
                    aparece = ease_out3(tp / 0.5)
                    s = 1 + 0.16 * latido(tp)
                    ph, pw = punto_sprite.shape[:2]
                    ps = cv2.resize(punto_sprite, (max(1, int(pw * s)), max(1, int(ph * s))), interpolation=cv2.INTER_LINEAR)
                    y0 = int(PUNTO[1] - ps.shape[0] / 2)
                    x0 = int(PUNTO[0] - ps.shape[1] / 2)
                    reg = tot[y0:y0 + ps.shape[0], x0:x0 + ps.shape[1]]
                    tot[y0:y0 + ps.shape[0], x0:x0 + ps.shape[1]] = 1 - (1 - reg) * (1 - ps * aparece)
                M = cv2.getRotationMatrix2D(PUNTO, ang, esc)
                M[0, 2] += centro[0] - PUNTO[0]
                M[1, 2] += centro[1] - PUNTO[1]
                tot = cv2.warpAffine(tot, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
                img *= 1 - OPACIDAD * alfa * tot
            # ---- frase palabra por palabra (0,65 s, subida de 18 px)
            capas_t = []
            for j, p in enumerate(palabras):
                capas_t.append((p, c - (cfg["frase_desde"] + j * cfg["paso"])))
            capas_t += [("linea", c - t_linea), ("usuario", c - t_usuario)]
            for p, tc in capas_t:
                if tc <= 0:
                    continue
                q = ease_out3(tc / 0.65)
                dy = int(round(18 * (1 - q)))
                lay = cap[p]
                if dy:
                    lay = np.roll(lay, dy, axis=0)
                a = lay[..., 3:4] * q
                img = img * (1 - a) + lay[..., :3] * 255 * a
        # ---- final del Reel 1 y fundido al rosado
        if c < 0 and tail is not None:
            j = min(i, len(tail) - 1)
            mezcla = np.clip((c + 0.6) / 0.6, 0, 1)
            img = tail[j].astype(np.float32) * (1 - mezcla) + img * mezcla
        enc.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    print("ok", salida)


def main():
    capas_dir = Path(sys.argv[1])
    out = Path(sys.argv[2])
    ops = sys.argv[3:] or list(OPCIONES)
    # espiral: el trazo se dibuja entre 35,5 y ≈39,5 s del Reel 1; el punto aparece después
    crudo = leer_video(35.5, 7.2)
    seq = [mapa(f) for f in crudo[10:121]]          # trazo completo sin punto
    con_punto = mapa(crudo[151])                     # cuadro con el punto en su latido
    r = 34
    py, px = PUNTO[1], PUNTO[0]
    punto = np.clip(con_punto[py - r:py + r, px - r:px + r] - seq[-1][py - r:py + r, px - r:px + r], 0, 1)
    punto = cv2.GaussianBlur(punto, (0, 0), 0.8)
    # sentido del giro "hacia adentro": el radio del trazo exterior baja en el sentido del dibujo
    tinta = seq[-1].max(axis=2)
    ys, xs = np.where(tinta > 0.08)
    ang = np.degrees(np.arctan2(ys - py, xs - px))
    rad = np.hypot(ys - py, xs - px)
    bins = np.arange(-180, 181, 20)
    rmax = [rad[(ang >= a) & (ang < a + 20)].max() if ((ang >= a) & (ang < a + 20)).any() else np.nan for a in bins[:-1]]
    d = np.nanmedian(np.diff(rmax))
    sentido = 1 if d > 0 else -1  # cv2 gira en sentido antihorario con ángulo positivo
    if os.environ.get("TARJETA"):
        # solo la tarjeta (para pegarla al final de cualquier reel con tools/agregar_cierre.py):
        # 0,6 s de rosado liso (ahí va el fundido desde el reel) + 6,2 s de tarjeta
        global T0, DUR
        T0, DUR = 0.6, 6.8
        render(ops[0], capas_dir, out, seq, punto, None, sentido)
        return
    tail = leer_video(32.0, T0 + 0.1)
    for op in ops:
        render(op, capas_dir, out / f"cierre_firma_opcion_{op}_{OPCIONES[op]['nombre']}{os.environ.get('SUFIJO', '')}.mp4", seq, punto, tail, sentido)


if __name__ == "__main__":
    main()
