#!/usr/bin/env python3
"""Separa una imagen de Canva en personas a color + objetos en line art (estilo Reel 1).

Regla de marca (09-12): de Canva solo se usan las figuras humanas. Los objetos
(mesa, vela, platos, sillas…) pasan a line art blanco con línea gris cálida
#6B645D, y el fondo de Canva se elimina (debajo va el fondo de Remotion).

Uso:
  python3 tools/figuras_canva.py reels/r3-soledad/recorte.json assets/dani/r3 video/public/dani

Entrada: <carpeta>/<nombre>_canva.png  (exportada desde Canva)
Salida:  <carpeta>/<nombre>.png  y una copia en <destino>/<nombre>.png  (RGBA)

Cómo separa:
  1. BiRefNet (rembg) → silueta de todo lo que no es fondo crema.
  2. SAM con puntos (recorte.json) → máscara de la mesa y lo que hay encima.
  3. personas = silueta − mesa.   objetos = (todo lo que no es fondo) − personas.
  4. objetos → relleno blanco + bordes (Canny sobre una versión suavizada).
Requiere: pip install "rembg[cpu]" opencv-python-headless (gratis, local).
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from rembg import new_session, remove

LINEA = (0x6B, 0x64, 0x5D)
RELLENO = (0xFB, 0xFA, 0xF7)


def mascara_sam(sesion, im, objetos, personas):
    pr = [{"type": "point", "data": list(p), "label": 1} for p in objetos]
    pr += [{"type": "point", "data": list(p), "label": 0} for p in personas]
    m = np.array(remove(im, session=sesion, sam_prompt=pr, only_mask=True).convert("L")) > 127
    m = m.astype(np.uint8)
    # solo los bloques grandes: las manchitas sueltas caen sobre manos y caras
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n > 1:
        mayor = st[1:, cv2.CC_STAT_AREA].max()
        m = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= 0.04 * mayor]).astype(np.uint8)
    # cerrar huecos (copas transparentes, reflejos) y rellenar el interior
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    lleno = np.zeros_like(m)
    for c in cnts:
        if cv2.contourArea(c) > 400:
            cv2.drawContours(lleno, [c], -1, 1, -1)
    return cv2.dilate(lleno, np.ones((5, 5), np.uint8))


def line_art(rgb, zona):
    """Bordes limpios de los objetos: suaviza textura (veta de madera) y detecta contornos."""
    suave = cv2.pyrMeanShiftFiltering(rgb, 12, 28)
    gris = cv2.cvtColor(suave, cv2.COLOR_RGB2GRAY)
    gris = cv2.GaussianBlur(gris, (5, 5), 1.4)
    bordes = cv2.Canny(gris, 28, 70)
    # contorno exterior de la zona de objetos
    cnts, _ = cv2.findContours(zona, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(bordes, cnts, -1, 255, 1)
    bordes = (bordes > 0).astype(np.uint8) * (zona > 0)
    # quitar ruido (trazos cortos)
    n, lab, st, _ = cv2.connectedComponentsWithStats(bordes, 8)
    limpio = np.zeros_like(bordes)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= 45:
            limpio[lab == i] = 1
    limpio = cv2.dilate(limpio, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    return cv2.GaussianBlur(limpio.astype(np.float32), (3, 3), 0.6)


def procesar(nombre, cfg, carpeta, destino, s_bir, s_sam):
    im = Image.open(os.path.join(carpeta, f"{nombre}_canva.png")).convert("RGB")
    rgb = np.array(im)
    alfa = np.array(Image.open(os.path.join(carpeta, f".{nombre}_alfa.png")).convert("L")).astype(np.float32) / 255
    hs = np.array(Image.open(os.path.join(carpeta, f".{nombre}_humano.png")).convert("L")).astype(np.float32) / 255
    hs = np.clip((hs - 0.25) / 0.35, 0, 1)  # el modelo de personas da caras semitransparentes: se refuerza
    todos = [p for g in cfg["gente"] for p in g]
    mesa = mascara_sam(s_sam, im, cfg["objetos"], todos)
    # zona de mesa (polígono del json): solo ahí puede haber objetos sobre la mesa
    zona = np.zeros(alfa.shape, np.uint8)
    cv2.fillPoly(zona, [np.array(cfg["zona_mesa"], np.int32)], 1)
    mesa = (mesa & zona).astype(np.float32)
    for silla in cfg.get("sillas", []):
        ms = mascara_sam(s_sam, im, silla, todos).astype(np.float32)
        ms[: int(min(p[1] for p in silla)) - 120] = 0  # una silla no sube más allá de su respaldo
        mesa = np.maximum(mesa, ms)
    zona = cv2.GaussianBlur(zona.astype(np.float32), (31, 31), 8)
    # todo lo que no es fondo crema
    fondo = np.median(rgb[:200].reshape(-1, 3), axis=0)
    dist = np.linalg.norm(rgb.astype(np.float32) - fondo, axis=2)
    contenido = (dist > 22).astype(np.uint8)
    contenido = cv2.morphologyEx(contenido, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    cont_suave = np.clip((dist - 10) / 20, 0, 1) * cv2.dilate(contenido, np.ones((5, 5), np.uint8))
    # fuera de la zona: todo lo que no es fondo es persona (BiRefNet afina los bordes)
    fuera = np.maximum(np.maximum(alfa, hs), cont_suave)
    # dentro de la zona: BiRefNet ∪ modelo de personas, menos la mesa de SAM
    dentro = np.maximum(alfa, hs)
    personas = (fuera * (1 - zona) + dentro * zona) * (1 - mesa)
    objetos = ((contenido > 0) | (mesa > 0)) & (personas < 0.5)
    objetos = cv2.morphologyEx(objetos.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    lineas = line_art(rgb, objetos)

    out = np.zeros((rgb.shape[0], rgb.shape[1], 4), np.float32)
    obj = cv2.GaussianBlur(objetos.astype(np.float32), (3, 3), 0.8)
    capa_obj = np.array(RELLENO, np.float32) * (1 - lineas[..., None]) + np.array(LINEA, np.float32) * lineas[..., None]
    a_p = personas[..., None]
    a_o = (obj * (1 - personas))[..., None]
    a = np.clip(a_p + a_o, 0, 1)
    color = (rgb.astype(np.float32) * a_p + capa_obj * a_o) / np.maximum(a, 1e-4)
    out[..., :3] = color
    out[..., 3] = a[..., 0] * 255
    res = Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA")
    for d in (carpeta, destino):
        os.makedirs(d, exist_ok=True)
        res.save(os.path.join(d, f"{nombre}.png"))
    print("ok", nombre)


def main():
    conf, carpeta, destino = sys.argv[1], sys.argv[2], sys.argv[3]
    solo = sys.argv[4:]
    cfg = json.load(open(conf))["imagenes"]
    nombres = [n for n in cfg if not solo or n in solo]
    # paso 1 (proceso aparte, para no tener dos modelos en memoria): siluetas BiRefNet
    falta = [n for n in nombres if not os.path.exists(os.path.join(carpeta, f".{n}_humano.png"))]
    if falta and os.environ.get("FIGURAS_PASO") != "alfa":
        import subprocess
        for n in falta:
            subprocess.run([sys.executable, __file__, conf, carpeta, destino, n],
                           env={**os.environ, "FIGURAS_PASO": "alfa"}, check=True)
    if os.environ.get("FIGURAS_PASO") == "alfa":
        for modelo, suf in (("birefnet-general", "alfa"), ("u2net_human_seg", "humano")):
            s = new_session(modelo)
            for n in nombres:
                dst = os.path.join(carpeta, f".{n}_{suf}.png")
                if not os.path.exists(dst):
                    im = Image.open(os.path.join(carpeta, f"{n}_canva.png")).convert("RGB")
                    remove(im, session=s, only_mask=True).convert("L").save(dst)
            del s
        return
    # paso 2: SAM + composición, una imagen por proceso
    if len(nombres) > 1:
        import subprocess
        for n in nombres:
            subprocess.run([sys.executable, __file__, conf, carpeta, destino, n], check=True)
        return
    s_sam = new_session("sam")
    procesar(nombres[0], cfg[nombres[0]], carpeta, destino, None, s_sam)


if __name__ == "__main__":
    main()
